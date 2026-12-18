#!/usr/bin/env python3
"""Validate the selected profile roster against the pinned DBLegends source snapshot."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "data" / "dblegends-roster-source-2026-12-18.json"
CHARACTERS = ROOT / "data" / "characters.json"


def fail(message: str) -> None:
    print(f"DBLEGENDS ROSTER: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    try:
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        dataset = json.loads(CHARACTERS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"could not read roster inputs: {exc}")

    if snapshot.get("schema_version") != 1:
        fail("unsupported source snapshot schema")
    source = snapshot.get("source", {})
    if source.get("canonical_filter_url") != "https://dblegends.net/characters?rar=LEGEND%2CULTRA":
        fail("canonical filter URL differs from the user's required source")
    counts = source.get("catalogue_counts", {})
    if counts != {"ULTRA": 32, "LEGEND": 17, "total": 49}:
        fail("catalogue count snapshot is inconsistent")
    if counts["ULTRA"] + counts["LEGEND"] != counts["total"]:
        fail("rarity counts do not add up to total")

    selected = snapshot.get("selected_roster")
    current = dataset.get("characters")
    if not isinstance(selected, list) or not isinstance(current, list):
        fail("selected roster or characters dataset is missing")

    by_id = {str(item.get("id")): item for item in current}
    if len(by_id) != len(current):
        fail("characters.json contains duplicate IDs")
    selected_ids = [str(item.get("id")) for item in selected]
    if len(selected_ids) != len(set(selected_ids)):
        fail("source snapshot contains duplicate selected IDs")

    support = [item for item in selected if item.get("role") == "support"]
    hero = [item for item in selected if item.get("role") == "hero"]
    if len(hero) != 1 or len(support) != 8 or len(selected) != 9:
        fail("expected exactly one hero plus eight support characters")

    rarity_counts = {
        rarity: sum(item.get("rarity") == rarity for item in support)
        for rarity in ("ULTRA", "LEGEND")
    }
    if rarity_counts != snapshot.get("support_distribution"):
        fail("support rarity distribution differs from the declared 4+4 split")
    if rarity_counts != {"ULTRA": 4, "LEGEND": 4}:
        fail("support roster must contain exactly four ULTRA and four LEGEND units")

    for item in selected:
        character_id = str(item.get("id", ""))
        current_item = by_id.get(character_id)
        if current_item is None:
            fail(f"{character_id}: selected ID is missing from characters.json")
        for key in ("code", "name", "rarity", "role"):
            if item.get(key) != current_item.get(key):
                fail(f"{character_id}: {key} differs between source snapshot and characters.json")
        expected_url = f"https://dblegends.net/character/{character_id}"
        if item.get("detail_url") != expected_url or current_item.get("source") != expected_url:
            fail(f"{character_id}: character detail URL does not match the selected ID")
        suffix = "U" if item["rarity"] == "ULTRA" else "L" if item["rarity"] == "LEGEND" else ""
        if not suffix or not re.fullmatch(r"DBL\\d{2,3}-\\d{2}[UL]", item["code"]):
            fail(f"{character_id}: unsupported rarity or card code format")
        if not item["code"].endswith(suffix):
            fail(f"{character_id}: card code suffix conflicts with rarity")

    main_hero = hero[0]
    if main_hero["id"] != 554 or main_hero["code"] != "DBL61-01U" or main_hero["name"] != "Super Saiyan God SS Vegito":
        fail("the established SSB Vegito hero identity must remain unchanged")

    print("DBLEGENDS ROSTER: PASS")
    print(f"  catalogue snapshot: {counts['total']} units ({counts['ULTRA']} ULTRA, {counts['LEGEND']} LEGEND)")
    print("  selected profile roster: 1 SSB Vegito hero + 8 support units")
    print("  support distribution: 4 ULTRA + 4 LEGEND")
    print("  IDs, card codes, names, rarity, roles and detail URLs match characters.json")
    print("  ranking claim: none — roster source is not a tier list")
    print("  artwork rights: separate release gate; no permission is inferred from the source listing")


if __name__ == "__main__":
    main()
