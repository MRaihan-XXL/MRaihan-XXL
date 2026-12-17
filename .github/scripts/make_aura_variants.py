#!/usr/bin/env python3
"""Create character-specific raster tints of the original DB Legends aura sprite.

Raster color grading is used instead of SVG filters so the aura colors remain
consistent in GitHub's SVG sanitizer, CairoSVG previews, and browser renderers.
"""
from __future__ import annotations

import colorsys
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets" / "characters" / "parts" / "veg_aura.webp"
OUT = ROOT / "assets" / "characters"

def tint_aura(source: Image.Image, color: str) -> Image.Image:
    target_rgb = tuple(int(color[i:i+2], 16) / 255.0 for i in (1, 3, 5))
    target_hue, target_saturation, _ = colorsys.rgb_to_hsv(*target_rgb)
    rgba = source.convert("RGBA")
    pixels = list(rgba.getdata())
    tinted = []
    for red, green, blue, alpha in pixels:
        if alpha == 0:
            tinted.append((0, 0, 0, 0))
            continue
        hue, saturation, value = colorsys.rgb_to_hsv(red / 255.0, green / 255.0, blue / 255.0)
        # Preserve a small amount of source hue variation and all luminance detail.
        source_hue = 0.5488
        hue_delta = ((hue - source_hue + 0.5) % 1.0) - 0.5
        new_hue = (target_hue + hue_delta * 0.12) % 1.0
        new_saturation = target_saturation * (0.78 + 0.22 * saturation)
        nr, ng, nb = colorsys.hsv_to_rgb(new_hue, new_saturation, value)
        tinted.append((round(nr * 255), round(ng * 255), round(nb * 255), alpha))
    result = Image.new("RGBA", rgba.size)
    result.putdata(tinted)
    return result

def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"Original DB Legends aura texture is missing: {SOURCE}")
    data = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
    support = [c for c in data["characters"] if c["role"] == "support"]
    if len(support) != 8:
        raise SystemExit(f"Expected 8 supporting characters, found {len(support)}")
    source = Image.open(SOURCE).convert("RGBA")
    if source.getchannel("A").getextrema()[0] == 255:
        raise SystemExit("Original aura texture must preserve transparent alpha")
    for character in support:
        color = character.get("aura", "#39c5ff")
        output = OUT / f"aura_{character['id']}.webp"
        tint_aura(source, color).save(output, "WEBP", quality=96, method=6)
        check = Image.open(output).convert("RGBA")
        if check.size != source.size or check.getchannel("A").getextrema()[0] == 255:
            raise SystemExit(f"Aura variant failed alpha/size QA: {output}")
        print(f"aura: {character['id']} {color} -> {output.relative_to(ROOT)}")
    print("AURA VARIANTS: PASS (8 original-texture color grades)")

if __name__ == "__main__":
    main()
