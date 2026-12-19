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

    # The hero SVG is the primary layered visual; enforce the same motion,
    # geometry and live-strip contract used by the rig validator.
    from validate_hero_rig import hero_contract_errors

    hero_errors = hero_contract_errors(ROOT / HERO_SVG)
    if hero_errors:
        fail(f"{HERO_SVG} violates the hero contract: {hero_errors[0]}")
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
    print("  layered hero SVG: registered visible parts, contained motion and reduced-motion fallback")
    print("  aura-only hero GIF fallback: present")
    print("  canonical roster and data GIFs: present, decodable and animated")
    print("  stale prototype roster reference: absent")


if __name__ == "__main__":
    main()
