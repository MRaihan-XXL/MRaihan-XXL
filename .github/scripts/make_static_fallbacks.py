#!/usr/bin/env python3
"""Generate static fallbacks by removing all SMIL animation from hero/showcase SVGs.

GitHub renders README SVGs inside <img>, where CSS media queries (including
prefers-reduced-motion) do not apply. These fallbacks give readers an explicit
no-motion option. Source SVGs are never modified.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    (ROOT / "assets" / "cover-editorial.svg", ROOT / "assets" / "cover-editorial-static.svg"),
    (ROOT / "generated" / "character-showcase.svg", ROOT / "generated" / "character-showcase-static.svg"),
]
PAT = re.compile(r"<animate(?:Transform)?\b[^>]*(?:/>|>.*?</animate(?:Transform)?>)", re.S)

for src, dest in PAIRS:
    text = src.read_text(encoding="utf-8")
    static, n = PAT.subn("", text)
    dest.write_text(static, encoding="utf-8")
    print(f"static fallback: {dest.name} ({dest.stat().st_size // 1024} KB, removed {n} animations)")
