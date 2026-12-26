#!/usr/bin/env python3
"""Build the nine Legends visuals from one editorial design system (v5).

Design direction (editorial-v5-2026-12-26):
- Character artwork first. Deep ink backdrops, restrained character-coloured
  light, clean type hierarchy. No neon borders, corner brackets, portal frames,
  rotating rings, scan lines or repeated decorative particles.
- Honest 2.5D. Each unit is a depth stack: aura-behind, dark depth ghost,
  accent rim glow, the character cutout and a foreground haze with a few
  near motes. Layers move on different timing so the figure separates from
  the backdrop. This is a parallax/depth illusion, not a skeletal rig and not
  a true 3D mesh. Unit 735 is the only unit with two separate source layers
  (SSJ3 Goku and SSJ2 Vegeta), so each fighter moves on its own phase.
- Aura is an original art-directed recreation from the unit palette. It is
  not an official game effect layer. Every unit has its own motif, direction
  and timing.
- All motion is CSS; ``prefers-reduced-motion`` stops it and the static art
  stays complete.

Outputs:
  assets/legends/554-ssgss-vegito.svg   (1600x900 hero banner)
  assets/legends/<slug>.svg             (eight 760x900 support cards)
  generated/legends-cards.json          (manifest + design tokens)

Run: python tools/build_legends_cards.py
"""
from __future__ import annotations

import base64
import html
import io
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/legends"
CHAR_DIR = ASSETS / "characters"
PARTS_DIR = CHAR_DIR / "parts"
OUT_JSON = ROOT / "generated/legends-cards.json"

DISPLAY = "'Arial Narrow','Roboto Condensed','Helvetica Neue',Impact,sans-serif"
BODY = "'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
META = "ui-monospace,'Cascadia Mono','Segoe UI Mono',Consolas,monospace"

MOTION_TIER = "2.5D layered depth stack (parallax layers over one cutout; no skeletal rig)"
DEPTH_LAYERS = [
    "aura-back",
    "depth-ghost",
    "accent-rim",
    "character",
    "foreground-haze",
]

DESIGN_TOKENS = {
    "version": "editorial-v6-silhouette-aura-2026-12-26",
    "font_display": DISPLAY,
    "font_body": BODY,
    "font_meta": META,
    "color_ink": "#0a0c11",
    "color_ink_raised": "#11151d",
    "color_text": "#f2f4f8",
    "color_text_secondary": "#9aa3b2",
    "color_text_muted": "#6f7889",
    "color_hairline": "rgba(255,255,255,0.08)",
    "radius_card": 20,
    "radius_hero": 24,
    "card_viewbox": "760x900",
    "hero_viewbox": "1600x900",
    "spacing_scale": [4, 8, 12, 16, 24, 32, 48, 56],
    "motion_easing": "cubic-bezier(.45,0,.55,1)",
    "motion_reduce": "prefers-reduced-motion stops every animation; static art stays complete",
    "depth_stack": DEPTH_LAYERS,
    "motion_tier": MOTION_TIER,
}

HERO = dict(
    id=554, slug="554-ssgss-vegito", display="SSGSS VEGITO",
    name="Super Saiyan God SS Vegito", code="DBL61-01U", rarity="ULTRA",
    role="MAIN HERO", aura="electric", accent="#84c8ff", accent2="#e4f2ff",
    edge="#ffd166", profile="electric-arc-rise",
    float_dur=6.8, amp=7, rot=0.24, rim_dur=5.8, glow_dur=7.2, glow_delay=0.7,
    plume_dur=5.4, plume_n=5, arc_n=3, mote_n=8, wisp_n=0, streak_n=0,
    mote_mode="rise", art_h=850, art_max_w=430, art_bottom=886, cx=1210,
    span=268, seed=554,
)

UNITS = [
    dict(id=508, slug="508-gogeta", display="SSGSS GOGETA", name="Super Saiyan God SS Gogeta",
         code="DBL54-05U", rarity="ULTRA", role="SUPPORT", aura="ribbon",
         accent="#6fb6ff", accent2="#d6ecff", edge="#9aa3b2", profile="ribbon-glide",
         float_dur=7.6, amp=7, rot=0.26, rim_dur=7.0, glow_dur=8.2, glow_delay=1.1,
         plume_dur=6.6, plume_n=3, arc_n=1, mote_n=5, wisp_n=3, streak_n=0,
         mote_mode="drift", art_h=664, art_max_w=360, art_bottom=702, cx=380, span=205, seed=508),
    dict(id=495, slug="495-lss-broly", display="LSS BROLY", name="Legendary Super Saiyan Broly",
         code="DBL51-03U", rarity="ULTRA", role="SUPPORT", aura="eruption",
         accent="#9fe24f", accent2="#a98cff", edge="#9aa3b2", profile="eruption-heavy",
         float_dur=8.4, amp=5, rot=0.2, rim_dur=6.8, glow_dur=6.4, glow_delay=0.4,
         plume_dur=5.8, plume_n=6, arc_n=0, mote_n=6, wisp_n=0, streak_n=0,
         mote_mode="rise", art_h=660, art_max_w=520, art_bottom=702, cx=380, span=252, seed=495),
    dict(id=735, slug="735-ssj3-goku-ssj2-vegeta", display="SSJ3 GOKU & SSJ2 VEGETA",
         name="Super Saiyan 3 Goku & Super Saiyan 2 Vegeta",
         code="DBL97-01U", rarity="ULTRA", role="DUO", aura="dual",
         accent="#ffd166", accent2="#6fc7ff", edge="#9aa3b2", profile="dual-counter-float",
         float_dur=6.4, amp=7, rot=0.22, rim_dur=6.0, glow_dur=7.4, glow_delay=0.9,
         plume_dur=6.0, plume_n=6, arc_n=2, mote_n=6, wisp_n=0, streak_n=0,
         mote_mode="rise", art_h=640, art_max_w=690, art_bottom=702, cx=380, span=290,
         seed=735, parts=["735a-goku", "735b-vegeta"]),
    dict(id=680, slug="680-ssj-goku", display="SSJ GOKU", name="Super Saiyan Goku",
         code="DBL85-01U", rarity="ULTRA", role="SUPPORT", aura="flame",
         accent="#ffc857", accent2="#ff9152", edge="#9aa3b2", profile="flame-lift",
         float_dur=6.1, amp=7, rot=0.28, rim_dur=5.6, glow_dur=6.8, glow_delay=0.3,
         plume_dur=5.0, plume_n=6, arc_n=0, mote_n=9, wisp_n=0, streak_n=0,
         mote_mode="rise", art_h=666, art_max_w=360, art_bottom=702, cx=380, span=200, seed=680),
    dict(id=730, slug="730-broly-fury", display="BROLY: FURY", name="Broly: Fury",
         code="DBL95-02L", rarity="LEGEND", role="SUPPORT", aura="impact",
         accent="#8fe36b", accent2="#d9b7ff", edge="#9aa3b2", profile="impact-burst-heavy",
         float_dur=8.8, amp=5, rot=0.18, rim_dur=6.2, glow_dur=6.0, glow_delay=0.6,
         plume_dur=5.6, plume_n=5, arc_n=0, mote_n=5, wisp_n=0, streak_n=7,
         mote_mode="rise", art_h=650, art_max_w=580, art_bottom=702, cx=380, span=270, seed=730),
    dict(id=751, slug="751-ssj4-goku-vegeta", display="SSJ4 GOKU & VEGETA",
         name="Super Saiyan 4 Goku & Vegeta",
         code="DBL101-01L", rarity="LEGEND", role="DUO", aura="primal",
         accent="#ff7466", accent2="#ffd166", edge="#9aa3b2", profile="primal-surge-swirl",
         float_dur=7.8, amp=6, rot=0.22, rim_dur=6.4, glow_dur=6.6, glow_delay=1.4,
         plume_dur=5.2, plume_n=5, arc_n=1, mote_n=7, wisp_n=0, streak_n=0,
         mote_mode="swirl", art_h=660, art_max_w=330, art_bottom=702, cx=380, span=215, seed=751),
    dict(id=726, slug="726-goku-black-rose", display="SSJ ROSÉ GOKU BLACK",
         name="Super Saiyan Rosé Ultra Supervillain Goku Black",
         code="DBL94-04L", rarity="LEGEND", role="SUPPORT", aura="dark",
         accent="#ff6ed2", accent2="#a879ff", edge="#9aa3b2", profile="dark-drift-smoke",
         float_dur=8.0, amp=6, rot=0.26, rim_dur=7.6, glow_dur=9.0, glow_delay=1.9,
         plume_dur=7.2, plume_n=3, arc_n=1, mote_n=5, wisp_n=3, streak_n=0,
         mote_mode="swirl", art_h=640, art_max_w=580, art_bottom=702, cx=380, span=265, seed=726),
    dict(id=717, slug="717-super-vegito", display="SUPER VEGITO", name="Super Vegito",
         code="DBL92-01L", rarity="LEGEND", role="SUPPORT", aura="shockwave",
         accent="#ffd166", accent2="#7fd0ff", edge="#9aa3b2", profile="shockwave-rise",
         float_dur=6.6, amp=6, rot=0.22, rim_dur=5.8, glow_dur=7.0, glow_delay=0.9,
         plume_dur=5.6, plume_n=4, arc_n=2, mote_n=5, wisp_n=0, streak_n=5,
         mote_mode="rise", art_h=666, art_max_w=330, art_bottom=702, cx=380, span=210, seed=717),
]


def fid(value: float) -> str:
    return ("%.1f" % value).rstrip("0").rstrip(".")


def embed(path: Path) -> tuple[str, int, int]:
    raw = path.read_bytes()
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    return base64.b64encode(raw).decode("ascii"), im.width, im.height


def place(u: dict, iw: int, ih: int) -> tuple[float, float, float, float]:
    """Fit the artwork to one optical baseline: tall art fills the art zone."""
    scale = min(u["art_h"] / ih, u["art_max_w"] / iw)
    w, h = iw * scale, ih * scale
    return u["cx"] - w / 2, u["art_bottom"] - h, w, h


def flame_path(cx: float, base: float, top: float, w: float, lean: float) -> str:
    """One organic aura tongue, tapered at the tip, anchored at the base."""
    hgt = base - top
    tipx = cx + lean
    midy = top + hgt * 0.44
    return (
        f"M{fid(cx - w * 0.5)} {fid(base)} "
        f"C{fid(cx - w * 0.66)} {fid(base - hgt * 0.34)}, {fid(cx - w * 0.44)} {fid(midy + hgt * 0.22)}, {fid(cx - w * 0.12 + lean * 0.35)} {fid(midy)} "
        f"C{fid(cx + w * 0.02 + lean * 0.7)} {fid(top + hgt * 0.2)}, {fid(tipx - w * 0.06)} {fid(top + hgt * 0.07)}, {fid(tipx)} {fid(top)} "
        f"C{fid(tipx + w * 0.14)} {fid(top + hgt * 0.2)}, {fid(cx + w * 0.34)} {fid(midy - hgt * 0.06)}, {fid(cx + w * 0.31)} {fid(base - hgt * 0.32)} "
        f"C{fid(cx + w * 0.44)} {fid(base - hgt * 0.14)}, {fid(cx + w * 0.5)} {fid(base - hgt * 0.04)}, {fid(cx + w * 0.5)} {fid(base)} Z"
    )


def jagged(rng: random.Random, x0: float, y0: float, x1: float, y1: float, seg: int, spread: float) -> str:
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    pts = [(x0, y0)]
    for k in range(1, seg):
        t = k / seg
        off = (rng.random() * 2 - 1) * spread * (0.35 + 0.65 * math.sin(math.pi * t))
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts.append((x1, y1))
    return "M" + " L".join(f"{fid(x)} {fid(y)}" for x, y in pts)


def curve_path(x0: float, y0: float, x1: float, y1: float, bend: float, vertical: bool = False) -> str:
    """Smooth single ribbon curve used by the ribbon and dark motifs."""
    if vertical:
        mx = (x0 + x1) / 2 + bend
        return (f"M{fid(x0)} {fid(y0)} C{fid(mx)} {fid(y0 - (y0 - y1) * 0.35)}, "
                f"{fid(mx + bend * 0.5)} {fid(y1 + (y0 - y1) * 0.3)}, {fid(x1)} {fid(y1)}")
    my = (y0 + y1) / 2 + bend
    return (f"M{fid(x0)} {fid(y0)} C{fid(x0 + (x1 - x0) * 0.34)} {fid(my)}, "
            f"{fid(x0 + (x1 - x0) * 0.68)} {fid(y0 - bend * 0.4)}, {fid(x1)} {fid(y1)}")


def aura_back(u: dict, rng: random.Random, base_y: float, span: float, hero: bool = False) -> str:
    """Character-specific aura behind the figure: body, plumes, wisps, arcs, streaks, motes."""
    a, a2 = u["accent"], u["accent2"]
    mode = u["aura"]
    cx = u["cx"]
    out: list[str] = []

    # Aura body: an organic silhouette shape, never a hard ring or outline.
    if mode == "dual":
        left = flame_path(cx - span * 0.46, base_y + 8, base_y * 0.14, span * 1.20, -span * 0.05)
        right = flame_path(cx + span * 0.46, base_y + 8, base_y * 0.18, span * 1.16, span * 0.05)
        out.append(
            f'<g class="lgs-pulse" style="--d:{fid(u["glow_dur"])}s;animation-delay:-{fid(u["glow_delay"])}s">'
            f'<path d="{left}" fill="url(#bodyA)" filter="url(#blurL)"/>'
            f'<path d="{right}" fill="url(#bodyB)" filter="url(#blurL)"/></g>'
        )
    else:
        body = flame_path(cx, base_y + 10, base_y * 0.12, span * 1.85, span * 0.06)
        out.append(
            f'<g class="lgs-pulse" style="--d:{fid(u["glow_dur"])}s;animation-delay:-{fid(u["glow_delay"])}s">'
            f'<path d="{body}" fill="url(#bodyA)" filter="url(#blurL)"/></g>'
        )
        body2 = flame_path(cx + span * 0.16, base_y + 14, base_y * 0.3, span * 1.35, -span * 0.05)
        out.append(
            f'<g class="lgs-pulse" style="--d:{fid(u["glow_dur"] * 1.22)}s;animation-delay:-{fid(u["glow_delay"] + 1.3)}s">'
            f'<path d="{body2}" fill="url(#bodyB)" filter="url(#blurL)" opacity=".8"/></g>'
        )

    # Soft floor light grounds the figure in the scene.
    out.append(
        f'<ellipse cx="{fid(cx)}" cy="{fid(base_y - 4)}" rx="{fid(span * 1.05)}" ry="{fid(18 if not hero else 24)}" '
        f'fill="url(#floorLight)" opacity=".7"/>'
    )

    # Ribbon / dark smoke wisps behind the fighter.
    for i in range(u["wisp_n"]):
        if mode == "ribbon":
            y0 = base_y * (0.3 + i * 0.15)
            d = curve_path(cx - span * 1.38, y0 + rng.uniform(-10, 10), cx + span * 1.38,
                           y0 + rng.uniform(-30, 12), rng.uniform(44, 76) * (1 if i % 2 else -1))
            col = a if i % 2 == 0 else a2
            out.append(
                f'<path class="lgs-wisp" d="{d}" fill="none" stroke="{col}" stroke-width="{fid(13 + i * 3)}" '
                f'stroke-linecap="round" filter="url(#blurM)" opacity="{fid(0.34 - i * 0.06)}" '
                f'style="--wd:{fid(8.2 + i * 1.4)}s;animation-delay:-{fid(i * 1.8)}s"/>'
            )
        else:  # dark smoke, rising and curling
            x0 = cx + (i - 1) * span * 0.52 + rng.uniform(-14, 14)
            top = base_y * (0.14 + i * 0.05)
            d = curve_path(x0, base_y * 0.94, x0 + rng.uniform(-56, 56), top,
                           rng.uniform(42, 92) * (1 if i % 2 else -1), vertical=True)
            col = a if i % 2 == 0 else a2
            out.append(
                f'<path class="lgs-wisp" d="{d}" fill="none" stroke="{col}" stroke-width="{fid(18 - i * 3)}" '
                f'stroke-linecap="round" filter="url(#blurM)" opacity="{fid(0.32 - i * 0.05)}" '
                f'style="--wd:{fid(9.0 + i * 1.6)}s;animation-delay:-{fid(i * 2.2)}s"/>'
            )

    # Organic aura plumes behind the figure.
    plumes: list[str] = []
    for i in range(u["plume_n"]):
        t = (i + 0.5) / u["plume_n"]
        if mode == "dual":
            side = -1 if i < u["plume_n"] // 2 else 1
            k = i % max(1, u["plume_n"] // 2)
            denom = max(1, u["plume_n"] // 2 - 1)
            px = cx + side * span * (0.26 + 0.52 * (k / denom))
            col = "plumeA" if side < 0 else "plumeB"
        else:
            px = cx + (t - 0.5) * span * 1.62 + rng.uniform(-9, 9)
            col = "plumeB" if i % 3 == 2 else "plumeA"
        top = base_y * (0.16 + rng.uniform(0.0, 0.2))
        w = span * rng.uniform(0.3, 0.5)
        lean = rng.uniform(-0.2, 0.2) * w
        d = flame_path(px, base_y + 8, top, w, lean)
        dur = u["plume_dur"] * rng.uniform(0.86, 1.16)
        delay = i * 0.83 + rng.uniform(0, 0.8)
        plumes.append(
            f'<path class="lgs-plume" d="{d}" fill="url(#{col})" '
            f'style="--pd:{fid(dur)}s;animation-delay:-{fid(delay)}s"/>'
        )
    out.append('<g filter="url(#blurL)">' + "".join(plumes) + "</g>")

    # Two slender hot cores add texture without hard neon edges.
    cores: list[str] = []
    for i in range(2):
        px = cx + (rng.random() * 2 - 1) * span * 0.5
        top = base_y * (0.26 + rng.uniform(0.0, 0.14))
        w = span * rng.uniform(0.1, 0.16)
        d = flame_path(px, base_y, top, w, rng.uniform(-0.2, 0.2) * w)
        col = "coreB" if i == 1 else "coreA"
        cores.append(
            f'<path class="lgs-plume" d="{d}" fill="url(#{col})" '
            f'style="--pd:{fid(u["plume_dur"] * rng.uniform(0.78, 1.0))}s;animation-delay:-{fid(0.5 + i * 1.4)}s"/>'
        )
    out.append('<g filter="url(#blurM)">' + "".join(cores) + "</g>")

    # Energy arcs: thin, flickering, only where the identity calls for them.
    for i in range(u["arc_n"]):
        if mode == "dual":
            side = -1 if i % 2 == 0 else 1
            col = a if side < 0 else a2
            x0, x1 = cx + side * span * 1.08, cx + side * span * 0.44
        elif mode == "ribbon":
            col = a2
            x0, x1 = cx + span * 0.86, cx + span * 0.2
        else:
            side = -1 if i % 2 == 0 else 1
            col = a2 if i % 3 else a
            x0, x1 = cx + side * span * 1.06, cx + side * span * 0.42
        y0 = base_y * (0.18 + 0.11 * (i % 3))
        y1 = base_y * (0.4 + 0.1 * (i % 2))
        d = jagged(rng, x0, y0, x1, y1, 6, span * 0.15)
        out.append(
            f'<g class="lgs-arc" style="animation-duration:{fid(4.2 + i * 0.7)}s;animation-delay:-{fid(0.6 + i * 1.1)}s">'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" opacity=".5"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" opacity=".8"/></g>'
        )

    # Impact streaks radiate from the base instead of drawing circular rings.
    for i in range(u["streak_n"]):
        t = (i + 0.5) / u["streak_n"]
        ang = math.radians(200 + t * 140)  # sweep left -> up -> right
        r0 = span * 0.58
        r1 = span * (0.98 + rng.uniform(0.0, 0.22))
        bx, by = cx, base_y * 0.88
        ox, oy = cx + math.cos(ang) * r0, by + math.sin(ang) * r0 * 1.15
        ex, ey = cx + math.cos(ang) * r1, by + math.sin(ang) * r1 * 1.15
        nx, ny = -math.sin(ang), math.cos(ang) * 1.15
        hw = rng.uniform(3.0, 5.5)
        d = (f"M{fid(ox + nx * hw)} {fid(oy + ny * hw)} L{fid(ex)} {fid(ey)} "
             f"L{fid(ox - nx * hw)} {fid(oy - ny * hw)} Z")
        col = "url(#streakA)" if i % 2 == 0 else "url(#streakB)"
        out.append(
            f'<path class="lgs-streak" d="{d}" fill="{col}" '
            f'style="--sd:{fid(4.6 + (i % 3) * 0.7)}s;--d:{fid(4.6 + (i % 3) * 0.7)}s;'
            f'animation-delay:-{fid(i * 0.62 + rng.uniform(0, 0.5))}s"/>'
        )

    # Motes: few, purposeful, character-specific direction.
    for i in range(u["mote_n"]):
        x = cx + (rng.random() * 2 - 1) * span * 0.98
        y = base_y * rng.uniform(0.38, 0.92)
        r = rng.choice([1.3, 1.7, 2.1, 2.6])
        col = a if i % 3 else a2
        if u["mote_mode"] == "swirl":
            dx, dy = rng.uniform(-70, 70), -rng.uniform(10, 46)
        elif u["mote_mode"] == "drift":
            dx, dy = rng.uniform(24, 78), -rng.uniform(8, 30)
        else:
            dx, dy = rng.uniform(-18, 18), -rng.uniform(52, 108)
        out.append(
            f'<circle class="lgs-mote" cx="{fid(x)}" cy="{fid(y)}" r="{fid(r)}" fill="{col}" '
            f'style="--dx:{fid(dx)}px;--dy:{fid(dy)}px;--o:{fid(rng.uniform(0.5, 0.85))};'
            f'animation-duration:{fid(rng.uniform(5.4, 8.8))}s;animation-delay:-{fid(rng.uniform(0, 7))}s"/>'
        )
    return "\n".join(out)


def aura_front(u: dict, rng: random.Random, base_y: float, span: float, hero: bool = False) -> str:
    """Foreground layer: one soft current and close motes for a depth cue."""
    a, a2 = u["accent"], u["accent2"]
    cx = u["cx"]
    out: list[str] = []
    if u["aura"] in ("electric", "ribbon", "flame", "shockwave", "primal"):
        d = curve_path(cx - span * 1.0, base_y * 0.84, cx + span * 1.0, base_y * 0.72,
                       rng.uniform(30, 58), vertical=False)
        out.append(
            f'<path class="lgs-wisp" d="{d}" fill="none" stroke="{a2}" stroke-width="{fid(14 if not hero else 18)}" '
            f'stroke-linecap="round" filter="url(#blurM)" opacity=".18" '
            f'style="--wd:{fid(7.4 + rng.uniform(0, 1.6))}s;animation-delay:-{fid(rng.uniform(0.4, 2.2))}s"/>'
        )
    for i in range(3):
        x = cx + (rng.random() * 2 - 1) * span * 0.9
        y = base_y * rng.uniform(0.64, 0.94)
        out.append(
            f'<circle class="lgs-mote" cx="{fid(x)}" cy="{fid(y)}" r="{fid(rng.uniform(1.5, 2.4))}" fill="{a if i % 2 else a2}" '
            f'style="--dx:{fid(rng.uniform(-14, 14))}px;--dy:-{fid(rng.uniform(40, 76))}px;--o:.75;'
            f'animation-duration:{fid(rng.uniform(5.8, 8.2))}s;animation-delay:-{fid(rng.uniform(0, 6))}s"/>'
        )
    return "\n".join(out)


def energy_spike(cx: float, base: float, top: float, w: float, lean: float) -> str:
    """A sharp, tapered energy spike: broad base, narrow pointed tip with a whip."""
    hgt = max(1.0, base - top)
    tipx = cx + lean
    return (
        f"M{fid(cx - w * 0.5)} {fid(base)} "
        f"C{fid(cx - w * 0.56)} {fid(base - hgt * 0.34)}, {fid(cx - w * 0.26 + lean * 0.22)} {fid(base - hgt * 0.68)}, {fid(tipx)} {fid(top)} "
        f"C{fid(cx + w * 0.18 + lean * 0.62)} {fid(base - hgt * 0.6)}, {fid(cx + w * 0.56)} {fid(base - hgt * 0.30)}, {fid(cx + w * 0.5)} {fid(base)} Z"
    )


def aura_back_v6(u: dict, rng: random.Random, base_y: float, span: float, hero: bool = False) -> str:
    """Authentic-feeling anime energy aura: sharp layered spikes, white-hot cores,
    jagged lightning and rising embers. No soft wave blobs, no horizontal ribbons.
    Recreated from the unit palette; not an official game effect layer."""
    a, a2 = u["accent"], u["accent2"]
    mode = u["aura"]
    cx = u["cx"]
    out: list[str] = []

    # Soft back glow: a few tall energy silhouettes, blurred, behind the sharp tips.
    glow: list[str] = []
    for i in range(4):
        t = (i + 0.5) / 4
        px = cx + (t - 0.5) * span * 1.52
        top = base_y * (0.10 + rng.uniform(0.0, 0.12))
        w = span * rng.uniform(0.36, 0.54)
        d = energy_spike(px, base_y + 12, top, w, rng.uniform(-0.1, 0.1) * w)
        col = "glowA" if i % 2 == 0 else "glowB"
        glow.append(
            f'<path class="lgs-pulse" d="{d}" fill="url(#{col})" '
            f'style="--d:{fid(u["glow_dur"] * rng.uniform(0.9, 1.15))}s;animation-delay:-{fid(rng.uniform(0, 3))}s"/>'
        )
    out.append('<g filter="url(#blurL)" opacity=".2">' + "".join(glow) + "</g>")

    # Sharp energy spikes: the core of the aura. Crisp edges, hot base, pointed tips.
    spikes: list[str] = []
    n = u["plume_n"] + 3
    for i in range(n):
        t = (i + 0.5) / n
        if mode == "dual":
            side = -1 if i < n // 2 else 1
            k = i % max(1, n // 2)
            denom = max(1, (n // 2) - 1)
            px = cx + side * span * (0.18 + 0.64 * (k / denom))
            col = "plumeA" if side < 0 else "plumeB"
        elif mode == "impact":
            ang = math.radians(200 + t * 140)
            px = cx + math.cos(ang) * span * 0.58
            col = "plumeA" if i % 2 == 0 else "plumeB"
        else:
            px = cx + (t - 0.5) * span * 1.56 + rng.uniform(-8, 8)
            col = "plumeB" if i % 3 == 2 else "plumeA"
        if mode == "impact":
            top = base_y * rng.uniform(0.10, 0.26)
            w = span * rng.uniform(0.16, 0.30)
            lean = (px - cx) * rng.uniform(0.3, 0.7)
        else:
            top = base_y * rng.uniform(0.09, 0.26)
            w = span * rng.uniform(0.15, 0.29)
            lean = rng.uniform(-0.3, 0.3) * w
        d = energy_spike(px, base_y + 8, top, w, lean)
        dur = u["plume_dur"] * rng.uniform(0.84, 1.18)
        delay = i * 0.61 + rng.uniform(0, 0.7)
        spikes.append(
            f'<path class="lgs-plume" d="{d}" fill="url(#{col})" '
            f'style="--pd:{fid(dur)}s;animation-delay:-{fid(delay)}s"/>'
        )
    out.append('<g class="lgs-spikes">' + "".join(spikes) + "</g>")

    # White-hot inner cores: thin spikes near the silhouette.
    cores: list[str] = []
    for i in range(3):
        px = cx + (rng.random() * 2 - 1) * span * 0.5
        top = base_y * rng.uniform(0.2, 0.36)
        w = span * rng.uniform(0.055, 0.09)
        d = energy_spike(px, base_y, top, w, rng.uniform(-0.25, 0.25) * w)
        cores.append(
            f'<path class="lgs-plume" d="{d}" fill="url(#{"coreB" if i == 1 else "coreA"})" '
            f'style="--pd:{fid(u["plume_dur"] * rng.uniform(0.72, 0.98))}s;animation-delay:-{fid(0.4 + i * 1.1)}s"/>'
        )
    out.append('<g class="lgs-cores">' + "".join(cores) + "</g>")

    # Lightning: jagged bolts with a colored glow and a white-hot core, plus a branch.
    bolt_specs = {"electric": 4, "ribbon": 2, "eruption": 2, "dual": 3, "flame": 2,
                  "impact": 2, "primal": 2, "dark": 3, "shockwave": 3}
    nb = bolt_specs.get(mode, 2)
    for i in range(nb):
        if mode == "dual":
            side = -1 if i % 2 == 0 else 1
            col = a if side < 0 else a2
            x0 = cx + side * span * rng.uniform(1.05, 1.26)
            y0 = base_y * rng.uniform(0.16, 0.42)
            x1 = cx + side * span * rng.uniform(0.46, 0.78)
            y1 = base_y * rng.uniform(0.34, 0.6)
        else:
            side = -1 if i % 2 == 0 else 1
            col = a2 if i % 3 else a
            x0 = cx + side * span * rng.uniform(0.92, 1.3)
            y0 = base_y * rng.uniform(0.12, 0.38)
            x1 = cx + side * span * rng.uniform(0.4, 0.82)
            y1 = base_y * rng.uniform(0.34, 0.66)
        d = jagged(rng, x0, y0, x1, y1, 6, span * 0.10)
        bx, by = x0 + (x1 - x0) * rng.uniform(0.35, 0.65), y0 + (y1 - y0) * rng.uniform(0.35, 0.65)
        d2 = jagged(rng, bx, by, bx + side * span * rng.uniform(0.12, 0.3), by - rng.uniform(18, 54), 3, span * 0.07)
        out.append(
            f'<g class="lgs-arc" style="animation-duration:{fid(3.6 + i * 0.6)}s;animation-delay:-{fid(0.4 + i * 0.85)}s">'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity=".38" filter="url(#blurS)"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d2}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/>'
            f'<path d="{d2}" fill="none" stroke="#ffffff" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/></g>'
        )

    # Impact streaks: sharp shards radiating up from the base.
    for i in range(u["streak_n"]):
        t = (i + 0.5) / u["streak_n"]
        ang = math.radians(196 + t * 148)
        r0 = span * 0.5
        r1 = span * (1.0 + rng.uniform(0.0, 0.24))
        bx, by = cx, base_y * 0.9
        ox, oy = cx + math.cos(ang) * r0, by + math.sin(ang) * r0 * 1.15
        ex, ey = cx + math.cos(ang) * r1, by + math.sin(ang) * r1 * 1.15
        nx, ny = -math.sin(ang), math.cos(ang) * 1.15
        hw = rng.uniform(2.6, 4.8)
        d = (f"M{fid(ox + nx * hw)} {fid(oy + ny * hw)} L{fid(ex)} {fid(ey)} "
             f"L{fid(ox - nx * hw)} {fid(oy - ny * hw)} Z")
        col = "url(#streakA)" if i % 2 == 0 else "url(#streakB)"
        out.append(
            f'<path class="lgs-streak" d="{d}" fill="{col}" '
            f'style="--sd:{fid(4.6 + (i % 3) * 0.7)}s;--d:{fid(4.6 + (i % 3) * 0.7)}s;'
            f'animation-delay:-{fid(i * 0.62 + rng.uniform(0, 0.5))}s"/>'
        )

    # Rising embers / energy motes.
    for i in range(u["mote_n"]):
        x = cx + (rng.random() * 2 - 1) * span * 0.92
        y = base_y * rng.uniform(0.42, 0.94)
        r = rng.choice([1.3, 1.7, 2.2])
        col = a if i % 3 else a2
        if u["mote_mode"] == "swirl":
            dx, dy = rng.uniform(-56, 56), -rng.uniform(24, 64)
        elif u["mote_mode"] == "drift":
            dx, dy = rng.uniform(18, 56), -rng.uniform(26, 54)
        else:
            dx, dy = rng.uniform(-16, 16), -rng.uniform(60, 118)
        out.append(
            f'<circle class="lgs-mote" cx="{fid(x)}" cy="{fid(y)}" r="{fid(r)}" fill="{col}" '
            f'style="--dx:{fid(dx)}px;--dy:{fid(dy)}px;--o:{fid(rng.uniform(0.55, 0.9))};'
            f'animation-duration:{fid(rng.uniform(4.8, 8.2))}s;animation-delay:-{fid(rng.uniform(0, 7))}s"/>'
        )
    return "\n".join(out)


def aura_front_v6(u: dict, rng: random.Random, base_y: float, span: float, hero: bool = False) -> str:
    """Foreground layer: close embers and two low sharp tongues at the frame edges."""
    a, a2 = u["accent"], u["accent2"]
    cx = u["cx"]
    out: list[str] = []
    for side in (-1, 1):
        px = cx + side * span * rng.uniform(0.82, 1.02)
        top = base_y * rng.uniform(0.66, 0.78)
        d = energy_spike(px, base_y + 6, top, span * rng.uniform(0.14, 0.2),
                         side * span * rng.uniform(0.02, 0.07))
        out.append(
            f'<path class="lgs-plume" d="{d}" fill="url(#{"plumeB" if side > 0 else "plumeA"})" opacity=".55" '
            f'style="--pd:{fid(u["plume_dur"] * rng.uniform(0.8, 1.0))}s;animation-delay:-{fid(rng.uniform(0.4, 2.4))}s"/>'
        )
    for i in range(5):
        x = cx + (rng.random() * 2 - 1) * span * 0.88
        y = base_y * rng.uniform(0.66, 0.95)
        out.append(
            f'<circle class="lgs-mote" cx="{fid(x)}" cy="{fid(y)}" r="{fid(rng.uniform(1.4, 2.2))}" fill="{a if i % 2 else a2}" '
            f'style="--dx:{fid(rng.uniform(-12, 12))}px;--dy:-{fid(rng.uniform(48, 86))}px;--o:.8;'
            f'animation-duration:{fid(rng.uniform(5.2, 8.0))}s;animation-delay:-{fid(rng.uniform(0, 6))}s"/>'
        )
    return "\n".join(out)


# ---------------------------------------------------------------------------
# v6 aura: silhouette-shaped ki aura (original recreation, not game art)
#
# Every frame starts from the character's own alpha matte: it is dilated and
# smeared upward through evolving noise so the energy field hugs the fighter
# and rises in flame-like licks. Four frames per unit are cross-faded by CSS
# so the aura changes shape over time. No background spike template, no
# white-hot core, no invented anatomy. Unit 735 gets one aura per source part.
# ---------------------------------------------------------------------------

AURA_PROFILES = {
    554: dict(c1="#4fb6ff", c2="#eaf7ff", spread=9, rise=80, gain=.96, sharp=.86,
              morph=2.8, pad_top=.24, pad_side=.17, pad_bottom=.02, op=.96,
              arcs=2, ribbons=0, streaks=0, motes=7, mode="rise"),
    508: dict(c1="#5aa9ff", c2="#d6ecff", spread=8, rise=58, gain=.9, sharp=.95,
              morph=5.6, pad_top=.21, pad_side=.15, pad_bottom=.02, op=.9,
              arcs=0, ribbons=3, streaks=0, motes=6, mode="drift"),
    495: dict(c1="#7fe24a", c2="#c9a6ff", spread=14, rise=100, gain=.94, sharp=.95,
              morph=6.0, pad_top=.28, pad_side=.19, pad_bottom=.02, op=.94,
              arcs=0, ribbons=0, streaks=0, motes=8, mode="rise"),
    735: dict(c1="#ffd166", c2="#fff3cc", c1b="#6fc7ff", c2b="#e3f2ff",
              spread=9, rise=78, gain=.93, sharp=.92,
              morph=5.4, pad_top=.22, pad_side=.16, pad_bottom=.02, op=.94,
              arcs=2, ribbons=0, streaks=0, motes=6, mode="rise", dual=True),
    680: dict(c1="#ffc24d", c2="#fff1c2", spread=10, rise=96, gain=.95, sharp=.9,
              morph=4.6, pad_top=.27, pad_side=.17, pad_bottom=.02, op=.95,
              arcs=0, ribbons=0, streaks=0, motes=9, mode="rise"),
    730: dict(c1="#8fe36b", c2="#d9b7ff", spread=15, rise=92, gain=.93, sharp=.93,
              morph=6.4, pad_top=.27, pad_side=.19, pad_bottom=.02, op=.93,
              arcs=0, ribbons=0, streaks=6, motes=7, mode="rise"),
    751: dict(c1="#ff7466", c2="#ffd166", spread=11, rise=84, gain=.94, sharp=.92,
              morph=5.0, pad_top=.25, pad_side=.17, pad_bottom=.02, op=.94,
              arcs=1, ribbons=2, streaks=0, motes=8, mode="swirl"),
    726: dict(c1="#ff5fc8", c2="#b48cff", spread=13, rise=92, gain=.86, sharp=.95,
              morph=6.6, pad_top=.27, pad_side=.19, pad_bottom=.02, op=.88,
              arcs=1, ribbons=0, streaks=0, motes=6, mode="swirl"),
    717: dict(c1="#ffd166", c2="#7fd0ff", spread=11, rise=86, gain=.94, sharp=.9,
              morph=4.2, pad_top=.25, pad_side=.17, pad_bottom=.02, op=.94,
              arcs=2, ribbons=0, streaks=4, motes=6, mode="rise"),
}


def _hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _smooth_noise(rng, h: int, w: int, cells_x: int, cells_y: int):
    grid = (rng.random((max(2, cells_y), max(2, cells_x))) * 255).astype(np.uint8)
    im = Image.fromarray(grid, "L").resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


def _aura_frame(cut: Image.Image, c1: str, c2: str, cfg: dict, phase: int, seed: int):
    """One aura frame shaped by the cutout silhouette; returns (RGBA, rect)."""
    iw, ih = cut.size
    scale = min(1.0, 720 / ih)
    w, h = max(1, round(iw * scale)), max(1, round(ih * scale))
    resized = cut.resize((w, h), Image.LANCZOS)
    pl = round(w * cfg["pad_side"])
    pr = pl
    pt = round(h * cfg["pad_top"])
    pb = round(h * cfg["pad_bottom"])
    W, H = w + pl + pr, h + pt + pb
    alpha = np.zeros((H, W), np.float32)
    alpha[pt:pt + h, pl:pl + w] = np.asarray(resized.getchannel("A"), dtype=np.float32) / 255.0
    img = Image.fromarray((alpha * 255).astype(np.uint8), "L")
    spread = max(1, int(cfg["spread"] * (1.0, .88, 1.08, .95)[phase]))
    size = spread * 2 + 1
    base = np.asarray(img.filter(ImageFilter.MaxFilter(size))
                      .filter(ImageFilter.GaussianBlur(max(1.0, spread * .62))), dtype=np.float32) / 255.0
    rng = np.random.default_rng(seed)
    n1 = _smooth_noise(rng, H, W, 7, 3)
    n2 = _smooth_noise(rng, H, W, 26, 9)
    n3 = _smooth_noise(rng, H, W, 3, 2)
    K = min(max(2, int(cfg["rise"] * scale * (0.78, 1.12, .94, 1.24)[phase])), pt + int(h * .10))
    flame = np.zeros((H, W), np.float32)
    zeros = np.zeros((K, W), np.float32)
    for k in range(K):
        src = base if k == 0 else np.vstack((zeros[:k], base[:-k]))
        t = k / K
        reach = .60 * n1 + .40 * n3 + .05
        lick = np.clip((n2 - .28) * 2.2, .08, 1.0)
        wgt = np.exp(-(t * t) / (.10 + .62 * reach)) * (.18 + .82 * lick)
        np.maximum(flame, src * wgt, out=flame)
    aura = np.clip(np.maximum(base * .90, flame * 2.05), 0, 1)
    aura = np.clip((aura - .07) * 1.28, 0, 1)
    aura = np.asarray(Image.fromarray((aura * 255).astype(np.uint8), "L")
                      .filter(ImageFilter.GaussianBlur(.9)), dtype=np.float32) / 255.0
    aura = np.clip(aura * cfg["gain"], 0, 1) ** cfg["sharp"]
    rgb1 = np.array(_hex_rgb(c1), np.float32)
    rgb2 = np.array(_hex_rgb(c2), np.float32)
    inner = (np.clip(base * 1.3, 0, 1) ** 1.8)[..., None]
    rgb = rgb1 * (1 - inner) + rgb2 * inner
    out = np.zeros((H, W, 4), np.float32)
    out[..., :3] = np.clip(rgb, 0, 255)
    out[..., 3] = aura * 255
    return Image.fromarray(out.astype(np.uint8), "RGBA"), (pl, pt, w, h)


def _aura_layers_svg(u: dict, info: dict, cfg: dict) -> str:
    mx, my, mw, mh = info["main"]
    if cfg.get("dual"):
        layers = [(PARTS_DIR / f"{u['parts'][0]}.webp", cfg["c1"], cfg["c2"]),
                  (PARTS_DIR / f"{u['parts'][1]}.webp", cfg["c1b"], cfg["c2b"])]
    else:
        layers = [(CHAR_DIR / f"{u['id']}.webp", cfg["c1"], cfg["c2"])]
    out: list[str] = []
    for li, (path, c1, c2) in enumerate(layers):
        cut = Image.open(path).convert("RGBA")
        rect = None
        frames: list[str] = []
        for i in range(4):
            fr, rect = _aura_frame(cut, c1, c2, cfg, i, u["id"] * 131 + li * 997 + i * 37 + 1)
            buf = io.BytesIO()
            fr.save(buf, "WEBP", quality=70, method=4)
            frames.append(base64.b64encode(buf.getvalue()).decode("ascii"))
        pl, pt, cw, ch = rect
        W, H = fr.size
        factor = mw / cw
        ax, ay, aw, ah = mx - pl * factor, my - pt * factor, W * factor, H * factor
        dur = cfg["morph"]
        for i, b64 in enumerate(frames):
            cls = "lgs-plume lgs-aura-base" if i == 0 else "lgs-plume"
            style = f"--pd:{fid(dur)}s;--pdel:{fid(dur * i / 4)}s;--po:{fid(cfg['op'])}"
            out.append(
                f'<image class="{cls}" href="data:image/webp;base64,{b64}" x="{fid(ax)}" y="{fid(ay)}" '
                f'width="{fid(aw)}" height="{fid(ah)}" preserveAspectRatio="none" style="{style}"/>'
            )
    return "\n".join(out)


def aura_back_v6(u: dict, rng: random.Random, base_y: float, span: float, info: dict, hero: bool = False) -> str:
    """Silhouette ki aura plus a few restrained, unit-specific accents."""
    cfg = AURA_PROFILES[u["id"]]
    a, a2 = u["accent"], u["accent2"]
    mx, my, mw, mh = info["main"]
    out = [_aura_layers_svg(u, info, cfg)]

    # Short, sparse arcs near the body edge (electric / shockwave / dark units only).
    for i in range(cfg.get("arcs", 0)):
        side = -1 if i % 2 == 0 else 1
        x0 = (mx + (0 if side < 0 else mw)) + side * mw * rng.uniform(0.02, 0.10)
        y0 = my + mh * rng.uniform(0.16, 0.40)
        x1 = mx + mw * (0.35 if side < 0 else 0.65) + side * mw * rng.uniform(-0.02, 0.06)
        y1 = my + mh * rng.uniform(0.44, 0.62)
        d = jagged(rng, x0, y0, x1, y1, 5, mw * 0.045)
        bx, by = x0 + (x1 - x0) * rng.uniform(.35, .65), y0 + (y1 - y0) * rng.uniform(.35, .65)
        d2 = jagged(rng, bx, by, bx + side * mw * rng.uniform(.05, .12), by - mh * rng.uniform(.04, .09), 3, mw * .03)
        col = a if i % 2 == 0 else a2
        out.append(
            f'<g class="lgs-arc" style="animation-duration:{fid(3.2 + i * 0.7)}s;animation-delay:-{fid(0.5 + i * 1.1)}s">'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity=".3" filter="url(#blurS)"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/>'
            f'<path d="{d2}" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/></g>'
        )

    # Calm flowing energy ribbons (ribbon and primal units only).
    for i in range(cfg.get("ribbons", 0)):
        yy = my + mh * (0.30 + 0.17 * i)
        x0, x1 = mx - mw * 0.16, mx + mw * 1.16
        bend = mh * (0.05 if i % 2 == 0 else -0.05)
        d = curve_path(x0, yy, x1, yy - mh * 0.03, bend)
        col = a if i % 2 == 0 else a2
        out.append(
            f'<path class="lgs-wisp" d="{d}" fill="none" stroke="{col}" stroke-width="{fid(mw * 0.03)}" '
            f'stroke-linecap="round" opacity=".3" style="--wd:{fid(cfg["morph"] * rng.uniform(0.9, 1.2))}s;animation-delay:-{fid(i * 1.3)}s"/>'
        )

    # Ground-level impact shards (impact and shockwave units only).
    for i in range(cfg.get("streaks", 0)):
        t = (i + .5) / cfg["streaks"]
        ang = math.radians(198 + t * 144)
        r0, r1 = span * 0.52, span * (1.0 + rng.uniform(0, .22))
        by = base_y * 0.92
        ox, oy = mx + mw / 2 + math.cos(ang) * r0, by + math.sin(ang) * r0 * 1.1
        ex, ey = mx + mw / 2 + math.cos(ang) * r1, by + math.sin(ang) * r1 * 1.1
        nx, ny = -math.sin(ang), math.cos(ang) * 1.1
        hw = rng.uniform(2.2, 4.0)
        d = (f"M{fid(ox + nx * hw)} {fid(oy + ny * hw)} L{fid(ex)} {fid(ey)} "
             f"L{fid(ox - nx * hw)} {fid(oy - ny * hw)} Z")
        col = "url(#streakA)" if i % 2 == 0 else "url(#streakB)"
        out.append(
            f'<path class="lgs-streak" d="{d}" fill="{col}" style="--sd:{fid(4.6 + (i % 3) * .7)}s;'
            f'--d:{fid(4.6 + (i % 3) * .7)}s;animation-delay:-{fid(i * .62 + rng.uniform(0, .5))}s"/>'
        )
    return "\n".join(out)


def aura_front_v6(u: dict, rng: random.Random, base_y: float, span: float, info: dict, hero: bool = False) -> str:
    """Sparse foreground embers that reinforce the depth separation."""
    cfg = AURA_PROFILES[u["id"]]
    a, a2 = u["accent"], u["accent2"]
    mx, my, mw, mh = info["main"]
    out: list[str] = []
    for i in range(cfg.get("motes", 6)):
        x = mx + mw * 0.5 + (rng.random() * 2 - 1) * mw * 0.62
        y = my + mh * rng.uniform(0.35, 0.92)
        r = rng.choice([1.4, 1.9, 2.4])
        col = a if i % 3 else a2
        if cfg["mode"] == "swirl":
            dx, dy = rng.uniform(-58, 58), -rng.uniform(22, 62)
        elif cfg["mode"] == "drift":
            dx, dy = rng.uniform(20, 60), -rng.uniform(22, 50)
        else:
            dx, dy = rng.uniform(-18, 18), -rng.uniform(56, 112)
        out.append(
            f'<circle class="lgs-mote" cx="{fid(x)}" cy="{fid(y)}" r="{fid(r)}" fill="{col}" '
            f'style="--dx:{fid(dx)}px;--dy:{fid(dy)}px;--o:{fid(rng.uniform(.5, .86))};'
            f'animation-duration:{fid(rng.uniform(5.0, 8.4))}s;animation-delay:-{fid(rng.uniform(0, 7))}s"/>'
        )
    return "\n".join(out)


def shared_style() -> str:
    return """<style>
.lgs-pulse,.lgs-rim,.lgs-ghost,.lgs-char,.lgs-plume,.lgs-arc,.lgs-wisp,.lgs-mote,.lgs-streak{will-change:transform,opacity}
.lgs-pulse{transform-box:fill-box;transform-origin:center;animation:lgsPulse var(--d,7s) cubic-bezier(.45,0,.55,1) infinite}
@keyframes lgsPulse{0%,100%{opacity:.52;transform:scale(.97)}50%{opacity:.9;transform:scale(1.035)}}
.lgs-rim{animation:lgsRim var(--rd,6.4s) cubic-bezier(.45,0,.55,1) infinite}
@keyframes lgsRim{0%,100%{opacity:.5;transform:translateY(0) scale(1.01)}50%{opacity:.86;transform:translateY(-3px) scale(1.032)}}
.lgs-ghost{animation:lgsGhost 9s ease-in-out infinite;opacity:.32}
@keyframes lgsGhost{0%,100%{opacity:.28;transform:translate(6px,10px)}50%{opacity:.4;transform:translate(8px,12px)}}
.lgs-char{transform-box:fill-box;transform-origin:50% 100%;animation:lgsFloatChar var(--float,6.8s) cubic-bezier(.45,0,.55,1) infinite}
@keyframes lgsFloatChar{0%,100%{transform:translateY(0) rotate(calc(var(--rot,.3deg) * -1))}50%{transform:translateY(calc(var(--amp,7px) * -1)) rotate(var(--rot,.3deg))}}
.lgs-duo-a{transform-box:fill-box;transform-origin:50% 100%;animation:lgsFloatChar var(--fa,6.4s) cubic-bezier(.45,0,.55,1) infinite}
.lgs-duo-b{transform-box:fill-box;transform-origin:50% 100%;animation:lgsFloatChar var(--fb,7.4s) cubic-bezier(.45,0,.55,1) infinite;animation-delay:-1.7s}
.lgs-plume{opacity:0;transform-box:fill-box;transform-origin:50% 100%;animation:lgsPlume var(--pd,5.4s) cubic-bezier(.4,0,.6,1) infinite;animation-delay:var(--pdel,0s)}
.lgs-plume.lgs-aura-base{opacity:var(--po,.94)}
@keyframes lgsPlume{0%{opacity:calc(var(--po,.94) * .6);transform:translateY(4px) scale(.985)}6%{opacity:var(--po,.94);transform:translateY(0) scale(1)}22%{opacity:var(--po,.94)}30%{opacity:0;transform:translateY(-8px) scale(1.016)}100%{opacity:0;transform:translateY(-8px) scale(1.016)}}
.lgs-arc{transform-box:fill-box;animation:lgsArc 4.6s steps(1,end) infinite}
@keyframes lgsArc{0%,100%{opacity:.12}8%{opacity:.85}14%{opacity:.2}22%{opacity:.92}34%{opacity:.25}52%{opacity:.72}64%{opacity:.18}80%{opacity:.8}90%{opacity:.3}}
.lgs-wisp{transform-box:fill-box;transform-origin:center;animation:lgsWisp var(--wd,8.4s) ease-in-out infinite alternate}
@keyframes lgsWisp{0%{opacity:.14;transform:translate(-11px,6px) scale(.97)}100%{opacity:.4;transform:translate(11px,-6px) scale(1.03)}}
.lgs-mote{animation:lgsMote 6.8s linear infinite}
@keyframes lgsMote{0%{opacity:0;transform:translate(0,0) scale(.65)}15%{opacity:var(--o,.85)}100%{opacity:0;transform:translate(var(--dx,0px),var(--dy,-70px)) scale(1.05)}}
.lgs-streak{transform-box:fill-box;transform-origin:center;animation:lgsStreak var(--d,4.8s) cubic-bezier(.2,.6,.3,1) infinite}
@keyframes lgsStreak{0%{opacity:0;transform:scale(.55)}16%{opacity:.85}100%{opacity:0;transform:scale(1.24)}}
@media(prefers-reduced-motion:reduce){.lgs-pulse,.lgs-rim,.lgs-ghost,.lgs-char,.lgs-duo-a,.lgs-duo-b,.lgs-plume,.lgs-arc,.lgs-wisp,.lgs-mote,.lgs-streak{animation:none!important}}
</style>"""


def shared_defs(u: dict, width: int, height: int) -> str:
    a, a2 = u["accent"], u["accent2"]
    return f"""<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#151923"/><stop offset=".58" stop-color="#0d1017"/><stop offset="1" stop-color="#080a0f"/></linearGradient>
<radialGradient id="backLight" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{a}" stop-opacity=".11"/><stop offset=".55" stop-color="{a}" stop-opacity=".04"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<linearGradient id="bodyA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset=".5" stop-color="{a}" stop-opacity=".24"/><stop offset="1" stop-color="{a}" stop-opacity=".56"/></linearGradient>
<linearGradient id="bodyB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a2}" stop-opacity="0"/><stop offset=".55" stop-color="{a2}" stop-opacity=".18"/><stop offset="1" stop-color="{a2}" stop-opacity=".44"/></linearGradient>
<linearGradient id="plumeA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset=".38" stop-color="{a}" stop-opacity=".58"/><stop offset=".82" stop-color="{a}" stop-opacity=".92"/><stop offset="1" stop-color="{a2}" stop-opacity=".98"/></linearGradient>
<linearGradient id="plumeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a2}" stop-opacity="0"/><stop offset=".38" stop-color="{a2}" stop-opacity=".5"/><stop offset=".82" stop-color="{a2}" stop-opacity=".86"/><stop offset="1" stop-color="#ffffff" stop-opacity=".92"/></linearGradient>
<linearGradient id="coreA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".65" stop-color="{a2}" stop-opacity=".22"/><stop offset="1" stop-color="#ffffff" stop-opacity=".42"/></linearGradient>
<linearGradient id="coreB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".65" stop-color="{a}" stop-opacity=".2"/><stop offset="1" stop-color="#ffffff" stop-opacity=".36"/></linearGradient>
<linearGradient id="streakA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset="1" stop-color="{a}" stop-opacity=".7"/></linearGradient>
<linearGradient id="streakB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a2}" stop-opacity="0"/><stop offset="1" stop-color="{a2}" stop-opacity=".6"/></linearGradient>
<radialGradient id="floorLight" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{a}" stop-opacity=".3"/><stop offset=".6" stop-color="{a}" stop-opacity=".08"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<radialGradient id="groundShadow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000000" stop-opacity=".6"/><stop offset="1" stop-color="#000000" stop-opacity="0"/></radialGradient>
<filter id="blurL" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="11"/></filter>
<filter id="blurM" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="blurS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="1.8"/></filter>
<linearGradient id="glowA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset=".6" stop-color="{a}" stop-opacity=".3"/><stop offset="1" stop-color="{a}" stop-opacity=".62"/></linearGradient>
<linearGradient id="glowB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a2}" stop-opacity="0"/><stop offset=".6" stop-color="{a2}" stop-opacity=".24"/><stop offset="1" stop-color="{a2}" stop-opacity=".52"/></linearGradient>
<filter id="rimA" x="-30%" y="-25%" width="160%" height="150%"><feFlood flood-color="{a}" result="c"/><feComposite in="c" in2="SourceAlpha" operator="in" result="t"/><feGaussianBlur in="t" stdDeviation="7"/></filter>
<filter id="rimB" x="-40%" y="-35%" width="180%" height="170%"><feFlood flood-color="{a2}" result="c"/><feComposite in="c" in2="SourceAlpha" operator="in" result="t"/><feGaussianBlur in="t" stdDeviation="14"/></filter>
<filter id="ghost" x="-25%" y="-20%" width="150%" height="145%"><feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .7 0"/><feGaussianBlur stdDeviation="5"/></filter>
<filter id="charShadow" x="-25%" y="-20%" width="150%" height="145%"><feDropShadow dx="0" dy="14" stdDeviation="11" flood-color="#000000" flood-opacity=".5"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".86" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<linearGradient id="frontFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#080a0f" stop-opacity="0"/><stop offset="1" stop-color="#080a0f" stop-opacity=".66"/></linearGradient>
<clipPath id="canvas"><rect x="0" y="0" width="{width}" height="{height}" rx="{24 if width > 1000 else 20}"/></clipPath>
</defs>"""


def art_defs(u: dict) -> tuple[str, dict]:
    """Embed the character artwork once and return placement info for the layers."""
    info = {}
    blocks = []
    data, iw, ih = embed(CHAR_DIR / f"{u['id']}.webp")
    x, y, w, h = place(u, iw, ih)
    info["main"] = (x, y, w, h)
    blocks.append(
        f'<image id="art-{u["id"]}" href="data:image/webp;base64,{data}" x="{fid(x)}" y="{fid(y)}" '
        f'width="{fid(w)}" height="{fid(h)}" preserveAspectRatio="xMidYMax meet"/>'
    )
    if u.get("parts"):
        # Parts share the combined canvas geometry, so the same placement applies.
        for part in u["parts"]:
            pdata, piw, pih = embed(PARTS_DIR / f"{part}.webp")
            if (piw, pih) != (iw, ih):
                raise SystemExit(f"{part}: part must match canonical canvas {iw}x{ih}")
            blocks.append(
                f'<image id="part-{part}" href="data:image/webp;base64,{pdata}" x="{fid(x)}" y="{fid(y)}" '
                f'width="{fid(w)}" height="{fid(h)}" preserveAspectRatio="xMidYMax meet"/>'
            )
        info["parts"] = u["parts"]
    return "\n".join(blocks), info


def char_depth_stack(u: dict, info: dict) -> str:
    """Depth ghost, accent rim glow and character layer with layered timing."""
    main = info["main"]
    cx, bottom = u["cx"], u["art_bottom"]
    shadow = (
        f'<ellipse cx="{fid(cx)}" cy="{fid(bottom - 2)}" rx="{fid(min(main[2] * 0.5, 220))}" '
        f'ry="{fid(15 if main[2] < 600 else 21)}" fill="url(#groundShadow)"/>'
    )
    ghost = (
        f'<g class="lgs-ghost"><use href="#art-{u["id"]}" filter="url(#ghost)"/></g>'
    )
    rim = (
        f'<g class="lgs-rim" style="--rd:{fid(u["rim_dur"])}s" opacity=".44"><use href="#art-{u["id"]}" filter="url(#rimA)"/></g>\n'
        f'<g class="lgs-rim" style="--rd:{fid(u["rim_dur"] * 1.28)}s;animation-delay:-1.4s" opacity=".22">'
        f'<use href="#art-{u["id"]}" filter="url(#rimB)"/></g>'
    )
    if info.get("parts"):
        a, b = info["parts"]
        char = (
            f'<g class="lgs-char" style="--float:{fid(u["float_dur"])}s;--amp:{fid(u["amp"])}px;--rot:0deg">'
            f'<g class="lgs-duo-a" style="--fa:{fid(u["float_dur"])}s;--amp:{fid(u["amp"])}px;--rot:{fid(u["rot"])}deg">'
            f'<use href="#part-{a}" filter="url(#charShadow)"/></g>'
            f'<g class="lgs-duo-b" style="--fb:{fid(u["float_dur"] * 1.16)}s;--amp:{fid(u["amp"] * 0.82)}px;--rot:{fid(u["rot"] * 0.8)}deg">'
            f'<use href="#part-{b}" filter="url(#charShadow)"/></g></g>'
        )
    else:
        char = (
            f'<g class="lgs-char" style="--float:{fid(u["float_dur"])}s;--amp:{fid(u["amp"])}px;--rot:{fid(u["rot"])}deg">'
            f'<use href="#art-{u["id"]}" filter="url(#charShadow)"/></g>'
        )
    return f"{shadow}\n{ghost}\n{rim}\n{char}"


def meta_element(u: dict, kind: str) -> str:
    layered = f' data-layered-parts="{"+".join(u["parts"])}"' if u.get("parts") else ""
    return (
        f'<metadata id="legends-source" data-roster-id="{u["id"]}" data-dbl-code="{u["code"]}" '
        f'data-source="https://dblegends.net/character/{u["id"]}" data-asset="assets/legends/characters/{u["id"]}.webp" '
        f'data-asset-type="cutout" data-rarity="{u["rarity"]}" data-role="{u["role"].lower()}" '
        f'data-aura="{u["aura"]}" data-motion-profile="{u["profile"]}" data-motion-tier="{MOTION_TIER}" '
        f'data-depth-stack="{",".join(DEPTH_LAYERS)}" data-presentation="{kind}"{layered} '
        f'data-design-system="{DESIGN_TOKENS["version"]}"/>'
    )


def card_svg(u: dict) -> tuple[str, dict]:
    rng = random.Random(u["seed"] * 7919 + 13)
    art_blocks, info = art_defs(u)
    iw, ih = Image.open(CHAR_DIR / f"{u['id']}.webp").size
    a, a2 = u["accent"], u["accent2"]
    W, H = 760, 900
    PANEL = 704
    name_len = len(u["display"])
    name_size = 76 if name_len <= 11 else 68 if name_len <= 15 else 58 if name_len <= 19 else 50

    style = shared_style()
    defs_base = shared_defs(u, W, H)
    rarity_w = len(u["rarity"]) * 11.5 + 18
    role_txt = "DUO UNIT" if u["role"] == "DUO" else "SUPPORT"
    title = f"{u['name']} — {u['rarity']} roster card"
    layered_note = (
        " SSJ3 Goku and SSJ2 Vegeta are separate source layers and float on independent phases."
        if u.get("parts") else ""
    )
    desc = (
        f"{u['name']} ({u['rarity']}, {u['code']}), character ID {u['id']}. "
        f"Editorial cutout card with an original {u['aura']} aura recreated from the character silhouette and a "
        f"{u['profile']} motion profile. Layered 2.5D depth: aura behind, dark depth ghost, accent rim glow, "
        f"the character cutout and a foreground haze; it is a parallax illusion, not a skeletal rig.{layered_note} "
        f"Source: https://dblegends.net/character/{u['id']}. Fan profile with attribution."
    )
    aria = (
        f"<title id=\"title\">{html.escape(title)}</title>\n"
        f"<desc id=\"desc\">{html.escape(desc)}</desc>\n"
        + meta_element(u, "support-card")
    )

    body = f"""<g clip-path="url(#canvas)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<ellipse cx="{fid(u['cx'])}" cy="330" rx="350" ry="380" fill="url(#backLight)"/>
<text x="704" y="146" text-anchor="end" font-family="{DISPLAY}" font-size="168" font-weight="700" letter-spacing="2" fill="#ffffff" opacity=".04">{u['id']}</text>
{aura_back_v6(u, rng, PANEL, u['span'], info)}
{char_depth_stack(u, info)}
<rect x="0" y="548" width="{W}" height="156" fill="url(#frontFade)"/>
{aura_front_v6(u, rng, PANEL, u['span'], info)}
<rect x="0" y="{PANEL}" width="{W}" height="{H - PANEL}" fill="#0a0c11"/>
<rect x="0" y="{PANEL}" width="{W}" height="1" fill="#ffffff" opacity=".08"/>
<rect x="56" y="730" width="40" height="3" rx="1.5" fill="{a}"/>
<text x="56" y="772" font-family="{META}" font-size="15" font-weight="700" letter-spacing="2.2" fill="{a}">{u['rarity']}</text>
<text x="{fid(56 + rarity_w + 22)}" y="772" font-family="{META}" font-size="13" letter-spacing="1.8" fill="#9aa3b2">{role_txt}</text>
<text x="704" y="772" text-anchor="end" font-family="{META}" font-size="15" font-weight="700" letter-spacing="1.2" fill="#c3cad6">{u['code']}</text>
<text x="56" y="836" font-family="{DISPLAY}" font-size="{name_size}" font-weight="700" letter-spacing=".6" fill="#f2f4f8">{html.escape(u['display'])}</text>
<text x="56" y="870" font-family="{BODY}" font-size="19" fill="#9aa3b2">{html.escape(u['name'])}</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>"""

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">\n'
        f"{aria}\n{style}\n{defs_base}\n<defs>\n{art_blocks}\n</defs>\n{body}\n</svg>\n"
    )
    meta = dict(
        id=u["id"], file=f"assets/legends/{u['slug']}.svg", gif=f"assets/legends/{u['slug']}.gif",
        display=u["display"], name=u["name"], code=u["code"], rarity=u["rarity"], role=u["role"],
        aura=u["aura"], motion_profile=u["profile"], accent=u["accent"], accent2=u["accent2"],
        motion_tier=MOTION_TIER, depth_layers=DEPTH_LAYERS,
        layered_source_parts=u.get("parts", []),
        float_duration_s=u["float_dur"], lift_px=u["amp"], tilt_deg=u["rot"],
        rim_duration_s=u["rim_dur"], plume_duration_s=u["plume_dur"], aura_duration_s=u["glow_dur"],
        source_pixels=f"{iw}x{ih}",
    )
    return svg, meta


def hero_svg() -> tuple[str, dict]:
    u = HERO
    rng = random.Random(u["seed"] * 7919 + 13)
    art_blocks, info = art_defs(u)
    iw, ih = Image.open(CHAR_DIR / f"{u['id']}.webp").size
    a, a2, edge = u["accent"], u["accent2"], u["edge"]
    W, H = 1600, 900
    style = shared_style()
    defs_base = shared_defs(u, W, H)
    desc = (
        "Super Saiyan God SS Vegito (ULTRA, DBL61-01U) — main hero banner, character ID 554. "
        "Official Dragon Ball Legends character cutout on an editorial ink backdrop with a blue-white electric aura "
        "recreated from the character silhouette and a layered 2.5D depth stack: aura behind, dark depth ghost, accent rim glow, "
        "the character cutout and a foreground haze. This is a parallax illusion, not a skeletal rig. "
        "Frame, typography and aura are original; no official effect layer. Fan profile with attribution; rights review pending."
    )
    aria = (
        "<title id=\"title\">Super Saiyan God SS Vegito — ULTRA main hero banner</title>\n"
        f"<desc id=\"desc\">{html.escape(desc)}</desc>\n"
        + meta_element(u, "hero-banner")
    )
    body = f"""<g clip-path="url(#canvas)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<ellipse cx="{fid(u['cx'])}" cy="392" rx="480" ry="470" fill="url(#backLight)"/>
<text x="1504" y="760" text-anchor="end" font-family="{DISPLAY}" font-size="470" font-weight="700" letter-spacing="6" fill="#ffffff" opacity=".03">554</text>
{aura_back_v6(u, rng, 900, u['span'], info, hero=True)}
<line x1="940" y1="116" x2="940" y2="784" stroke="#ffffff" stroke-opacity=".07" stroke-width="1"/>
{char_depth_stack(u, info)}
<rect x="760" y="650" width="840" height="250" fill="url(#frontFade)"/>
{aura_front_v6(u, rng, 900, u['span'], info, hero=True)}
<rect x="96" y="112" width="40" height="3" rx="1.5" fill="{a}"/>
<text x="96" y="156" font-family="{BODY}" font-size="20" font-weight="600" letter-spacing="5.2" fill="#8b95a7">DRAGON BALL LEGENDS · FAN PROFILE</text>
<text x="96" y="392" font-family="{DISPLAY}" font-size="168" font-weight="700" letter-spacing="3" fill="#f5f7fb">SSGSS</text>
<text x="96" y="552" font-family="{DISPLAY}" font-size="168" font-weight="700" letter-spacing="3" fill="#f5f7fb">VEGITO</text>
<text x="98" y="622" font-family="{BODY}" font-size="36" fill="#b8c1d0">Super Saiyan God SS Vegito</text>
<line x1="96" y1="666" x2="736" y2="666" stroke="#ffffff" stroke-opacity=".12" stroke-width="1"/>
<text x="96" y="718" font-family="{META}" font-size="22" font-weight="700" letter-spacing="4.4" fill="{edge}">ULTRA</text>
<text x="222" y="718" font-family="{META}" font-size="22" letter-spacing="2" fill="#9aa3b2">DBL61-01U</text>
<text x="450" y="718" font-family="{META}" font-size="22" letter-spacing="2" fill="#9aa3b2">·  CHARACTER ID 554</text>
<text x="96" y="776" font-family="{BODY}" font-size="16" font-weight="600" letter-spacing="3.2" fill="{edge}">MAIN HERO</text>
<text x="96" y="836" font-family="{BODY}" font-size="15" letter-spacing="2.6" fill="#6f7889">OFFICIAL CHARACTER ARTWORK · dblegends.net/character/554</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="23.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>"""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">\n'
        f"{aria}\n{style}\n{defs_base}\n<defs>\n{art_blocks}\n</defs>\n{body}\n</svg>\n"
    )
    meta = dict(
        roster_id=u["id"], role="hero", file=f"assets/legends/{u['slug']}.svg", gif=f"assets/legends/{u['slug']}.gif",
        display=u["display"], name=u["name"], code=u["code"], rarity=u["rarity"], aura=u["aura"],
        motion_profile=u["profile"], accent=u["accent"], accent2=u["accent2"],
        motion_tier=MOTION_TIER, depth_layers=DEPTH_LAYERS, layered_source_parts=[],
        float_duration_s=u["float_dur"], lift_px=u["amp"], tilt_deg=u["rot"],
        rim_duration_s=u["rim_dur"], plume_duration_s=u["plume_dur"], aura_duration_s=u["glow_dur"],
        source_pixels=f"{iw}x{ih}",
    )
    return svg, meta


def main() -> None:
    ids = [u["id"] for u in UNITS]
    assert len(ids) == len(set(ids)) == 8 and HERO["id"] not in ids, "duplicate character ids"
    profiles = [HERO["profile"]] + [u["profile"] for u in UNITS]
    assert len(set(profiles)) == 9, "every unit needs its own motion profile"

    hero_text, hero_meta = hero_svg()
    (ASSETS / f"{HERO['slug']}.svg").write_text(hero_text, encoding="utf-8", newline="\n")
    print("wrote", f"assets/legends/{HERO['slug']}.svg", "hero", hero_meta["motion_profile"])

    manifest = []
    for u in UNITS:
        svg, meta = card_svg(u)
        (ASSETS / f"{u['slug']}.svg").write_text(svg, encoding="utf-8", newline="\n")
        manifest.append(meta)
        print("wrote", meta["file"], meta["motion_profile"])

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "schema_version": 2,
        "generated_by": "tools/build_legends_cards.py",
        "design_system": DESIGN_TOKENS,
        "hero": hero_meta,
        "cards": manifest,
    }, indent=2) + "\n", encoding="utf-8")
    print("cards:", len(manifest), "unique ids:", len({m['id'] for m in manifest}), "hero id:", hero_meta["roster_id"])


if __name__ == "__main__":
    main()
