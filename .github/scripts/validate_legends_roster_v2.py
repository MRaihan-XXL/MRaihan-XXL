#!/usr/bin/env python3
"""Validate the staged nine-character Legends roster without importing game assets."""
from __future__ import annotations

import base64
import hashlib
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

def validate_asset_and_card(cid: int, item: dict) -> None:
    asset = item.get("public_asset")
    assert isinstance(asset, dict), f"{cid}: missing public_asset record"
    rel = asset.get("path", "")
    assert rel == f"assets/legends/characters/{cid}.webp", f"{cid}: unexpected asset path {rel!r}"
    asset_path = ROOT / rel
    assert asset_path.is_file(), f"{cid}: asset file missing: {rel}"
    raw = asset_path.read_bytes()
    assert raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f"{cid}: asset is not a WebP file"
    assert hashlib.sha256(raw).hexdigest() == asset.get("sha256"), f"{cid}: asset sha256 mismatch"
    assert asset.get("bytes") == len(raw), f"{cid}: asset byte count mismatch"
    inputs = item.get("local_inputs")
    assert isinstance(inputs, list) and inputs, f"{cid}: local source inputs not recorded"
    for entry in inputs:
        assert entry.get("file") and len(entry.get("sha256", "")) == 64, f"{cid}: incomplete source hash record"
    if cid == 735:
        assert len(inputs) == 2, "735: dual unit must record both source characters"
    svg_path = ROOT / "assets" / "legends" / (item["gif_target"].rsplit("/", 1)[-1][:-4] + ".svg")
    assert svg_path.is_file(), f"{cid}: roster SVG missing: {svg_path.name}"
    svg = svg_path.read_text(encoding="utf-8")
    assert f'data-roster-id="{cid}"' in svg, f"{cid}: SVG metadata id missing"
    assert f'data-asset="{rel}"' in svg, f"{cid}: SVG asset metadata mismatch"
    encoded = base64.b64encode(raw).decode("ascii")
    assert f"data:image/webp;base64,{encoded}" in svg, f"{cid}: SVG does not embed the current asset"
    assert item["page"] in svg, f"{cid}: SVG source attribution missing"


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
        validate_asset_and_card(cid, item)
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
