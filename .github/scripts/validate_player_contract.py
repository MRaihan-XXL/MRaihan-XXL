#!/usr/bin/env python3
"""Validate the player manifest contract and runtime safety invariants."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAYER = ROOT / "player"
SCHEMA = PLAYER / "scene.schema.json"
HTML = PLAYER / "index.html"
SCRIPT = PLAYER / "player.js"
CSS = PLAYER / "player.css"
README = PLAYER / "README.md"


def fail(message: str) -> None:
    raise SystemExit(f"PLAYER CONTRACT: FAIL — {message}")


def main() -> None:
    try:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"scene schema missing or invalid: {exc}")

    if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
        fail("scene schema must be a closed object")
    if set(schema.get("required", [])) != {"title", "fps", "frames"}:
        fail("scene schema must require title, fps and frames")

    props = schema.get("properties", {})
    if props.get("title", {}).get("maxLength") != 120:
        fail("title must be capped at 120 characters")
    if props.get("fps", {}).get("minimum") != 1 or props.get("fps", {}).get("maximum") != 60:
        fail("fps bounds must be 1..60")

    frames = props.get("frames", {})
    if frames.get("minItems") != 2 or frames.get("maxItems") != 600 or frames.get("uniqueItems") is not True:
        fail("frame count must be 2..600 and paths must be unique")
    if frames.get("items", {}).get("maxLength") != 180:
        fail("frame paths must be capped at 180 characters")
    try:
        pattern = re.compile(frames.get("items", {}).get("pattern", ""))
    except re.error as exc:
        fail(f"frame path pattern is invalid: {exc}")

    good = ["frames/0000.webp", "frames/scene-a/0001.png", "frames/part_02/frame-02.jpeg"]
    bad = [
        "../generated/frame.webp", "frames/../secret.webp", "frames/%2e%2e/secret.webp",
        "/etc/passwd", "https://example.com/frame.webp", "data:image/png;base64,AAAA",
        "frames/frame.webp?token=x", "frames\\\\frame.webp", "frames//frame.webp",
    ]
    if not all(pattern.fullmatch(value) for value in good):
        fail("valid player-local frame paths were rejected")
    if any(pattern.fullmatch(value) for value in bad):
        fail("traversal, remote, data, query-bearing or malformed frame paths were accepted")

    for path in (HTML, SCRIPT, CSS, README):
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"player file missing or empty: {path.relative_to(ROOT)}")

    html = HTML.read_text(encoding="utf-8")
    js = SCRIPT.read_text(encoding="utf-8")
    readme = README.read_text(encoding="utf-8")
    if "player.js" not in html or "player.css" not in html:
        fail("player HTML does not reference its script and stylesheet")
    for token in (
        "Play", "Pause", "prefers-reduced-motion", "requestAnimationFrame",
        "MAX_FRAMES = 600", "CACHE_LIMIT = 8", "SCENE_LIMIT = 64 * 1024",
        "Only player-local frame assets are allowed", "new Set(frames)",
    ):
        if token not in js:
            fail(f"player runtime missing expected behavior: {token}")
    if "preloads all frames" in readme or "../generated/" in readme:
        fail("player documentation still describes unsafe/unbounded frame loading")
    if "PLAYER SCENE: NOT INSTALLED" not in (ROOT / ".github/scripts/validate_player_contract.py").read_text(encoding="utf-8"):
        fail("validator must preserve the explicit no-scene status")

    print("PLAYER CONTRACT: PASS — schema bounds, local-path policy, unique frames and bounded runtime cache verified")
    print("PLAYER SCENE: NOT INSTALLED — intentionally waiting for an approved real frame sequence")


if __name__ == "__main__":
    main()
