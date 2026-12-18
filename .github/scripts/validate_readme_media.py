#!/usr/bin/env python3
"""Validate that README embeds the generated profile media, not stale prototypes."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
HERO_SVG = "assets/cover-editorial.svg"
HERO_GIF_FALLBACK = "assets/cover-animated.gif"
REQUIRED_GIFS = {
    "assets/character-showcase-animated.gif": (1000, 700, 8),
    "assets/intel-dashboard-animated.gif": (1000, 500, 8),
}


def fail(message: str) -> None:
    print(f"README MEDIA: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)


def local_paths(markdown: str) -> list[str]:
    values = re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', markdown, re.IGNORECASE)
    values += re.findall(r'!\[[^\]]*\]\(([^)]+)\)', markdown)
    result = []
    for value in values:
        value = value.strip().strip("<>")
        if not value or value.startswith(("http://", "https://", "data:", "mailto:")):
            continue
        parsed = urlsplit(value)
        result.append(parsed.path)
    return result


def main() -> None:
    if not README.is_file():
        fail("README.md is missing")
    markdown = README.read_text(encoding="utf-8")
    paths = local_paths(markdown)

    if "assets/prototypes/roster/preview/roster-showcase.gif" in paths:
        fail("README still embeds the stale prototype roster GIF")
    if HERO_SVG not in paths:
        fail(f"README must embed the layered hero SVG: {HERO_SVG}")
    # The fallback remains available in the repository, but the premium
    # README presentation intentionally uses the layered SVG without a
    # secondary link competing with the hero caption.

    for path in paths:
        target = (ROOT / path).resolve()
        try:
            target.relative_to(ROOT.resolve())
        except ValueError:
            fail(f"README local media path escapes repository: {path}")
        if not target.is_file():
            fail(f"README references a missing local media file: {path}")

    # The hero SVG is the primary layered visual; validate its registered
    # source parts, embedded artwork, native animation and reduced-motion path.
    hero_path = ROOT / HERO_SVG
    try:
        import xml.etree.ElementTree as ET
        svg_root = ET.parse(hero_path).getroot()
    except (OSError, ET.ParseError) as exc:
        fail(f"{HERO_SVG} is not a valid SVG: {exc}")
    parts = {
        node.attrib.get("data-part")
        for node in svg_root.iter()
        if node.tag.endswith("image") and node.attrib.get("data-part")
    }
    expected_parts = {"hair_head", "arm_left", "torso", "arm_hands", "lower_body", "legs"}
    if parts != expected_parts:
        fail(f"{HERO_SVG} registered parts mismatch: {sorted(parts)}")
    animation_nodes = [
        node for node in svg_root.iter()
        if node.tag.endswith("animate") or node.tag.endswith("animateTransform")
    ]
    svg_text = hero_path.read_text(encoding="utf-8")
    if len(animation_nodes) < 6 or "prefers-reduced-motion" not in svg_text:
        fail(f"{HERO_SVG} must retain layer animation and reduced-motion support")
    fallback = ROOT / HERO_GIF_FALLBACK
    if not fallback.is_file():
        fail(f"README hero GIF fallback is missing: {HERO_GIF_FALLBACK}")

    for path, (min_width, min_height, min_frames) in REQUIRED_GIFS.items():
        target = ROOT / path
        if target.stat().st_size > 8 * 1024 * 1024:
            fail(f"{path} exceeds the 8 MiB README media budget")
        try:
            with Image.open(target) as gif:
                if gif.format != "GIF":
                    fail(f"{path} must be a GIF")
                if gif.width < min_width or gif.height < min_height:
                    fail(f"{path} is unexpectedly small: {gif.width}x{gif.height}")
                if getattr(gif, "n_frames", 1) < min_frames:
                    fail(f"{path} has too few frames: {getattr(gif, 'n_frames', 1)}")
        except OSError as exc:
            fail(f"{path} cannot be decoded: {exc}")

    print("README MEDIA: PASS")
    print(f"  local README media references: {len(paths)}")
    print("  layered hero SVG: six registered parts, animation and reduced-motion support")
    print("  aura-only hero GIF fallback: present")
    print("  canonical roster and data GIFs: present, decodable and animated")
    print("  stale prototype roster reference: absent")


if __name__ == "__main__":
    main()
