#!/usr/bin/env python3
"""Validate the local frame-manifest contract without requiring a scene to ship."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAYER = ROOT / "player"
SCHEMA = PLAYER / "scene.schema.json"
HTML = PLAYER / "index.html"
SCRIPT = PLAYER / "player.js"
CSS = PLAYER / "player.css"

def fail(message: str) -> None:
    raise SystemExit(f"PLAYER CONTRACT: FAIL — {message}")

def main() -> None:
    try:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"scene schema missing or invalid: {exc}")
    if schema.get("type") != "object" or set(schema.get("required", [])) != {"title", "fps", "frames"}:
        fail("scene schema must require title, fps and frames")
    props = schema.get("properties", {})
    if props.get("fps", {}).get("minimum") != 1 or props.get("fps", {}).get("maximum") != 60:
        fail("fps bounds must be 1..60")
    frames = props.get("frames", {})
    if frames.get("minItems") != 2 or frames.get("maxItems") != 600:
        fail("frame count bounds must be 2..600")
    pattern = re.compile(frames.get("items", {}).get("pattern", ""))
    good = ["../generated/vegito/frame-0000.webp", "./frames/0001.webp"]
    bad = ["/etc/passwd", "https://example.com/frame.webp", "data:image/png;base64,AAAA", "../frame.webp?token=x"]
    if not all(pattern.fullmatch(value) for value in good):
        fail("valid relative frame paths were rejected")
    if any(pattern.fullmatch(value) for value in bad):
        fail("absolute, remote, data or query-bearing frame paths were accepted")
    for path in (HTML, SCRIPT, CSS):
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"player file missing or empty: {path.relative_to(ROOT)}")
    html = HTML.read_text(encoding="utf-8")
    js = SCRIPT.read_text(encoding="utf-8")
    if "player.js" not in html or "player.css" not in html:
        fail("player HTML does not reference its script and stylesheet")
    for token in ("Play", "Pause", "prefers-reduced-motion", "requestAnimationFrame"):
        if token not in js:
            fail(f"player runtime missing expected behavior: {token}")
    print("PLAYER CONTRACT: PASS — schema bounds, relative-path policy and runtime entry points verified")
    print("PLAYER SCENE: NOT INSTALLED — intentionally waiting for an approved real frame sequence")

if __name__ == "__main__":
    main()
