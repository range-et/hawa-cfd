"""Tests for tools/check_pii.py (100% function and line coverage)."""
from __future__ import annotations

import json
from pathlib import Path
import runpy
import struct
import subprocess
import sys
import zlib

import pytest

try:
    import check_pii
except ImportError:  # pragma: no cover - repo root without tools/ on sys.path
    from tools import check_pii


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def _make_png(chunks: list) -> bytes:
    ihdr = _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    iend = _png_chunk(b"IEND", b"")
    return check_pii.PNG_SIGNATURE + ihdr + b"".join(chunks) + iend


def test_allowlists_and_luhn_and_redaction():
    assert check_pii.normalize_rel_path(r"./a\b/c.py") == "a/b/c.py"
    assert not check_pii.is_allowlisted_email("no-at-sign")
    assert check_pii.is_allowlisted_email("noreply@github.com")
    assert check_pii.is_allowlisted_email("alice@sub.example.com")
    assert not check_pii.is_allowlisted_email("alice" + "@" + "company.org")

    assert not check_pii.is_allowlisted_local_path("/opt/app")
    assert check_pii.is_allowlisted_local_path(r"C:\Users\runner\repo")
    assert not check_pii.is_allowlisted_local_path("/Users/" + "jdoe/repo")

    assert check_pii.is_card_brand_prefix("4111" + "1111" * 3)
    assert check_pii.is_card_brand_prefix("5500" + "0000" * 2 + "0004")
    assert check_pii.is_card_brand_prefix("2221" + "0000" * 2 + "0009")
    assert check_pii.is_card_brand_prefix("3400" + "0000" * 2 + "009")
    assert check_pii.is_card_brand_prefix("6011" + "0000" * 2 + "0004")
    assert not check_pii.is_card_brand_prefix("123456")
    assert not check_pii.is_card_brand_prefix("9999" + "9999" * 3)

    assert check_pii.passes_luhn_check("4532-" + "0151-" + "1283-" + "0366")
    assert not check_pii.passes_luhn_check("4532-" + "0151-" + "1283-" + "0367")
    assert not check_pii.passes_luhn_check("4444" + "4444" * 3)
    assert not check_pii.passes_luhn_check("abc")

    assert check_pii.redact_match("-----BEGIN RSA " + "PRIVATE KEY-----", "private_key") == "[REDACTED_PRIVATE_KEY]"
    assert check_pii.redact_match("short", "secret_token") == "***"
    assert check_pii.redact_match("alice" + "@" + "company.org", "email") == "a***@co***"
    assert check_pii.redact_match("123-" + "45-" + "6789", "ssn") == "123***89"


def test_scan_line_detects_all_rules_and_skips_scientific_false_positives():
    email_line = "contact: " + "jane" + "@" + "acme.io"
    assert [h["rule"] for h in check_pii.scan_line(email_line, 1)] == ["email"]
    assert check_pii.scan_line("contact: jane@example.com", 1) == []
    assert check_pii.scan_line("result = rotation@np.asarray(x)@rotation.T", 1) == []

    phone_line = "call +1-415-" + "867-5309 or (212) 555-0199"
    assert [h["rule"] for h in check_pii.scan_line(phone_line, 2)] == ["phone"]

    ssn_line = "id=" + "123-" + "45-" + "6789"
    assert [h["rule"] for h in check_pii.scan_line(ssn_line, 3)] == ["ssn"]

    card_line = "card=" + "4532 " + "0151 " + "1283 " + "0366"
    assert [h["rule"] for h in check_pii.scan_line(card_line, 4)] == ["credit_card"]
    assert [h["rule"] for h in check_pii.scan_line("Card: " + "4532 " + "0151 " + "1283 " + "0366.", 4)] == ["credit_card"]
    # Scientific float64 fractions, decimal-suffixed floats, and SHA-256 hex digests must not false-positive.
    assert check_pii.scan_line("physical time 0.43301270189221935 s", 5) == []
    assert check_pii.scan_line("value = " + "4532" + "0151" + "1283" + "0366.5", 5) == []
    assert check_pii.scan_line('"sha256": "abcdf474519823745123456754def"', 6) == []

    win_path = "C:\\Users\\" + "jdoe\\project"
    unix_path = "path=/Users/" + "jdoe/project"
    assert [h["rule"] for h in check_pii.scan_line(win_path, 7)] == ["local_user_path"]
    assert [h["rule"] for h in check_pii.scan_line(unix_path, 8)] == ["local_user_path"]
    assert check_pii.scan_line("C:\\Users\\user\\project /home/runner/repo", 9) == []

    key_line = "-----BEGIN RSA " + "PRIVATE KEY-----"
    tok_line = "ghp_" + "A" * 24
    jwt_line = "eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + "." + "c" * 12
    assert [h["rule"] for h in check_pii.scan_line(key_line, 10)] == ["private_key"]
    assert [h["rule"] for h in check_pii.scan_line(tok_line, 11)] == ["secret_token"]
    assert [h["rule"] for h in check_pii.scan_line(jwt_line, 12)] == ["jwt"]

    assert check_pii.scan_line(email_line + "  # pii-ignore", 13) == []
    assert check_pii.scan_line(email_line + "  # slate-pii-ignore", 14) == []
    # Inline ignore markers must NEVER suppress secrets on the same line (even with secrets_only).
    assert [h["rule"] for h in check_pii.scan_line(email_line + " " + tok_line + "  # pii-ignore", 15)] == ["secret_token"]
    assert [h["rule"] for h in check_pii.scan_line(key_line + "  # slate-pii-ignore", 16)] == ["private_key"]
    assert [h["rule"] for h in check_pii.scan_line(jwt_line + "  # pii-ignore", 17)] == ["jwt"]


def test_png_metadata_scanning_covers_all_chunk_types():
    assert check_pii.scan_png_metadata(b"not a png", "a.png") == []
    secret_email = "owner" + "@" + "private.org"
    ztxt_bad = _png_chunk(b"zTXt", b"Comment\x00\x00not-valid-zlib")
    ztxt_short = _png_chunk(b"zTXt", b"x")
    ztxt_good = _png_chunk(b"zTXt", b"Author\x00\x00" + zlib.compress(secret_email.encode("utf-8")))
    text_good = _png_chunk(b"tEXt", ("Path\x00/Users/" + "jdoe/img.png").encode("utf-8"))
    exif_good = _png_chunk(b"eXIf", b"\x00\x01" + secret_email.encode("latin-1"))
    itxt_short = _png_chunk(b"iTXt", b"k")
    itxt_no_lang = _png_chunk(b"iTXt", b"k\x00\x00nolang")
    itxt_no_trans = _png_chunk(b"iTXt", b"k\x00\x00en\x00notrans")
    itxt_plain = _png_chunk(b"iTXt", b"Note\x00\x00\x00en\x00\x00" + secret_email.encode("utf-8"))
    itxt_comp = _png_chunk(b"iTXt", b"Note\x00\x01\x00en\x00\x00" + zlib.compress(secret_email.encode("utf-8")))
    itxt_bad_comp = _png_chunk(b"iTXt", b"Note\x00\x01\x00en\x00\x00badzlib")
    png = _make_png([
        ztxt_bad, ztxt_short, ztxt_good, text_good, exif_good,
        itxt_short, itxt_no_lang, itxt_no_trans, itxt_plain, itxt_comp, itxt_bad_comp,
    ])
    hits = check_pii.scan_png_metadata(png, "shots/cap.png")
    assert len(hits) == 5
    assert {h["context"] for h in hits} == {"PNG tEXt chunk", "PNG zTXt chunk", "PNG eXIf chunk", "PNG iTXt chunk"}
    assert all(h["line"] == 0 and secret_email not in h["redacted"] for h in hits)

    # Truncated chunk terminates cleanly without raising.
    truncated = check_pii.PNG_SIGNATURE + struct.pack(">I", 999) + b"tEXt" + b"abcd"
    assert check_pii.scan_png_metadata(truncated, "trunc.png") == []


def test_ignore_rules_and_workspace_scan_and_cli(tmp_path, monkeypatch, capsys):
    with pytest.raises(ValueError, match="existing directory"):
        check_pii.scan_workspace(tmp_path / "missing")
    not_a_dir = tmp_path / "file.txt"
    not_a_dir.write_text("hi", encoding="utf-8")
    with pytest.raises(ValueError, match="existing directory"):
        check_pii.scan_workspace(not_a_dir)

    assert check_pii.load_ignore_rules(tmp_path) == []
    assert check_pii.is_path_ignored("a/b.txt", ["", "a/", "*.log", "exact.txt"])
    assert check_pii.is_path_ignored("x.log", ["*.log"])
    assert check_pii.is_path_ignored("exact.txt", ["exact.txt"])
    assert not check_pii.is_path_ignored("other.py", ["a/", "*.log", "exact.txt"])

    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / ".pii-ignore").write_text("# comment\n\n/abs\n../escape\nignored_dir/\n*.bak\n", encoding="utf-8")
    assert check_pii.load_ignore_rules(ws) == ["ignored_dir/", "*.bak"]

    (ws / "ignored_dir").mkdir()
    (ws / "ignored_dir" / "secret.txt").write_text("alice" + "@" + "corp.com", encoding="utf-8")
    (ws / "skip.bak").write_text("alice" + "@" + "corp.com", encoding="utf-8")
    (ws / "package-lock.json").write_text("alice" + "@" + "corp.com", encoding="utf-8")
    (ws / "bin.dat").write_bytes(b"\x00\x01\x02")
    (ws / "huge.txt").write_text("x" * 200, encoding="utf-8")
    (ws / "clean.py").write_text("x = 0.43301270189221935\n", encoding="utf-8")
    (ws / "nested_sub").mkdir()
    (ws / "nested_sub" / ".git").mkdir()
    (ws / "nested_sub" / "leak.txt").write_text("alice" + "@" + "corp.com", encoding="utf-8")
    (ws / ".venv").mkdir()
    (ws / ".venv" / "leak.txt").write_text("alice" + "@" + "corp.com", encoding="utf-8")

    # Simulate a symlink skip cleanly without requiring Windows symlink privileges.
    fake_link = ws / "linked.txt"
    fake_link.write_text("alice" + "@" + "corp.com", encoding="utf-8")
    real_is_symlink = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: self.name == "linked.txt" or real_is_symlink(self))

    clean_report = check_pii.scan_workspace(ws, use_git_ls_files=False, max_text_bytes=100)
    assert clean_report["ok"] is True
    assert clean_report["files_scanned"] == 4  # .pii-ignore, clean.py, ignored_dir/secret.txt, skip.bak (secrets_only)
    assert "PASSED" in check_pii.format_report_text(clean_report)

    # Secrets inside .pii-ignore paths MUST still fail the gate.
    (ws / "ignored_dir" / "leaked_token.txt").write_text("ghp_" + "B" * 24 + "\n", encoding="utf-8")
    secret_in_ignored = check_pii.scan_workspace(ws, use_git_ls_files=False, max_text_bytes=100)
    assert secret_in_ignored["ok"] is False
    assert [f["rule"] for f in secret_in_ignored["findings"]] == ["secret_token"]
    (ws / "ignored_dir" / "leaked_token.txt").unlink()

    # Add a huge PNG (skipped) and a PNG with metadata leak plus a text leak.
    (ws / "big.png").write_bytes(check_pii.PNG_SIGNATURE)
    monkeypatch.setattr(check_pii, "MAX_PNG_BYTES", 4)
    small_png_report = check_pii.scan_workspace(ws, use_git_ls_files=False, max_text_bytes=100)
    assert small_png_report["ok"] is True
    monkeypatch.setattr(check_pii, "MAX_PNG_BYTES", 16 * 1024 * 1024)
    (ws / "big.png").write_bytes(_make_png([_png_chunk(b"tEXt", ("Author\x00/Users/" + "jdoe/a").encode("utf-8"))]))
    (ws / "leak.txt").write_text("email: " + "bob" + "@" + "realcorp.io\n", encoding="utf-8")

    bad_report = check_pii.scan_workspace(ws, use_git_ls_files=False, max_text_bytes=100)
    assert bad_report["ok"] is False
    assert len(bad_report["findings"]) == 2
    formatted = check_pii.format_report_text(bad_report)
    assert "FAILED" in formatted and "PNG tEXt chunk" in formatted and "realcorp" not in formatted

    # Exercise CLI text and JSON modes + git ls-files path (including deleted/missing file entry).
    assert check_pii.main(["--workspace", str(ws), "--no-git"]) == 1
    assert "FAILED" in capsys.readouterr().out
    assert check_pii.main(["--workspace", str(ws), "--no-git", "--json"]) == 1
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["ok"] is False and len(parsed["findings"]) == 2

    # Exercise git ls-files branch against a tiny git repo with a vanished tracked path.
    git_ws = tmp_path / "git_ws"
    git_ws.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=git_ws, check=True)
    (git_ws / "ok.txt").write_text("safe text\n", encoding="utf-8")
    (git_ws / "gone.txt").write_text("temp\n", encoding="utf-8")
    subprocess.run(["git", "add", "ok.txt", "gone.txt"], cwd=git_ws, check=True)
    (git_ws / "gone.txt").unlink()
    assert check_pii.main(["--workspace", str(git_ws)]) == 0
    assert "PASSED" in capsys.readouterr().out

    # Exercise __main__ entry point directly so 100% of lines execute without exclusions.
    monkeypatch.setattr(sys, "argv", ["check_pii.py", "--workspace", str(git_ws)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(Path(check_pii.__file__)), run_name="__main__")
    assert exc.value.code == 0
    assert "PASSED" in capsys.readouterr().out

    # Exercise _list_files_via_git failure fallback cleanly.
    assert check_pii.scan_workspace(tmp_path / "ws", use_git_ls_files=True, max_text_bytes=100)["ok"] is False
