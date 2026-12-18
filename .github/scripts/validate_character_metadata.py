#!/usr/bin/env python3
"""Validate character metadata without treating source references as local scenes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "characters.json"


def fail(message: str) -> None:
    print(f"CHARACTER METADATA: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    try:
        data = json.loads(DATA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read characters.json: {exc}")

    characters = data.get("characters")
    if not isinstance(characters, list) or len(characters) != 9:
        fail("expected exactly nine records: one hero and eight supporting units")

    seen: set[int] = set()
    hero_count = 0
    support_count = 0
    for index, character in enumerate(characters):
        if not isinstance(character, dict):
            fail(f"characters[{index}] must be an object")
        character_id = character.get("id")
        if not isinstance(character_id, int) or character_id in seen:
            fail(f"characters[{index}].id must be a unique integer")
        seen.add(character_id)

        role = character.get("role")
        if role == "hero":
            hero_count += 1
        elif role == "support":
            support_count += 1
        else:
            fail(f"{character_id}: role must be hero or support")

        animation = character.get("animation")
        if not isinstance(animation, dict):
            fail(f"{character_id}: animation must be a structured status object")
        required = {
            "source_reference",
            "source_reference_status",
            "local_scene_path",
            "local_scene_available",
            "README_body_motion",
            "README_effect_motion",
            "anatomical_rig_status",
        }
        missing = required - set(animation)
        if missing:
            fail(f"{character_id}: animation metadata missing {sorted(missing)}")

        local_available = animation["local_scene_available"]
        local_path = animation["local_scene_path"]
        if not isinstance(local_available, bool):
            fail(f"{character_id}: local_scene_available must be boolean")
        if local_available:
            if not isinstance(local_path, str) or not local_path.strip():
                fail(f"{character_id}: local scene marked available without a path")
            resolved = (ROOT / local_path).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                fail(f"{character_id}: local scene path escapes the repository")
            if not resolved.is_file():
                fail(f"{character_id}: local scene path does not exist: {local_path}")
        elif local_path is not None:
            fail(f"{character_id}: unavailable local scene must use local_scene_path=null")

        source_reference = animation["source_reference"]
        source_status = animation["source_reference_status"]
        if source_reference is None:
            if source_status != "no_verified_source_animation":
                fail(f"{character_id}: null source reference must be marked no_verified_source_animation")
        elif not isinstance(source_reference, str) or not source_reference.strip():
            fail(f"{character_id}: source_reference must be a non-empty string or null")

        if source_status == "reference_only_not_bundled" and local_available:
            fail(f"{character_id}: source reference cannot be labeled not-bundled and locally available")
        if not isinstance(animation["README_effect_motion"], list):
            fail(f"{character_id}: README_effect_motion must be an array")

    if hero_count != 1 or support_count != 8:
        fail(f"expected one hero and eight supports, got {hero_count} hero / {support_count} support")

    print("CHARACTER METADATA: PASS")
    print(f"  records: {len(characters)} (1 hero, 8 support)")
    print("  local scene availability is explicit; source references are not treated as bundled assets")


if __name__ == "__main__":
    main()
