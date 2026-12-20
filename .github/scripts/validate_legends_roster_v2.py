#!/usr/bin/env python3
"""Validate the staged nine-character Legends roster without importing game assets."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "data" / "legends-roster-v2.json"

EXPECTED = {
    554: ("DBL61-01U", "hero", "ULTRA"),
    508: ("DBL54-05U", "support", "ULTRA"),
    495: ("DBL51-03U", "support", "ULTRA"),
    735: ("DBL97-01U", "support", "ULTRA"),
    680: ("DBL85-01U", "support", "ULTRA"),
    730: ("DBL95-02L", "support", "LEGEND"),
    751: ("DBL101-01L", "support", "LEGEND"),
    726: ("DBL94-04L", "support", "LEGEND"),
    717: ("DBL92-01L", "support", "LEGEND"),
}

def main() -> None:
    data = json.loads(PATH.read_text(encoding="utf-8"))
    assert data.get("schema_version") == 2
    chars = data.get("characters")
    assert isinstance(chars, list) and len(chars) == 9, "expected exactly nine roster entries"
    by_id = {entry["id"]: entry for entry in chars}
    assert len(by_id) == 9, "duplicate character IDs"
    assert set(by_id) == set(EXPECTED), f"unexpected roster IDs: {sorted(by_id)}"
    for cid, (code, role, rarity) in EXPECTED.items():
        item = by_id[cid]
        assert item["code"] == code, f"{cid}: incorrect DBL code"
        assert item["role"] == role, f"{cid}: incorrect role"
        assert item["rarity"] == rarity, f"{cid}: incorrect rarity"
        assert item["page"] == f"https://dblegends.net/character/{cid}"
        assert item["public_asset_status"] == "blocked_pending_rights_review"
        assert item["gif_target"].startswith("assets/legends/") and item["gif_target"].endswith(".gif")
    support = [entry for entry in chars if entry["role"] == "support"]
    assert len(support) == 8
    assert sum(entry["rarity"] == "ULTRA" for entry in support) == 4
    assert sum(entry["rarity"] == "LEGEND" for entry in support) == 4
    assert data["counts"] == {
        "total": 9, "main_hero": 1, "supporting": 8,
        "support_ultra": 4, "support_legend": 4,
    }
    print("LEGENDS ROSTER V2: PASS — 9 unique units, 1 hero, 8 supports, 4 ULTRA + 4 LEGEND.")
    print("Artwork remains staged locally; rights review is still a public-release blocker.")

if __name__ == "__main__":
    main()
