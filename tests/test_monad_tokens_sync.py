from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_monad_theme_cs_matches_upstream_design_tokens() -> None:
    tokens_path = ROOT / "design-tokens" / "colors.json"
    if not tokens_path.exists():
        # Submodule not initialized in shallow checkouts; skip only if absent
        return
    tokens = json.loads(tokens_path.read_text(encoding="utf-8"))
    cs_text = (ROOT / "plugin" / "Hawa.Shared" / "src" / "MonadTheme.cs").read_text(encoding="utf-8")

    expected_rgbs = {
        "Light Background": tokens["Light_Mode"]["General_UI_Colors"]["Background"]["rgb"],
        "Light PrimaryText": tokens["Light_Mode"]["General_UI_Colors"]["Primary_Text"]["rgb"],
        "Light SignalAlert": tokens["Light_Mode"]["Signal_Text_Colors"]["Alert_Text"]["rgb"],
        "Dark Background": tokens["Default_Colors"]["General_UI_Colors"]["Background"]["rgb"],
        "Dark PrimaryText": tokens["Default_Colors"]["General_UI_Colors"]["Primary_Text"]["rgb"],
        "Dark SignalInfo": tokens["Default_Colors"]["Signal_Colors"]["Information"]["rgb"],
        "Dark SignalStart": tokens["Default_Colors"]["Signal_Colors"]["Start"]["rgb"],
        "Dark SignalEnd": tokens["Default_Colors"]["Signal_Colors"]["End"]["rgb"],
        "Dark SignalAlert": tokens["Default_Colors"]["Signal_Colors"]["Alert_Text_Dark"]["rgb"],
    }
    found = [tuple(int(x) for x in m) for m in re.findall(r"new\((\d+),\s*(\d+),\s*(\d+)\)", cs_text)]
    for label, rgb in expected_rgbs.items():
        assert tuple(rgb) in found, f"Missing upstream Monad token {label} = {rgb} in MonadTheme.cs"
