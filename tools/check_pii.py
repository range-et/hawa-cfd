"""Self-hosted PII, local user-path, and secret scanner for Hawa CI.

Python 3.9 stdlib only. Scans git-tracked and untracked non-ignored files
(plus PNG metadata chunks) and emits only redacted previews so CI logs never
echo raw sensitive values.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple
import zlib

IGNORE_FILENAME = ".pii-ignore"
INLINE_IGNORE_MARKERS = ("pii-ignore", "slate-pii-ignore")
DEFAULT_MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_PNG_BYTES = 16 * 1024 * 1024
MAX_PNG_METADATA_DECOMPRESSED_BYTES = 262_144
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_TEXT_CHUNKS = frozenset(("tEXt", "iTXt", "zTXt", "eXIf"))

DEFAULT_IGNORED_DIRS = frozenset((
    ".git",
    "node_modules",
    "dist",
    "out",
    ".venv",
    ".venv-dev",
    ".venv-reference",
    "venv",
    "bin",
    "obj",
    "results",
    "__pycache__",
))

DEFAULT_IGNORED_BASENAMES = frozenset((
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.lock",
    "poetry.lock",
    "composer.lock",
    "Gemfile.lock",
))

ALLOWLISTED_EMAILS = frozenset((
    "amp@ampcode.com",
    "noreply@anthropic.com",
    "noreply@github.com",
))

ALLOWLISTED_EMAIL_DOMAINS = frozenset((
    "example.com",
    "example.org",
    "example.net",
    "example",
    "invalid",
    "test",
    "localhost",
    "users.noreply.github.com",
))

ALLOWLISTED_PATH_USERS = frozenset((
    "dev",
    "user",
    "username",
    "you",
    "yourname",
    "alice",
    "bob",
    "runner",
    "vscode",
    "codespace",
    "circleci",
    "travis",
    "app",
    "node",
    "root",
    "admin",
    "test",
    "example",
    "<user>",
    "<username>",
    "...",
))

_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?![A-Za-z0-9_(])"
)
_PHONE_RE = re.compile(
    r"\([2-9]\d{2}\)\s*[2-9]\d{2}-\d{4}|\+1-[2-9]\d{2}-[2-9]\d{2}-\d{4}"
)
_SSN_RE = re.compile(
    r"(?<![A-Za-z0-9-])(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}(?![A-Za-z0-9-])"
)
# Exclude '.' before the number, '.\d' after it, and hex digits 'a-f'/'A-F' on
# boundaries so float64 fractions (0.43301270189221935, 4532015112830366.5) and
# SHA-256 hex digests do not false-positive while sentence-ending periods still match.
_CARD_RE = re.compile(
    r"(?<![\dA-Fa-f.-])(?:\d[- ]?){12,18}\d(?![\dA-Fa-f-]|\.\d)"
)
_WIN_PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^/\\\s\"'<>|`]+", re.IGNORECASE)
_UNIX_PATH_RE = re.compile(
    r"(?:^|file://|[\s\"'=(`:[,;])(/(?:Users|home)/[A-Za-z0-9._-]+)(?=[/\s\"')`,;:\]}]|$)",
    re.IGNORECASE,
)
_USER_SEGMENT_RE = re.compile(r"(?:^|/)(?:users|home)/([^/\s]+)", re.IGNORECASE)
_SECRET_PATTERNS: Tuple[Tuple[str, re.Pattern], ...] = (
    ("private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----")),
    (
        "secret_token",
        re.compile(
            r"\b(?:sk-(?:or-v1-|proj-|ant-|svcacct-|admin-)[A-Za-z0-9_-]{20,}"
            r"|sk_live_[A-Za-z0-9]{20,}"
            r"|gh[pousr]_[A-Za-z0-9]{20,}"
            r"|github_pat_[A-Za-z0-9_]{20,}"
            r"|(?:AKIA|ASIA)[0-9A-Z]{16}"
            r"|AIza[0-9A-Za-z_-]{35}"
            r"|xox[baprs]-[A-Za-z0-9-]{10,})\b"
        ),
    ),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
)


def normalize_rel_path(rel_path: str) -> str:
    """Convert a relative path to forward-slash POSIX form without leading './'."""
    norm = rel_path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    return norm


def is_allowlisted_email(email: str) -> bool:
    """Return True for RFC 2606 example or synthetic/noreply addresses."""
    trimmed = email.strip().lower()
    if "@" not in trimmed:
        return False
    if trimmed in ALLOWLISTED_EMAILS:
        return True
    domain = trimmed.rsplit("@", 1)[1]
    return domain in ALLOWLISTED_EMAIL_DOMAINS or any(
        domain.endswith("." + safe) for safe in ALLOWLISTED_EMAIL_DOMAINS
    )


def is_allowlisted_local_path(path_text: str) -> bool:
    """Return True when a home directory path uses a generic placeholder username."""
    normalized = re.sub(r"[\\/]+", "/", path_text)
    match = _USER_SEGMENT_RE.search(normalized)
    if not match:
        return False
    return match.group(1).lower() in ALLOWLISTED_PATH_USERS


def is_card_brand_prefix(digits: str) -> bool:
    """Return True if a cleaned 13..19 digit string starts with Visa/MC/Amex/Discover."""
    if not (13 <= len(digits) <= 19) or not digits.isdigit():
        return False
    first2 = int(digits[:2])
    first4 = int(digits[:4])
    return (
        digits[0] == "4"
        or first2 in (34, 37)
        or 22 <= first2 <= 27
        or 51 <= first2 <= 55
        or first4 == 6011
        or first2 == 65
    )


def passes_luhn_check(digits: str) -> bool:
    """Validate a payment card candidate with the Luhn checksum."""
    cleaned = re.sub(r"[\s-]", "", digits)
    if not cleaned.isdigit() or not (13 <= len(cleaned) <= 19) or len(set(cleaned)) == 1:
        return False
    total = 0
    double = False
    for ch in reversed(cleaned):
        val = int(ch)
        if double:
            val *= 2
            if val > 9:
                val -= 9
        total += val
        double = not double
    return total % 10 == 0


def redact_match(match: str, rule: str) -> str:
    """Mask a finding so logs never print raw secrets or PII."""
    trimmed = match.strip()
    if rule == "private_key":
        return "[REDACTED_PRIVATE_KEY]"
    if len(trimmed) <= 6:
        return "***"
    if rule == "email" and "@" in trimmed:
        local, domain = trimmed.rsplit("@", 1)
        return local[0] + "***@" + domain[:2] + "***"
    return trimmed[:3] + "***" + trimmed[-2:]


def _has_inline_ignore(line: str) -> bool:
    return any(marker in line for marker in INLINE_IGNORE_MARKERS)


def scan_line(line: str, line_number: int, secrets_only: bool = False) -> List[Dict[str, Any]]:
    """Scan a single line for secrets and (unless secrets_only or inline-ignored) contact/financial/path PII."""
    if _has_inline_ignore(line):
        secrets_only = True
    hits: List[Dict[str, Any]] = []
    if not secrets_only:
        for match in _EMAIL_RE.finditer(line):
            email = match.group(0)
            if not is_allowlisted_email(email):
                hits.append({"rule": "email", "match": email, "line": line_number, "column": match.start() + 1})
        for match in _PHONE_RE.finditer(line):
            digits = re.sub(r"\D", "", match.group(0))
            if not digits[-7:].startswith("55501"):
                hits.append({"rule": "phone", "match": match.group(0), "line": line_number, "column": match.start() + 1})
        for match in _SSN_RE.finditer(line):
            hits.append({"rule": "ssn", "match": match.group(0), "line": line_number, "column": match.start() + 1})
        for match in _CARD_RE.finditer(line):
            raw = re.sub(r"[- ]", "", match.group(0))
            if is_card_brand_prefix(raw) and passes_luhn_check(raw):
                hits.append({"rule": "credit_card", "match": match.group(0), "line": line_number, "column": match.start() + 1})
        for match in _WIN_PATH_RE.finditer(line):
            path_text = match.group(0)
            if not is_allowlisted_local_path(path_text):
                hits.append({"rule": "local_user_path", "match": path_text, "line": line_number, "column": match.start() + 1})
        for match in _UNIX_PATH_RE.finditer(line):
            path_text = match.group(1)
            if not is_allowlisted_local_path(path_text):
                hits.append({"rule": "local_user_path", "match": path_text, "line": line_number, "column": match.start(1) + 1})
    for rule, pattern in _SECRET_PATTERNS:
        for match in pattern.finditer(line):
            hits.append({"rule": rule, "match": match.group(0), "line": line_number, "column": match.start() + 1})
    hits.sort(key=lambda item: (item["line"], item["column"], item["rule"]))
    return hits


def _inflate_capped(payload: bytes) -> Optional[str]:
    try:
        decomp = zlib.decompressobj()
        out = decomp.decompress(payload, MAX_PNG_METADATA_DECOMPRESSED_BYTES)
        return out.decode("utf-8", errors="replace")
    except zlib.error:
        return None


def _decode_png_chunk(chunk_type: str, data: bytes) -> str:
    if chunk_type == "tEXt":
        return data.decode("utf-8", errors="replace").replace("\x00", ": ")
    if chunk_type == "eXIf":
        return re.sub(r"[^\x20-\x7e]+", " ", data.decode("latin-1"))
    if chunk_type == "zTXt":
        nul = data.find(b"\x00")
        if nul < 0 or nul + 2 > len(data):
            return ""
        keyword = data[:nul].decode("utf-8", errors="replace")
        inflated = _inflate_capped(data[nul + 2 :])
        return f"{keyword}: {inflated}" if inflated is not None else keyword
    nul = data.find(b"\x00")
    if nul < 0 or nul + 3 > len(data):
        return ""
    keyword = data[:nul].decode("utf-8", errors="replace")
    comp_flag = data[nul + 1]
    rest = data[nul + 3 :]
    lang_end = rest.find(b"\x00")
    if lang_end < 0:
        return keyword
    trans_end = rest.find(b"\x00", lang_end + 1)
    if trans_end < 0:
        return keyword
    payload = rest[trans_end + 1 :]
    if comp_flag == 1:
        inflated = _inflate_capped(payload)
        return f"{keyword}: {inflated}" if inflated is not None else keyword
    return f"{keyword}: {payload.decode('utf-8', errors='replace')}"


def scan_png_metadata(buf: bytes, rel_path: str, secrets_only: bool = False) -> List[Dict[str, Any]]:
    """Inspect PNG text/EXIF chunks for embedded PII or local user paths."""
    if len(buf) < 8 or buf[:8] != PNG_SIGNATURE:
        return []
    findings: List[Dict[str, Any]] = []
    offset = 8
    norm_path = normalize_rel_path(rel_path)
    while offset + 12 <= len(buf):
        length = struct.unpack(">I", buf[offset : offset + 4])[0]
        chunk_type = buf[offset + 4 : offset + 8].decode("ascii", errors="replace")
        data_start = offset + 8
        data_end = data_start + length
        if data_end + 4 > len(buf):
            break
        if chunk_type in PNG_TEXT_CHUNKS and length > 0:
            decoded = _decode_png_chunk(chunk_type, buf[data_start:data_end])
            for line in decoded.splitlines():
                for hit in scan_line(line, 0, secrets_only=secrets_only):
                    findings.append({
                        "file": norm_path,
                        "rule": hit["rule"],
                        "redacted": redact_match(hit["match"], hit["rule"]),
                        "line": 0,
                        "column": 0,
                        "context": f"PNG {chunk_type} chunk",
                    })
        offset = data_end + 4
    return findings


def load_ignore_rules(workspace_root: Path) -> List[str]:
    """Read optional root .pii-ignore rules, ignoring symlinks and traversal entries."""
    ignore_path = workspace_root / IGNORE_FILENAME
    if not ignore_path.exists() or ignore_path.is_symlink() or not ignore_path.is_file():
        return []
    rules: List[str] = []
    for raw in ignore_path.read_text(encoding="utf-8").splitlines():
        trimmed = raw.strip()
        if not trimmed or trimmed.startswith("#"):
            continue
        norm = normalize_rel_path(trimmed)
        if not norm or norm.startswith("/") or ".." in norm.split("/"):
            continue
        rules.append(norm)
    return rules


def is_path_ignored(rel_path: str, rules: Sequence[str]) -> bool:
    """Return True if a workspace-relative POSIX path matches any ignore rule."""
    norm = normalize_rel_path(rel_path)
    for raw_rule in rules:
        rule = normalize_rel_path(raw_rule)
        if not rule:
            continue
        if rule.endswith("/"):
            if norm.startswith(rule):
                return True
        elif rule.startswith("*."):
            if norm.endswith(rule[1:]):
                return True
        elif norm == rule or norm.startswith(rule + "/"):
            return True
    return False


def _list_files_via_git(workspace_root: Path) -> Optional[List[str]]:
    try:
        top = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=workspace_root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        real_ws = workspace_root.resolve()
        real_top = Path(top).resolve()
        real_ws.relative_to(real_top)
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=workspace_root,
            check=True,
            capture_output=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None
    return [normalize_rel_path(item) for item in out.decode("utf-8", errors="replace").split("\x00") if item]


def _walk_workspace_files(workspace_root: Path) -> List[str]:
    results: List[str] = []
    for dirpath, dirnames, filenames in os.walk(workspace_root):
        current = Path(dirpath)
        kept_dirs: List[str] = []
        for name in sorted(dirnames):
            child = current / name
            if name in DEFAULT_IGNORED_DIRS or child.is_symlink() or (child / ".git").exists():
                continue
            kept_dirs.append(name)
        dirnames[:] = kept_dirs
        for name in sorted(filenames):
            file_path = current / name
            if file_path.is_symlink():
                continue
            results.append(normalize_rel_path(file_path.relative_to(workspace_root).as_posix()))
    return sorted(results)


def _is_likely_binary(buf: bytes) -> bool:
    return b"\x00" in buf[:8192]


def scan_workspace(
    workspace_root: Path,
    use_git_ls_files: bool = True,
    extra_ignore_rules: Sequence[str] = (),
    max_text_bytes: int = DEFAULT_MAX_TEXT_BYTES,
) -> Dict[str, Any]:
    """Scan all eligible files in workspace_root and return a structured report."""
    abs_root = workspace_root.resolve()
    if not abs_root.exists() or not abs_root.is_dir():
        raise ValueError(f"PII scan target must be an existing directory: {abs_root}")
    rules = load_ignore_rules(abs_root) + [
        norm for norm in (normalize_rel_path(r) for r in extra_ignore_rules) if norm
    ]
    candidates = (_list_files_via_git(abs_root) if use_git_ls_files else None)
    if candidates is None:
        candidates = _walk_workspace_files(abs_root)

    findings: List[Dict[str, Any]] = []
    files_scanned = 0
    files_skipped = 0
    for rel_path in candidates:
        norm_rel = normalize_rel_path(rel_path)
        if os.path.basename(norm_rel) in DEFAULT_IGNORED_BASENAMES:
            files_skipped += 1
            continue
        secrets_only = is_path_ignored(norm_rel, rules)
        abs_file = abs_root / norm_rel
        if not abs_file.exists() or abs_file.is_symlink() or not abs_file.is_file():
            files_skipped += 1
            continue
        size = abs_file.stat().st_size
        if norm_rel.lower().endswith(".png"):
            if size > MAX_PNG_BYTES:
                files_skipped += 1
                continue
            files_scanned += 1
            findings.extend(scan_png_metadata(abs_file.read_bytes(), norm_rel, secrets_only=secrets_only))
            continue
        if size > max_text_bytes:
            files_skipped += 1
            continue
        buf = abs_file.read_bytes()
        if _is_likely_binary(buf):
            files_skipped += 1
            continue
        files_scanned += 1
        for idx, line in enumerate(buf.decode("utf-8", errors="replace").splitlines(), 1):
            for hit in scan_line(line, idx, secrets_only=secrets_only):
                findings.append({
                    "file": norm_rel,
                    "rule": hit["rule"],
                    "redacted": redact_match(hit["match"], hit["rule"]),
                    "line": hit["line"],
                    "column": hit["column"],
                })

    findings.sort(key=lambda f: (f["file"], f["line"], f["column"], f["rule"]))
    return {
        "ok": len(findings) == 0,
        "workspace_root": str(abs_root),
        "files_scanned": files_scanned,
        "files_skipped": files_skipped,
        "findings": findings,
    }


def format_report_text(report: Dict[str, Any]) -> str:
    """Format a scan report using only redacted previews."""
    if report["ok"]:
        return (
            f"PII & Secret Scan PASSED "
            f"({report['files_scanned']} files scanned, {report['files_skipped']} skipped, 0 findings)."
        )
    lines = [
        f"PII & Secret Scan FAILED "
        f"({len(report['findings'])} finding(s) across {report['files_scanned']} files):"
    ]
    for finding in report["findings"]:
        if finding["line"] > 0:
            loc = f"{finding['file']}:{finding['line']}:{finding['column']}"
        else:
            ctx = f" ({finding['context']})" if finding.get("context") else ""
            loc = f"{finding['file']}{ctx}"
        lines.append(f"  - [{finding['rule']}] {loc} -> {finding['redacted']}")
    lines.append(
        "Sanitize the finding(s) above, or add an inline `pii-ignore` comment / `.pii-ignore` entry for vetted non-secret fixtures."
    )
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Scan repository files and PNG metadata for PII and secrets.")
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[1], help="Directory to scan")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON report")
    parser.add_argument("--no-git", action="store_true", help="Walk the filesystem instead of using git ls-files")
    args = parser.parse_args(argv)
    report = scan_workspace(args.workspace, use_git_ls_files=not args.no_git)
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(format_report_text(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
