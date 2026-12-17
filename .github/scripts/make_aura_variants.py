#!/usr/bin/env python3
"""Build eight distinct silhouette-aware DBL-inspired aura plates.

Each aura is generated from that character's own transparent cutout. No shared
Vegito aura bitmap is hue-shifted and stretched across the whole roster.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "characters"
CANVAS = (356, 354)
VIEWPORT = (296, 294)
PAD = 30

# Per-unit visual language: different motion geometry, not just different hue.
PROFILES = {
    508: ("electric", "#48aaff", "#dff8ff", 17),
    495: ("eruption", "#40e58b", "#c28aff", 29),
    586: ("flow", "#d9efff", "#ffffff", 41),
    680: ("flame", "#ffc52e", "#fff2a6", 53),
    730: ("eruption", "#57ec79", "#d3a0ff", 67),
    748: ("electric", "#25a9ff", "#c6f5ff", 79),
    754: ("electric", "#ffc247", "#fff0a1", 97),
    717: ("impact", "#55a5ff", "#ffe1a1", 109),
}


def rgb(value: str) -> tuple[int, int, int]:
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def rgba_layer(color: tuple[int, int, int], mask: Image.Image, opacity: float) -> Image.Image:
    alpha = mask.point(lambda p: max(0, min(255, round(p * opacity))))
    layer = Image.new("RGBA", mask.size, color + (0,))
    layer.putalpha(alpha)
    return layer


def fit_alpha(art_path: Path) -> Image.Image:
    with Image.open(art_path) as source:
        source = source.convert("RGBA")
    scale = min(VIEWPORT[0] / source.width, VIEWPORT[1] / source.height)
    size = (max(1, round(source.width * scale)), max(1, round(source.height * scale)))
    fitted = source.resize(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    x = PAD + (VIEWPORT[0] - size[0]) // 2
    y = PAD + VIEWPORT[1] - size[1]
    canvas.alpha_composite(fitted, (x, y))
    return canvas.getchannel("A")


def draw_energy(profile: str, bounds: tuple[int, int, int, int], seed: int,
                primary: tuple[int, int, int], secondary: tuple[int, int, int]) -> Image.Image:
    rng = random.Random(seed)
    layer = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = bounds
    cy = (y0 + y1) / 2
    height = max(80, y1 - y0)

    if profile in ("electric", "eruption", "flame"):
        count = 11 if profile == "electric" else 9
        for side in (-1, 1):
            for index in range(count):
                start_y = y0 + height * (0.16 + index / (count + 1) * 0.72)
                reach = rng.uniform(17, 48) if profile != "electric" else rng.uniform(22, 58)
                points = []
                steps = 6 if profile == "electric" else 12
                for step in range(steps + 1):
                    t = step / steps
                    y = start_y + (t - 0.5) * rng.uniform(30, 82)
                    base_x = x0 - 8 - reach * t if side < 0 else x1 + 8 + reach * t
                    if profile == "electric":
                        jitter = rng.uniform(-9, 9) if step not in (0, steps) else 0
                    elif profile == "flame":
                        jitter = math.sin(t * math.pi * 2.2 + index) * 10
                    else:
                        jitter = math.sin(t * math.pi * 3.0 + index * 0.7) * 14
                    points.append((base_x + side * jitter, y))
                color = primary if index % 3 else secondary
                width = rng.choice((2, 3, 4, 5)) if profile != "electric" else rng.choice((2, 3, 3))
                draw.line(points, fill=color + (rng.randint(150, 235),), width=width, joint="curve")
                if profile == "electric":
                    draw.line(points, fill=secondary + (230,), width=1, joint="curve")

        if profile in ("eruption", "flame"):
            for side in (-1, 1):
                for index in range(8):
                    y = y0 + height * (0.16 + index / 9 * 0.72)
                    base_x = x0 - 5 if side < 0 else x1 + 5
                    tip_x = base_x + side * rng.uniform(18, 43)
                    tip_y = y - rng.uniform(12, 31)
                    width = rng.uniform(5, 12)
                    points = [(base_x, y + 12), (tip_x, tip_y),
                              (base_x + side * width, y - 8)]
                    draw.polygon(points, fill=primary + (rng.randint(65, 125),))
                    draw.line([(base_x, y + 8), (tip_x, tip_y)],
                              fill=secondary + (rng.randint(150, 225),), width=2)

        # Flame tips rise above the character silhouette; electric profiles use short forks.
        for index in range(13):
            x = x0 + (x1 - x0) * (index + 0.5) / 13
            top = y0 - rng.uniform(9, 34)
            if profile == "electric":
                points = [(x, y0 + 10), (x + rng.uniform(-12, 12), top + 15),
                          (x + rng.uniform(-20, 20), top), (x + rng.uniform(-12, 12), top - 7)]
                draw.line(points, fill=secondary + (rng.randint(150, 230),), width=2)
            else:
                width = rng.uniform(5, 13)
                draw.polygon([(x - width, y0 + 12), (x, top),
                              (x + width * 0.55, y0 + rng.uniform(15, 40))],
                             fill=primary + (rng.randint(85, 155),))

    elif profile == "flow":
        for side in (-1, 1):
            for index in range(7):
                points = []
                phase = rng.uniform(0, math.pi * 2)
                for step in range(25):
                    t = step / 24
                    y = y0 + height * (0.10 + 0.80 * t)
                    x = (x0 - 14 if side < 0 else x1 + 14)
                    x += side * (12 + 23 * t) + math.sin(t * 8 + phase) * 10
                    points.append((x, y))
                draw.line(points, fill=(secondary if index % 3 == 0 else primary) +
                          (rng.randint(110, 190),), width=rng.choice((2, 3, 4)), joint="curve")

    elif profile == "impact":
        for index in range(24):
            angle = (math.pi * 2 * index / 24) + rng.uniform(-0.08, 0.08)
            inner = rng.uniform(0.50, 0.70)
            outer = rng.uniform(0.78, 1.08)
            rx, ry = (x1 - x0) * 0.56, height * 0.58
            p1 = ((x0 + x1) / 2 + math.cos(angle) * rx * inner,
                  cy + math.sin(angle) * ry * inner)
            p2 = ((x0 + x1) / 2 + math.cos(angle) * rx * outer,
                  cy + math.sin(angle) * ry * outer)
            draw.line([p1, p2], fill=primary + (rng.randint(90, 175),),
                      width=rng.choice((1, 2, 3)))

    # Sparse sparks sit outside the body; no decorative oval ring around the card.
    for _ in range(22):
        side = rng.choice((-1, 1))
        px = rng.uniform(x0 - 48, x0 - 8) if side < 0 else rng.uniform(x1 + 8, x1 + 48)
        py = rng.uniform(max(0, y0 - 34), min(CANVAS[1], y1 + 24))
        radius = rng.choice((1, 1.4, 1.8, 2.2))
        draw.ellipse((px - radius, py - radius, px + radius, py + radius),
                     fill=secondary + (rng.randint(90, 205),))
    return layer


def build_aura(character_id: int, art_path: Path, output: Path) -> None:
    profile, primary_hex, secondary_hex, seed = PROFILES[character_id]
    primary, secondary = rgb(primary_hex), rgb(secondary_hex)
    alpha = fit_alpha(art_path)
    if alpha.getbbox() is None:
        raise SystemExit(f"Character {character_id} has an empty alpha mask")

    # The aura is generated from this character's own silhouette, not another unit's aura art.
    near = alpha.filter(ImageFilter.MaxFilter(21))
    far = alpha.filter(ImageFilter.MaxFilter(91))
    near_ring = ImageChops.subtract(near, alpha)
    far_ring = ImageChops.subtract(far, near)
    glow_near = near_ring.filter(ImageFilter.GaussianBlur(4))
    glow_far = far_ring.filter(ImageFilter.GaussianBlur(8))

    aura = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    # A restrained silhouette rim is only the energy core; flame tongues and arcs do the rest.
    aura.alpha_composite(rgba_layer(primary, glow_far, 0.13))
    aura.alpha_composite(rgba_layer(secondary, glow_near, 0.34))

    bounds = alpha.getbbox()
    energy = draw_energy(profile, bounds, seed, primary, secondary)
    # Clip energy to the expanded silhouette envelope so strokes never cross the character.
    envelope = ImageChops.subtract(far, alpha)
    energy_alpha = ImageChops.multiply(energy.getchannel("A"), envelope)
    energy.putalpha(energy_alpha)
    aura.alpha_composite(energy.filter(ImageFilter.GaussianBlur(2.2)))
    aura.alpha_composite(energy)

    # Preserve a crisp empty interior: the character itself is rendered above this plate.
    aura.putalpha(ImageChops.multiply(aura.getchannel("A"), envelope.filter(ImageFilter.GaussianBlur(0.6))))
    output.parent.mkdir(parents=True, exist_ok=True)
    aura.save(output, "WEBP", quality=94, method=6, exact=True)

    check = Image.open(output).convert("RGBA")
    if check.size != CANVAS or check.getchannel("A").getextrema()[0] == 255:
        raise SystemExit(f"Aura alpha validation failed for character {character_id}")
    print(f"aura {character_id}: {profile} / {primary_hex} + {secondary_hex} / {check.size}")


def main() -> None:
    data = __import__("json").loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
    supporters = [c for c in data["characters"] if c["role"] == "support"]
    if len(supporters) != 8:
        raise SystemExit(f"Expected 8 support characters, found {len(supporters)}")
    for character in supporters:
        art = ROOT / character["art"]
        if not art.is_file():
            raise SystemExit(f"Missing character cutout for aura generation: {art}")
        build_aura(character["id"], art, OUT / f"aura_{character['id']}.webp")
    print("AURA QA: PASS — eight silhouette-derived, character-specific aura plates")


if __name__ == "__main__":
    main()
