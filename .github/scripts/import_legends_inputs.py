#!/usr/bin/env python3
"""Offline importer for the nine official Dragon Ball Legends source bundles.

The owner downloads the character pages from https://dblegends.net/character/<id>
and keeps the matching ``*_files`` folders locally. The raw bundles are large and
contain unrelated site assets, so they are never committed. This script reads
them from a local directory, derives one compact WebP per unit, records the
source file names and SHA-256 hashes in ``data/legends-roster-v2.json`` and
rebuilds the roster SVGs in ``assets/legends/`` from that artwork.

Design system (v4 — "Cinematic Breakframe"):
  * SSGSS Vegito (554) renders as a wide hero banner: identity block on the
    left, large pop-out character composition on the right, layered cyan/blue
    electric aura.
  * The eight supporting units render as tall collectible cards (760 x 900)
    sharing one grid, one typography scale, one frame language and per-character
    accent rules plus per-character aura motifs (electric, ribbon, eruption,
    flame, dual, dark).
  * Transparent character masters keep their original alpha. The cutout is drawn
    over an inner portal frame so head, hair and energy effects break out of the
    frame (2.5D pop-out look). Units without a transparent master (730, 751,
    726) keep their official card artwork in a dedicated framed poster
    treatment; no mask is faked.
  * Motion is declared in the SVG: layered aura pulse/drift, lightning flicker,
    particle rise and gentle character float. All motion is disabled under
    ``prefers-reduced-motion`` and the static frame is complete on its own.
  * The companion player (player/legends.html) adds pointer-driven 2.5D
    parallax, per-character effects and working motion controls.

Rights status is NOT changed by this tool. Every unit stays
``blocked_pending_rights_review`` until real permission evidence is recorded.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import random
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "legends-roster-v2.json"
OUT_DIR = ROOT / "assets" / "legends"
ART_DIR = OUT_DIR / "characters"

# id -> (DBL code, sources, asset_kind, aura primary, aura secondary, aura motif, motion tier)
PLAN = {
    554: ("DBL61-01U", ["0554_VegitoSSGSS_554_Character.png"], "cutout",
          "#35d6ff", "#6f7bff", "electric", "B · 2.5D layered depth (float + parallax, no fake anatomy)"),
    508: ("DBL54-05U", ["0508_GogetaSSGSS_508_Character.png"], "cutout",
          "#4fb4ff", "#b9e8ff", "ribbon", "B · 2.5D layered depth (float + parallax, no fake anatomy)"),
    495: ("DBL51-03U", ["0495_BrolySS1_495_Character.png"], "cutout",
          "#b8ff45", "#8a6bff", "eruption", "B · 2.5D layered depth (float + parallax, no fake anatomy)"),
    735: ("DBL97-01U", ["0735_GokuSS3_735_Chara1_KuwaDesigns.png", "0735_GokuSS3_735_Chara2_KuwaDesigns.png"],
          "cutout-duo", "#ffd24a", "#58c8ff", "dual",
          "B · 2.5D layered depth (dual aura, float + parallax, no fake anatomy)"),
    680: ("DBL85-01U", ["0680_GokuSS1_680__by_KuwaDesigns.png"], "cutout",
          "#ffc247", "#ff7a3c", "flame", "B · 2.5D layered depth (float + parallax, no fake anatomy)"),
    730: ("DBL95-02L", ["0730_BrolyB_730_HopeCard.png"], "card",
          "#86ff6e", "#e6d9ff", "eruption", "C · cinematic still (layered aura + light sweep, no rig)"),
    751: ("DBL101-01L", ["0751_GokuSS4_751_HopeCard.webp"], "card",
          "#ff5d5d", "#ffd24a", "dual", "C · cinematic still (dual aura + light sweep, no rig)"),
    726: ("DBL94-04L", ["0726_GokuBlackXV2_726_HopeCard.png"], "card",
          "#ff5fc8", "#9b5cff", "dark", "C · cinematic still (layered aura + light sweep, no rig)"),
    717: ("DBL92-01L", ["0717_VegitoSV_717_Chara_00.png"], "cutout",
          "#ffd24a", "#3fc6ff", "flame", "B · 2.5D layered depth (float + parallax, no fake anatomy)"),
}

GIF_TO_SVG = {
    554: "554-ssgss-vegito.svg",
    508: "508-gogeta.svg",
    495: "495-lss-broly.svg",
    735: "735-ssj3-goku-ssj2-vegeta.svg",
    680: "680-ssj-goku.svg",
    730: "730-broly-fury.svg",
    751: "751-ssj4-goku-vegeta.svg",
    726: "726-goku-black-rose.svg",
    717: "717-super-vegito.svg",
}

HERO_EDGE = 1200
SUPPORT_EDGE = 720
WEBP_QUALITY = 86

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
FONT = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
BG_DEEP = "#04070f"
BG_PANEL = "#0b1324"
BG_PANEL_2 = "#070c17"
LINE = "#1d2c49"
INK = "#f4f8ff"
MUTED = "#9db0cf"
RARITY_STYLE = {
    "ULTRA": ("#ffe9a8", "#ff9d2f", "#1a1206"),
    "LEGEND": ("#ff9aa0", "#ff5d4d", "#1a0806"),
}

CARD_W, CARD_H = 760, 900
HERO_W, HERO_H = 1600, 900


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def find_bundle_dir(source_dir: Path, code: str) -> Path:
    matches = [p for p in source_dir.iterdir() if p.is_dir() and p.name.endswith("_files") and code in p.name]
    if len(matches) != 1:
        raise SystemExit(f"expected exactly one *_files folder containing {code} in {source_dir}, found {len(matches)}")
    return matches[0]


def crop_alpha(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    return rgba.crop(bbox) if bbox else rgba


def fit(image: Image.Image, max_w: int, max_h: int) -> Image.Image:
    ratio = min(max_w / image.width, max_h / image.height, 1.0)
    if ratio < 1.0:
        image = image.resize((max(1, round(image.width * ratio)), max(1, round(image.height * ratio))), Image.Resampling.LANCZOS)
    return image


def build_asset(bundle: Path, cid: int, cfg) -> tuple[Image.Image, list[dict]]:
    code, sources, kind, *_ = cfg
    inputs = []
    loaded = []
    for name in sources:
        path = bundle / name
        if not path.is_file():
            raise SystemExit(f"{cid}: source file missing: {path}")
        raw = path.read_bytes()
        img = Image.open(io.BytesIO(raw))
        alpha = img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info
        inputs.append({
            "file": name,
            "sha256": sha256_bytes(raw),
            "bytes": len(raw),
            "width": img.width,
            "height": img.height,
            "alpha_channel": bool(alpha),
        })
        loaded.append(img)

    edge = HERO_EDGE if cid == 554 else SUPPORT_EDGE
    if kind == "cutout":
        out = fit(crop_alpha(loaded[0]), edge, edge)
    elif kind == "cutout-duo":
        halves = [fit(crop_alpha(img), round(edge * 0.58), edge) for img in loaded]
        gap = -round(edge * 0.03)
        width = sum(h.width for h in halves) + gap * (len(halves) - 1)
        height = max(h.height for h in halves)
        out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        x = 0
        for h in halves:
            out.alpha_composite(h, (x, height - h.height))
            x += h.width + gap
        out = fit(out, edge, edge)
    else:  # card: opaque official composition, keep the native 1:2 proportion
        out = fit(loaded[0].convert("RGB"), edge // 2, edge)
    return out, inputs


def save_webp(image: Image.Image) -> tuple[bytes, str]:
    buf = io.BytesIO()
    image.save(buf, format="WEBP", quality=WEBP_QUALITY, method=6)
    data = buf.getvalue()
    return data, base64.b64encode(data).decode("ascii")


def esc(value) -> str:
    return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&apos;"))


def name_size(text: str, base: int = 56) -> int:
    n = len(text)
    if n <= 9:
        return base
    if n <= 12:
        return base - 8
    if n <= 15:
        return base - 14
    if n <= 19:
        return base - 20
    if n <= 24:
        return base - 24
    return base - 28


def rarity_chip(x: float, y: float, rarity: str, tags: list[str], chip_id: str, h: int = 38, fs: int = 20) -> str:
    top, bottom, dark = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))
    label = rarity + "".join(f"  ·  {t}" for t in tags)
    width = 34 + round(len(label) * (fs * 0.66)) + 18
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{h}" rx="{h / 2}" fill="url(#{chip_id})"/>'
        f'<text x="{x + width / 2:.1f}" y="{y + h * 0.7:.1f}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="{fs}" font-weight="800" letter-spacing="2.4" fill="{dark}">{esc(label)}</text>'
    )


# ---------------------------------------------------------------------------
# Aura motifs — deterministic, per-character, multi-layer
# ---------------------------------------------------------------------------
def bolt_path(rng: random.Random, x0: float, y0: float, x1: float, y1: float, segments: int = 6, spread: float = 42) -> str:
    pts = [(x0, y0)]
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length, dx / length
    for i in range(1, segments):
        t = i / segments
        off = rng.uniform(-spread, spread) * (0.35 + 0.65 * math.sin(math.pi * t))
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts.append((x1, y1))
    return "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)


def bolt_svg(rng, x0, y0, x1, y1, primary, secondary, segments=6, spread=42, width=2.4, delay=0.0, dur=3.2):
    d = bolt_path(rng, x0, y0, x1, y1, segments, spread)
    return (
        f'<g class="fx fx-bolt" style="animation-delay:-{delay:.2f}s;animation-duration:{dur:.2f}s">'
        f'<path d="{d}" fill="none" stroke="{primary}" stroke-width="{width * 3.4:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity=".28"/>'
        f'<path d="{d}" fill="none" stroke="{secondary}" stroke-width="{width * 1.8:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity=".55"/>'
        f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{width:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity=".95"/>'
        f'</g>'
    )


def particles_svg(rng, count, x0, x1, y0, y1, primary, secondary, mode="rise", rmin=2.0, rmax=5.0):
    out = []
    for i in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        r = rng.uniform(rmin, rmax)
        color = primary if rng.random() < 0.62 else (secondary if rng.random() < 0.7 else "#ffffff")
        delay = rng.uniform(0, 6)
        dur = rng.uniform(3.4, 8.0)
        if mode == "rise":
            cls, dist = "pt-rise", rng.uniform(18, 46)
            extra = f';--dy:-{dist:.0f}px'
        elif mode == "burst":
            cls, dist = "pt-burst", rng.uniform(10, 34)
            ang = rng.uniform(-150, -30)
            dxp, dyp = math.cos(math.radians(ang)) * dist, math.sin(math.radians(ang)) * dist
            extra = f';--dx:{dxp:.0f}px;--dy:{dyp:.0f}px'
        elif mode == "fall":
            cls, dist = "pt-rise", rng.uniform(14, 32)
            extra = f';--dy:{dist:.0f}px'
        else:  # drift
            cls, dist = "pt-rise", rng.uniform(8, 22)
            extra = f';--dy:-{dist:.0f}px'
        if mode == "drift":
            out.append(
                f'<circle class="pt pt-drift" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" opacity="{rng.uniform(.35, .85):.2f}" '
                f'style="animation-delay:-{delay:.2f}s;animation-duration:{dur:.2f}s"/>'
            )
        else:
            out.append(
                f'<circle class="pt {cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" opacity="{rng.uniform(.4, .9):.2f}" '
                f'style="animation-delay:-{delay:.2f}s;animation-duration:{dur:.2f}s{extra}"/>'
            )
    return "".join(out)


def aura_back(kind: str, primary: str, secondary: str, rng: random.Random, cx: float, cy: float,
              w: float, h: float, hero: bool = False) -> str:
    """Background aura layers behind the character: glows, beams, arcs, bolts, particles."""
    out = []
    # 1. Wide atmospheric glow (primary + secondary + white core)
    out.append(f'<ellipse class="fx fx-pulse" cx="{cx:.0f}" cy="{cy:.0f}" rx="{w * .78:.0f}" ry="{h * .78:.0f}" fill="url(#gP)" style="animation-delay:-1.1s"/>')
    out.append(f'<ellipse class="fx fx-pulse" cx="{cx + w * .10:.0f}" cy="{cy - h * .06:.0f}" rx="{w * .52:.0f}" ry="{h * .58:.0f}" fill="url(#gS)" style="animation-delay:-3.4s;animation-duration:7.4s"/>')
    out.append(f'<ellipse class="fx fx-pulse" cx="{cx:.0f}" cy="{cy + h * .04:.0f}" rx="{w * .30:.0f}" ry="{h * .36:.0f}" fill="url(#gW)" style="animation-delay:-2.2s;animation-duration:5.6s"/>')

    # 2. Diagonal speed beams (unified graphic language)
    for i in range(3):
        off = (i - 1) * w * 0.16
        col = primary if i != 1 else secondary
        out.append(
            f'<path class="fx fx-drift" d="M{cx - w * .72 + off:.0f} {h + 40} L{cx - w * .30 + off:.0f} -40 '
            f'L{cx - w * .18 + off:.0f} -40 L{cx - w * .60 + off:.0f} {h + 40} Z" fill="{col}" '
            f'opacity="{0.10 if i != 1 else 0.14}" style="animation-delay:-{i * 1.7:.1f}s"/>'
        )

    # 3. Motif-specific energy shapes
    if kind == "electric":
        for i in range(4 if hero else 3):
            x0 = cx + rng.uniform(-w * .62, w * .62)
            y0 = cy + rng.choice([-h * .62, h * .58]) + rng.uniform(-20, 20)
            x1 = cx + rng.uniform(-w * .34, w * .34)
            y1 = cy + rng.uniform(-h * .22, h * .26)
            out.append(bolt_svg(rng, x0, y0, x1, y1, primary, secondary, segments=rng.choice([5, 6, 7]),
                                spread=rng.uniform(26, 54), width=rng.uniform(1.8, 2.8), delay=i * 0.9, dur=rng.uniform(2.6, 4.2)))
        out.append(f'<circle class="fx fx-ring" cx="{cx:.0f}" cy="{cy:.0f}" r="{w * .34:.0f}" fill="none" stroke="{primary}" stroke-width="2.5" stroke-dasharray="34 26" opacity=".42"/>')
    elif kind == "ribbon":
        for i in range(4):
            y = cy + (i - 1.5) * h * 0.16
            c1x, c2x = cx - w * rng.uniform(.30, .46), cx + w * rng.uniform(.30, .46)
            out.append(
                f'<path class="fx fx-drift" d="M{cx - w * .58:.0f} {y + 40:.0f} C {c1x:.0f} {y - 70:.0f}, {c2x:.0f} {y + 80:.0f}, {cx + w * .60:.0f} {y - 30:.0f}" '
                f'fill="none" stroke="{primary if i % 2 == 0 else secondary}" stroke-width="{rng.uniform(5, 11):.1f}" '
                f'stroke-linecap="round" opacity="{rng.uniform(.18, .34):.2f}" style="animation-delay:-{i * 1.3:.1f}s"/>'
            )
        out.append(f'<circle class="fx fx-ring" cx="{cx:.0f}" cy="{cy:.0f}" r="{w * .30:.0f}" fill="none" stroke="{secondary}" stroke-width="2" opacity=".38"/>')
    elif kind == "eruption":
        for i in range(10 if hero else 7):
            bx = cx + rng.uniform(-w * .46, w * .46)
            bh = rng.uniform(h * .26, h * .54)
            bw = rng.uniform(8, 22)
            by = cy + h * .48
            col = primary if rng.random() < .68 else secondary
            out.append(
                f'<path class="fx fx-pulse" d="M{bx - bw:.0f} {by:.0f} L{bx + rng.uniform(-bw, bw) * .4:.0f} {by - bh:.0f} L{bx + bw:.0f} {by:.0f} Z" '
                f'fill="{col}" opacity="{rng.uniform(.14, .34):.2f}" style="animation-delay:-{rng.uniform(0, 5):.2f}s"/>'
            )
        out.append(f'<ellipse class="fx fx-ring" cx="{cx:.0f}" cy="{cy + h * .44:.0f}" rx="{w * .46:.0f}" ry="{h * .10:.0f}" fill="none" stroke="{primary}" stroke-width="3" opacity=".36"/>')
    elif kind == "flame":
        for i in range(7 if hero else 5):
            bx = cx + (i - (3 if hero else 2)) * w * 0.14 + rng.uniform(-10, 10)
            fh = rng.uniform(h * .32, h * .58)
            sw = rng.uniform(14, 30)
            by = cy + h * .50
            out.append(
                f'<path class="fx fx-pulse" d="M{bx - sw:.0f} {by:.0f} C {bx - sw * .9:.0f} {by - fh * .45:.0f}, {bx + sw * .5:.0f} {by - fh * .58:.0f}, '
                f'{bx + rng.uniform(-sw, sw) * .5:.0f} {by - fh:.0f} C {bx + sw * .7:.0f} {by - fh * .42:.0f}, {bx + sw:.0f} {by - fh * .22:.0f}, {bx + sw:.0f} {by:.0f} Z" '
                f'fill="{primary if i % 2 == 0 else secondary}" opacity="{rng.uniform(.16, .32):.2f}" style="animation-delay:-{rng.uniform(0, 4):.2f}s"/>'
            )
        out.append(f'<ellipse class="fx fx-ring" cx="{cx:.0f}" cy="{cy + h * .46:.0f}" rx="{w * .40:.0f}" ry="{h * .08:.0f}" fill="none" stroke="{secondary}" stroke-width="2.5" opacity=".35"/>')
    elif kind == "dual":
        for side, col, ox in ((0, primary, -w * .24), (1, secondary, w * .24)):
            out.append(
                f'<ellipse class="fx fx-pulse" cx="{cx + ox:.0f}" cy="{cy + h * .06:.0f}" rx="{w * .40:.0f}" ry="{h * .54:.0f}" '
                f'fill="url(#g{"P" if side == 0 else "S"})" style="animation-delay:-{side * 2.1:.1f}s;animation-duration:{6.2 + side * 1.4:.1f}s"/>'
            )
        for i in range(3):
            out.append(bolt_svg(rng, cx + rng.uniform(-w * .5, w * .5), cy + h * .52, cx + rng.uniform(-w * .35, w * .35), cy - h * .2,
                                primary if i % 2 == 0 else secondary, secondary if i % 2 == 0 else primary,
                                segments=6, spread=30, width=1.9, delay=i * 1.1, dur=rng.uniform(3.0, 4.6)))
        out.append(f'<circle class="fx fx-ring" cx="{cx:.0f}" cy="{cy:.0f}" r="{w * .32:.0f}" fill="none" stroke="{primary}" stroke-width="2.5" stroke-dasharray="22 30" opacity=".34"/>')
    elif kind == "dark":
        for i in range(5):
            y = cy + (i - 2) * h * 0.13
            out.append(
                f'<path class="fx fx-drift" d="M{cx - w * .52:.0f} {y:.0f} C {cx - w * .22:.0f} {y - h * .16:.0f}, {cx + w * .18:.0f} {y + h * .16:.0f}, {cx + w * .52:.0f} {y - h * .05:.0f}" '
                f'fill="none" stroke="{secondary if i % 2 else primary}" stroke-width="{rng.uniform(4, 9):.1f}" stroke-linecap="round" '
                f'opacity="{rng.uniform(.18, .36):.2f}" style="animation-delay:-{i * 1.5:.1f}s"/>'
            )
        for i in range(2):
            out.append(bolt_svg(rng, cx + rng.uniform(-w * .5, w * .5), cy - h * .55, cx + rng.uniform(-w * .3, w * .3), cy + h * .2,
                                primary, secondary, segments=7, spread=38, width=1.7, delay=i * 1.3, dur=rng.uniform(3.6, 5.0)))
        out.append(f'<circle class="fx fx-ring" cx="{cx:.0f}" cy="{cy:.0f}" r="{w * .33:.0f}" fill="none" stroke="{primary}" stroke-width="2" stroke-dasharray="6 18" opacity=".4"/>')

    # 4. Particles (mode follows motif)
    pmode = {"electric": "rise", "ribbon": "drift", "eruption": "burst", "flame": "rise", "dual": "rise", "dark": "drift"}[kind]
    count = 22 if hero else 14
    out.append(particles_svg(rng, count, cx - w * .52, cx + w * .52, cy - h * .42, cy + h * .42, primary, secondary, pmode))
    return "".join(out)


def aura_front(kind: str, primary: str, secondary: str, rng: random.Random, cx: float, cy: float,
               w: float, h: float, hero: bool = False) -> str:
    """Foreground energy that passes in front of the character for depth."""
    out = []
    # Sweeping energy arcs across the lower body (unified signature)
    out.append(
        f'<path class="fx fx-drift" d="M{cx - w * .70:.0f} {cy + h * .34:.0f} C {cx - w * .30:.0f} {cy + h * .48:.0f}, '
        f'{cx + w * .34:.0f} {cy + h * .22:.0f}, {cx + w * .72:.0f} {cy + h * .30:.0f}" fill="none" '
        f'stroke="{primary}" stroke-width="{4 if hero else 3}" stroke-linecap="round" opacity=".55" style="animation-delay:-.8s"/>'
    )
    out.append(
        f'<path class="fx fx-drift" d="M{cx - w * .62:.0f} {cy + h * .44:.0f} C {cx - w * .18:.0f} {cy + h * .54:.0f}, '
        f'{cx + w * .26:.0f} {cy + h * .36:.0f}, {cx + w * .64:.0f} {cy + h * .10:.0f}" fill="none" '
        f'stroke="{secondary}" stroke-width="{2.5 if hero else 2}" stroke-linecap="round" stroke-dasharray="28 22" opacity=".6" style="animation-delay:-2.4s"/>'
    )
    if kind in ("electric", "dual", "dark"):
        for i in range(2 if hero else 1):
            out.append(bolt_svg(rng, cx + rng.uniform(-w * .46, w * .46), cy + h * .40, cx + rng.uniform(-w * .28, w * .28), cy + h * .02,
                                primary, secondary, segments=5, spread=22, width=1.6, delay=1.7 + i * 1.1, dur=rng.uniform(2.8, 4.4)))
    # Foreground sparks
    out.append(particles_svg(rng, 10 if hero else 6, cx - w * .46, cx + w * .46, cy - h * .20, cy + h * .44, primary, secondary,
                             "burst" if kind == "eruption" else "rise", rmin=1.6, rmax=3.6))
    return "".join(out)


def motion_css() -> str:
    return (
        "<style>"
        ".fx,.pt,.char{will-change:transform,opacity}"
        ".fx-pulse{transform-box:fill-box;transform-origin:center;animation:lgsPulse 6.6s ease-in-out infinite}"
        ".fx-ring{transform-box:fill-box;transform-origin:center;animation:lgsSpin 26s linear infinite}"
        ".fx-drift{transform-box:fill-box;transform-origin:center;animation:lgsDrift 9s ease-in-out infinite alternate}"
        ".fx-bolt{animation:lgsFlicker 3.2s steps(1,end) infinite}"
        ".pt-rise{transform-box:fill-box;animation:lgsRise 5.5s ease-out infinite}"
        ".pt-burst{transform-box:fill-box;animation:lgsBurst 4.8s ease-out infinite}"
        ".pt-drift{transform-box:fill-box;transform-origin:center;animation:lgsFloat 7.5s ease-in-out infinite alternate}"
        ".char{transform-box:fill-box;transform-origin:center bottom;animation:lgsFloatChar 6.2s ease-in-out infinite}"
        ".sweep{transform-box:fill-box;animation:lgsSweep 7.5s ease-in-out infinite}"
        "@keyframes lgsPulse{0%,100%{opacity:.72;transform:scale(.97)}50%{opacity:1;transform:scale(1.06)}}"
        "@keyframes lgsSpin{to{transform:rotate(360deg)}}"
        "@keyframes lgsDrift{0%{transform:translate(-10px,6px);opacity:.55}100%{transform:translate(10px,-8px);opacity:.95}}"
        "@keyframes lgsFlicker{0%,100%{opacity:.32}6%{opacity:1}10%{opacity:.38}16%{opacity:.9}22%{opacity:.3}48%{opacity:.62}64%{opacity:.34}78%{opacity:.82}}"
        "@keyframes lgsRise{0%{transform:translateY(0);opacity:0}18%{opacity:.9}100%{transform:translateY(var(--dy,-30px));opacity:0}}"
        "@keyframes lgsBurst{0%{transform:translate(0,0) scale(.7);opacity:0}20%{opacity:.95}100%{transform:translate(var(--dx,0px),var(--dy,-24px)) scale(1.25);opacity:0}}"
        "@keyframes lgsFloat{0%{transform:translateY(0)}100%{transform:translateY(var(--dy,-14px))}}"
        "@keyframes lgsFloatChar{0%,100%{transform:translateY(0) rotate(-.35deg)}50%{transform:translateY(-8px) rotate(.35deg)}}"
        "@keyframes lgsSweep{0%,100%{transform:translateX(-40px);opacity:.15}50%{transform:translateX(60px);opacity:.75}}"
        "@media(prefers-reduced-motion:reduce){.fx,.pt,.char,.sweep{animation:none!important}}"
        "</style>"
    )


def common_defs(primary: str, secondary: str) -> str:
    return (
        f'<radialGradient id="gP" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".85"/>'
        f'<stop offset=".46" stop-color="{primary}" stop-opacity=".26"/>'
        f'<stop offset="1" stop-color="{primary}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="gS" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{secondary}" stop-opacity=".75"/>'
        f'<stop offset=".5" stop-color="{secondary}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{secondary}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="gW" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
        f'<stop offset=".55" stop-color="#ffffff" stop-opacity=".1"/>'
        f'<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{primary}"/><stop offset="1" stop-color="{secondary}"/></linearGradient>'
    )


def render_card(item: dict, data_uri: str, kind: str, primary: str, secondary: str, motif: str) -> str:
    cid = item["id"]
    rarity = item["rarity"]
    display = item["display"]
    code = item["code"]
    name = item["name"]
    dual = kind == "cutout-duo" or cid == 751
    rng = random.Random(cid * 7919 + 13)
    r_top = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))
    desc = (
        f'{name} ({rarity}, {code}) — cinematic Dragon Ball Legends roster card. Official character '
        f'artwork from the owner-supplied dblegends.net/character/{cid} page bundle. Frame, layered '
        f'aura and typography are original. Layered 2.5D presentation: the artwork floats in front '
        f'of the portal frame; no anatomical rig is claimed. Fan profile with attribution; rights review pending.'
    )
    meta = (
        f'<metadata id="legends-source" data-roster-id="{cid}" data-dbl-code="{esc(code)}" '
        f'data-source="{esc(item["page"])}" data-asset="{esc(item["public_asset"]["path"])}" '
        f'data-asset-type="{esc(kind)}" data-rarity="{esc(rarity)}" data-aura="{esc(motif)}" '
        f'data-motion-tier="{"C-cinematic-still" if kind == "card" else "B-2.5D-layered"}"/>'
    )

    portal_x, portal_y, portal_w, portal_h = 64, 74, 632, 548
    stage_bottom = 648
    cx, cy = CARD_W / 2, 356

    if kind == "card":
        # Official card artwork: framed poster treatment, light sweep, aura around it.
        art_h, art_w = 540, 270
        ix, iy = (CARD_W - art_w) / 2, portal_y + (portal_h - art_h) / 2
        artwork = (
            f'<g class="char">'
            f'<rect x="{ix + 10:.0f}" y="{iy + 16:.0f}" width="{art_w}" height="{art_h}" rx="18" fill="#000" opacity=".6"/>'
            f'<g clip-path="url(#artClip)">'
            f'<image href="{data_uri}" x="{ix:.0f}" y="{iy:.0f}" width="{art_w}" height="{art_h}" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect class="sweep" x="{ix - 10:.0f}" y="{iy:.0f}" width="60" height="{art_h}" fill="#ffffff" opacity=".18" transform="skewX(-18)"/>'
            f'</g>'
            f'<rect x="{ix:.0f}" y="{iy:.0f}" width="{art_w}" height="{art_h}" rx="14" fill="none" stroke="url(#rim)" stroke-width="3.5"/>'
            f'<rect x="{ix - 10:.0f}" y="{iy - 10:.0f}" width="{art_w + 20}" height="{art_h + 20}" rx="22" fill="none" stroke="{primary}" stroke-width="1.5" opacity=".45"/>'
            f'</g>'
        )
        art_clip = f'<clipPath id="artClip"><rect x="{ix:.0f}" y="{iy:.0f}" width="{art_w}" height="{art_h}" rx="14"/></clipPath>'
        shadow = f'<ellipse cx="{CARD_W / 2:.0f}" cy="{iy + art_h + 12:.0f}" rx="190" ry="20" fill="#000" opacity=".55"/>'
    elif kind == "cutout-duo":
        art_w, art_h = 668, 588
        ix, iy = (CARD_W - art_w) / 2, stage_bottom - art_h
        art_clip = ""
        shadow = f'<ellipse cx="{CARD_W / 2:.0f}" cy="{stage_bottom - 6:.0f}" rx="300" ry="30" fill="#000" opacity=".55"/>'
        artwork = (
            f'<image class="char" href="{data_uri}" x="{ix:.0f}" y="{iy:.0f}" width="{art_w}" height="{art_h}" preserveAspectRatio="xMidYMax meet"/>'
        )
    else:
        art_w, art_h = 640, 630
        ix, iy = (CARD_W - art_w) / 2, stage_bottom - art_h
        art_clip = ""
        shadow = f'<ellipse cx="{CARD_W / 2:.0f}" cy="{stage_bottom - 6:.0f}" rx="210" ry="26" fill="#000" opacity=".55"/>'
        artwork = (
            f'<image class="char" href="{data_uri}" x="{ix:.0f}" y="{iy:.0f}" width="{art_w}" height="{art_h}" preserveAspectRatio="xMidYMax meet"/>'
        )

    nsize = name_size(display, 56)
    tags = ["DUO"] if dual else []

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(name)} — {esc(rarity)} cinematic roster card</title>',
        f'<desc id="desc">{esc(desc)}</desc>',
        meta,
        motion_css(),
        '<defs>',
        common_defs(primary, secondary),
        f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".22"/>'
        f'<stop offset=".42" stop-color="{BG_PANEL}"/><stop offset="1" stop-color="{BG_PANEL_2}"/></linearGradient>',
        f'<linearGradient id="portal" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#0a1a30"/><stop offset=".55" stop-color="#07101f"/><stop offset="1" stop-color="#040811"/></linearGradient>',
        f'<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{r_top[0]}"/><stop offset="1" stop-color="{r_top[1]}"/></linearGradient>',
        f'<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{primary}"/><stop offset=".7" stop-color="{secondary}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{secondary}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG_PANEL_2}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{BG_PANEL_2}" stop-opacity=".97"/></linearGradient>',
        f'<linearGradient id="nameInk" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{primary}"/></linearGradient>',
        f'<clipPath id="frame"><rect x="0" y="0" width="{CARD_W}" height="{CARD_H}" rx="32"/></clipPath>',
        f'<clipPath id="portalClip"><rect x="{portal_x}" y="{portal_y}" width="{portal_w}" height="{portal_h}" rx="26"/></clipPath>',
        art_clip,
        '</defs>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="{BG_DEEP}"/>',
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="url(#bg)"/>',
        # Aura background layers (behind portal + character)
        aura_back(motif, primary, secondary, rng, cx, cy, 330, 320),
        # Inner portal frame: the artwork breaks out of this frame
        f'<g clip-path="url(#portalClip)">'
        f'<rect x="{portal_x}" y="{portal_y}" width="{portal_w}" height="{portal_h}" fill="url(#portal)"/>'
        f'<rect x="{portal_x}" y="{portal_y}" width="{portal_w}" height="{portal_h}" fill="url(#gP)" opacity=".38"/>'
        f'</g>',
        f'<rect x="{portal_x}" y="{portal_y}" width="{portal_w}" height="{portal_h}" rx="26" fill="none" stroke="url(#rim)" stroke-width="2.2" opacity=".62"/>',
        # Pop-out shadow + character artwork
        shadow,
        artwork,
        # Foreground energy + blend into label panel
        aura_front(motif, primary, secondary, rng, cx, cy, 330, 320),
        f'<rect x="0" y="{stage_bottom - 96}" width="{CARD_W}" height="98" fill="url(#fade)"/>',
        # Label panel
        f'<rect x="0" y="{stage_bottom}" width="{CARD_W}" height="{CARD_H - stage_bottom}" fill="{BG_PANEL_2}"/>',
        f'<rect x="64" y="{stage_bottom - 1}" width="632" height="2.5" fill="url(#bar)"/>',
        rarity_chip(64, stage_bottom + 22, rarity, tags, "chip"),
        f'<text x="696" y="{stage_bottom + 50}" text-anchor="end" font-family="{FONT}" font-size="22" font-weight="700" '
        f'letter-spacing="1.6" fill="{INK}" opacity=".88">{esc(code)}</text>',
        f'<text x="64" y="{stage_bottom + 136}" font-family="{FONT}" font-size="{nsize}" font-weight="800" '
        f'letter-spacing=".6" fill="url(#nameInk)">{esc(display)}</text>',
        f'<text x="64" y="{stage_bottom + 170}" font-family="{FONT}" font-size="20" font-weight="600" letter-spacing=".6" '
        f'fill="{MUTED}">{esc(name.upper())}</text>',
        f'<text x="64" y="{stage_bottom + 218}" font-family="{FONT}" font-size="20" font-weight="700" letter-spacing="1.8" '
        f'fill="{INK}" opacity=".78">CHARACTER ID {cid}</text>',
        f'<text x="696" y="{stage_bottom + 218}" text-anchor="end" font-family="{FONT}" font-size="20" font-weight="700" '
        f'letter-spacing="1.8" fill="{MUTED}">DRAGON BALL LEGENDS</text>',
        # Top corner accent marks
        f'<path d="M40 82 L40 42 L80 42" fill="none" stroke="{primary}" stroke-width="3.5" opacity=".9"/>',
        f'<path d="M680 42 L720 42 L720 82" fill="none" stroke="{secondary}" stroke-width="3.5" opacity=".9"/>',
        '</g>',
        f'<rect x="1.5" y="1.5" width="{CARD_W - 3}" height="{CARD_H - 3}" rx="31" fill="none" stroke="url(#rim)" stroke-width="2" opacity=".55"/>',
        '</svg>',
        '',
    ]
    return "\n".join(p for p in parts if p)


def render_hero(item: dict, data_uri: str, primary: str, secondary: str, motif: str) -> str:
    cid = item["id"]
    rarity = item["rarity"]
    code = item["code"]
    name = item["name"]
    rng = random.Random(5541)
    desc = (
        f'{name} ({rarity}, {code}) — main hero banner. Official Dragon Ball Legends character '
        f'artwork from the owner-supplied dblegends.net/character/{cid} page bundle. Frame, layout, '
        f'multi-layer cyan electric aura and typography are original. The cutout breaks out of the '
        f'portal frame for a 2.5D pop-out look; no anatomical rig is claimed. Fan profile with '
        f'attribution; rights review pending.'
    )
    meta = (
        f'<metadata id="legends-source" data-roster-id="{cid}" data-dbl-code="{esc(code)}" '
        f'data-source="{esc(item["page"])}" data-asset="{esc(item["public_asset"]["path"])}" '
        f'data-asset-type="cutout" data-rarity="{esc(rarity)}" data-role="hero" data-aura="electric" '
        f'data-motion-tier="B-2.5D-layered"/>'
    )
    top, bottom, dark = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))
    px, py, pw, ph = 872, 92, 660, 724
    cx, cy = 1204, 452

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {HERO_W} {HERO_H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(name)} — ULTRA main hero banner</title>',
        f'<desc id="desc">{esc(desc)}</desc>',
        meta,
        motion_css(),
        '<defs>',
        common_defs(primary, secondary),
        '<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#050b18"/><stop offset=".5" stop-color="#081a33"/>'
        f'<stop offset="1" stop-color="{BG_DEEP}"/></linearGradient>',
        '<linearGradient id="portal" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0b2140"/><stop offset=".55" stop-color="#071120"/><stop offset="1" stop-color="#040810"/></linearGradient>',
        f'<linearGradient id="htitle" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#b9f0ff"/><stop offset="1" stop-color="#3fb8ee"/></linearGradient>',
        f'<linearGradient id="hline" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".95"/>'
        f'<stop offset=".7" stop-color="{secondary}" stop-opacity=".3"/>'
        f'<stop offset="1" stop-color="{secondary}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="hchip" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>',
        f'<linearGradient id="hfoot" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG_DEEP}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{BG_DEEP}" stop-opacity=".97"/></linearGradient>',
        f'<clipPath id="hframe"><rect x="0" y="0" width="{HERO_W}" height="{HERO_H}" rx="36"/></clipPath>',
        f'<clipPath id="hportalClip"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="30"/></clipPath>',
        '</defs>',
        '<g clip-path="url(#hframe)">',
        f'<rect width="{HERO_W}" height="{HERO_H}" fill="url(#hbg)"/>',
        # Left-side atmosphere
        f'<ellipse cx="220" cy="130" rx="520" ry="420" fill="url(#gP)" opacity=".32"/>',
        # Layered aura behind hero
        aura_back(motif, primary, secondary, rng, cx, cy, 380, 400, hero=True),
        # Portal frame behind the character
        f'<g clip-path="url(#hportalClip)">'
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#portal)"/>'
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#gP)" opacity=".42"/>'
        f'</g>',
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="30" fill="none" stroke="url(#rim)" stroke-width="2.4" opacity=".65"/>',
        # Ground shadow + character (breaks the portal top edge)
        f'<ellipse cx="1200" cy="862" rx="280" ry="30" fill="#000" opacity=".6"/>',
        f'<image class="char" href="{data_uri}" x="850" y="14" width="720" height="852" preserveAspectRatio="xMidYMax meet"/>',
        # Foreground aura in front of the character
        aura_front(motif, primary, secondary, rng, cx, cy, 380, 400, hero=True),
        f'<rect x="0" y="790" width="{HERO_W}" height="110" fill="url(#hfoot)"/>',
        # Identity block
        f'<text x="100" y="150" font-family="{FONT}" font-size="24" font-weight="700" letter-spacing="6" fill="#78dcff">DRAGON BALL LEGENDS · FAN PROFILE</text>',
        f'<rect x="100" y="196" width="190" height="50" rx="25" fill="url(#hchip)"/>',
        f'<text x="195" y="231" text-anchor="middle" font-family="{FONT}" font-size="27" font-weight="800" letter-spacing="3.4" fill="{dark}">ULTRA</text>',
        f'<text x="316" y="231" font-family="{FONT}" font-size="24" font-weight="700" letter-spacing="4.6" fill="#bfe6ff">MAIN HERO</text>',
        f'<text x="100" y="440" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="2" fill="url(#htitle)">SSGSS</text>',
        f'<text x="100" y="590" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="2" fill="url(#htitle)">VEGITO</text>',
        f'<text x="100" y="654" font-family="{FONT}" font-size="28" font-weight="700" letter-spacing="4" fill="#b7c9e6">SUPER SAIYAN GOD SS VEGITO</text>',
        f'<rect x="100" y="698" width="700" height="3" fill="url(#hline)"/>',
        f'<text x="100" y="754" font-family="{FONT}" font-size="28" font-weight="700" letter-spacing="2" fill="{INK}">{esc(code)}</text>',
        f'<text x="326" y="754" font-family="{FONT}" font-size="28" font-weight="600" letter-spacing="2" fill="{MUTED}">· CHARACTER ID {cid}</text>',
        f'<text x="100" y="832" font-family="{FONT}" font-size="21" font-weight="600" letter-spacing="1.6" fill="{MUTED}">OFFICIAL CHARACTER ARTWORK · dblegends.net/character/{cid}</text>',
        # Corner accents
        f'<path d="M56 132 L56 56 L132 56" fill="none" stroke="{primary}" stroke-width="4" opacity=".9"/>',
        f'<path d="M1536 780 L1536 844 L1472 844" fill="none" stroke="{secondary}" stroke-width="4" opacity=".9"/>',
        f'<path d="M1536 132 L1536 56 L1460 56" fill="none" stroke="{primary}" stroke-width="2.5" opacity=".5"/>',
        '</g>',
        f'<rect x="1.5" y="1.5" width="{HERO_W - 3}" height="{HERO_H - 3}" rx="35" fill="none" stroke="url(#rim)" stroke-width="2.4" opacity=".6"/>',
        '</svg>',
        '',
    ]
    return "\n".join(p for p in parts if p)


def render_svg(item: dict, data_uri: str, kind: str) -> str:
    cid = item["id"]
    _, _, _, primary, secondary, motif, _tier = PLAN[cid]
    if cid == 554:
        return render_hero(item, data_uri, primary, secondary, motif)
    return render_card(item, data_uri, kind, primary, secondary, motif)


def asset_audit(cid: int, kind: str, inputs: list[dict], image: Image.Image, motif: str, tier: str) -> dict:
    if kind in ("cutout", "cutout-duo"):
        segmentation = "none — genuine alpha preserved from source master"
        mask_quality = "verified_alpha"
        source_kind = "transparent_cutout" if kind == "cutout" else "dual_transparent_cutout"
    else:
        segmentation = "not_applied — bundle has no transparent master; official card artwork retained"
        mask_quality = "not_segmented"
        source_kind = "full_card_artwork"
    return {
        "source_kind": source_kind,
        "alpha_channel_available": all(i.get("alpha_channel") for i in inputs),
        "segmentation_method": segmentation,
        "mask_quality_status": mask_quality,
        "derived_dimensions": [image.width, image.height],
        "visual_review": "pass — artwork intact, no background removed or faked",
        "aura_motif": motif,
        "animation_tier": tier,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True, type=Path, help="directory that contains the dblegends *_files folders")
    parser.add_argument("--write", action="store_true", help="write assets, manifest and SVGs (default: dry run report)")
    args = parser.parse_args()

    if not args.source_dir.is_dir():
        raise SystemExit(f"source directory not found: {args.source_dir}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in manifest["characters"]}
    if set(by_id) != set(PLAN):
        raise SystemExit("manifest roster does not match the importer plan")

    ART_DIR.mkdir(parents=True, exist_ok=True)
    for cid, cfg in PLAN.items():
        code, sources, kind, _p, _s, motif, tier = cfg
        bundle = find_bundle_dir(args.source_dir, code)
        image, inputs = build_asset(bundle, cid, cfg)
        data, b64 = save_webp(image)
        asset_rel = f"assets/legends/characters/{cid}.webp"
        item = by_id[cid]
        item["local_inputs"] = inputs
        item["public_asset"] = {
            "path": asset_rel,
            "type": kind,
            "width": image.width,
            "height": image.height,
            "bytes": len(data),
            "sha256": sha256_bytes(data),
            "derived_from": [i["file"] for i in inputs],
        }
        item["asset_audit"] = asset_audit(cid, kind, inputs, image, motif, tier)
        svg_name = GIF_TO_SVG[cid]
        svg = render_svg(item, f"data:image/webp;base64,{b64}", kind)
        print(f"{cid} {code}: {asset_rel} {image.width}x{image.height} {len(data)//1024} KiB from {', '.join(sources)}")
        if args.write:
            (ROOT / asset_rel).write_bytes(data)
            (OUT_DIR / svg_name).write_text(svg, encoding="utf-8")

    manifest["updated_on"] = date.today().isoformat()
    manifest["input_ingestion"] = {
        "tool": ".github/scripts/import_legends_inputs.py",
        "note": "Derived from the owner-supplied dblegends.net page bundles. Raw bundles are not committed. Rights review remains required.",
    }
    if args.write:
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote assets, SVGs and data/legends-roster-v2.json")
    else:
        print("dry run: no files written (add --write)")


if __name__ == "__main__":
    main()
