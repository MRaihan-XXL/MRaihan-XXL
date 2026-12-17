#!/usr/bin/env python3
"""Audit the provenance and release readiness of Dragon Ball Legends profile art.

Default mode is report-only so development branches can continue while unresolved
assets are inventoried. Use --strict for a release gate; it exits non-zero if any
asset lacks documented permission evidence.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "asset-provenance.json"
CHARACTERS = ROOT / "data" / "characters.json"


def fail(message: str) -> None:
    print(f"ASSET PROVENANCE: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="fail if any asset is not rights-cleared")
    args = parser.parse_args()

    if not MANIFEST.is_file() or not CHARACTERS.is_file():
        fail("manifest or character metadata is missing")

    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        characters = json.loads(CHARACTERS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"could not parse provenance inputs: {exc}")

    entries = manifest.get("assets")
    if manifest.get("schema_version") != 1 or not isinstance(entries, list):
        fail("unsupported manifest schema or missing assets list")

    expected = {str(item["id"]): item for item in characters.get("characters", [])}
    actual = {}
    for entry in entries:
        character_id = str(entry.get("character_id", ""))
        if not character_id or character_id in actual:
            fail(f"missing or duplicate character_id: {character_id!r}")
        actual[character_id] = entry

    if set(actual) != set(expected):
        fail(
            "manifest IDs differ from characters.json: "
            f"missing={sorted(set(expected) - set(actual))}, "
            f"extra={sorted(set(actual) - set(expected))}"
        )

    unresolved = []
    for character_id, entry in actual.items():
        character = expected[character_id]
        if entry.get("display") != character.get("name"):
            fail(f"{character_id}: display name does not match characters.json")
        if entry.get("rarity") != character.get("rarity"):
            fail(f"{character_id}: rarity does not match characters.json")
        if entry.get("art") != character.get("art"):
            fail(f"{character_id}: artwork path does not match characters.json")
        art_path = ROOT / entry["art"]
        if not art_path.is_file():
            fail(f"{character_id}: referenced artwork is missing: {entry['art']}")
        if not entry.get("art_source"):
            fail(f"{character_id}: source URL/reference is missing")
        if entry.get("rights_status") != "approved" or not entry.get("permission_evidence"):
            unresolved.append((character_id, entry.get("display", "unknown"), entry.get("rights_status", "missing")))

    print("ASSET PROVENANCE: INVENTORY PASS")
    print(f"  character records: {len(actual)}")
    print(f"  local artwork paths verified: {len(actual)}")
    print(f"  rights-cleared assets: {len(actual) - len(unresolved)}")
    print(f"  rights review required: {len(unresolved)}")
    for character_id, display, status in unresolved:
        print(f"  REVIEW REQUIRED — {character_id} {display}: {status}")

    if args.strict and unresolved:
        fail(f"{len(unresolved)} character assets are not cleared for public release")
    if unresolved:
        print("  release gate: BLOCKED until permission evidence is recorded or the asset is replaced")
    else:
        print("  release gate: PASS")


if __name__ == "__main__":
    main()
