#!/usr/bin/env python3
"""Offline importer for the nine official Dragon Ball Legends source bundles.

The owner downloads the character pages from https://dblegends.net/character/<id>
and keeps the matching ``*_files`` folders locally. The raw bundles are large and
contain unrelated site assets, so they are never committed. This script reads
them from a local directory, derives one compact WebP per unit, records the
source file names and SHA-256 hashes in ``data/legends-roster-v2.json`` and
rebuilds the roster SVGs in ``assets/legends/`` from that artwork.

Design system (v3 — "Cinematic Character Gallery"):
  * SSGSS Vegito (554) renders as a wide hero banner: identity block on the
    left, large character artwork on the right, cyan/blue energy identity.
  * The eight supporting units render as tall collectible cards (760 x 900)
    with one shared grid, per-character accent colors, large artwork and an
    always-readable label panel (rarity chip, DBL code, name, ID).
  * Cutouts use ``contain`` inside a shared art stage so no character is
    stretched or cropped. Official HopeCard artwork keeps its native 1:2
    proportion inside an inset framed panel. The 735 duo is composed wide so
    both fighters stay visible.
  * No filters, no blur, no animation: the README is a static showcase. The
    companion player (player/legends.html) adds aura motion on top.

Rights status is NOT changed by this tool. Every unit stays
``blocked_pending_rights_review`` until real permission evidence is recorded.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
from datetime import date
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "legends-roster-v2.json"
OUT_DIR = ROOT / "assets" / "legends"
ART_DIR = OUT_DIR / "characters"

# id -> (DBL code, sources, asset_kind, aura primary, aura secondary)
# asset_kind: "cutout" keeps transparent artwork, "cutout-duo" composes two
# transparent masters side by side, "card" keeps the official HopeCard
# composition (used where the bundle has no transparent master).
PLAN = {
    554: ("DBL61-01U", ["0554_VegitoSSGSS_554_Character.png"], "cutout", "#35d6ff", "#6f7bff"),
    508: ("DBL54-05U", ["0508_GogetaSSGSS_508_Character.png"], "cutout", "#4fb4ff", "#b9e8ff"),
    495: ("DBL51-03U", ["0495_BrolySS1_495_Character.png"], "cutout", "#b8ff45", "#8a6bff"),
    735: ("DBL97-01U", ["0735_GokuSS3_735_Chara1_KuwaDesigns.png", "0735_GokuSS3_735_Chara2_KuwaDesigns.png"],
          "cutout-duo", "#ffd24a", "#58c8ff"),
    680: ("DBL85-01U", ["0680_GokuSS1_680__by_KuwaDesigns.png"], "cutout", "#ffc247", "#ff7a3c"),
    730: ("DBL95-02L", ["0730_BrolyB_730_HopeCard.png"], "card", "#86ff6e", "#e6d9ff"),
    751: ("DBL101-01L", ["0751_GokuSS4_751_HopeCard.webp"], "card", "#ff5d5d", "#ffd24a"),
    726: ("DBL94-04L", ["0726_GokuBlackXV2_726_HopeCard.png"], "card", "#ff5fc8", "#9b5cff"),
    717: ("DBL92-01L", ["0717_VegitoSV_717_Chara_00.png"], "cutout", "#ffd24a", "#3fc6ff"),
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

# Derived asset resolution. The hero is shown at ~880 px wide in the README and
# supporting cards at ~420 px, so these edges keep the artwork crisp on 2x
# displays without a heavy payload.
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
MUTED = "#93a8c8"
RARITY_STYLE = {
    "ULTRA": ("#ffe082", "#ff9d2f", "#1a1206"),
    "LEGEND": ("#ff8a8a", "#ff5d4d", "#1a0806"),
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
        inputs.append({
            "file": name,
            "sha256": sha256_bytes(raw),
            "bytes": len(raw),
            "width": img.width,
            "height": img.height,
        })
        loaded.append(img)

    edge = HERO_EDGE if cid == 554 else SUPPORT_EDGE
    if kind == "cutout":
        out = fit(crop_alpha(loaded[0]), edge, edge)
    elif kind == "cutout-duo":
        # Two transparent masters composed wide so both fighters stay readable.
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


def name_size(text: str) -> int:
    n = len(text)
    if n <= 10:
        return 54
    if n <= 14:
        return 46
    if n <= 18:
        return 40
    if n <= 24:
        return 36
    return 31


def rarity_chip(x: float, y: float, rarity: str, tags: list[str], chip_id: str) -> str:
    """Gradient rarity pill with optional extra tags (e.g. DUO)."""
    top, bottom, dark = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))
    label = rarity + "".join(f"  ·  {t}" for t in tags)
    width = 34 + round(len(label) * 13.2) + 18
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="38" rx="19" fill="url(#{chip_id})"/>'
        f'<text x="{x + width / 2:.1f}" y="{y + 26}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="20" font-weight="800" letter-spacing="2.4" fill="{dark}">{esc(label)}</text>'
    )


def render_card(item: dict, data_uri: str, kind: str, primary: str, secondary: str) -> str:
    cid = item["id"]
    rarity = item["rarity"]
    display = item["display"]
    code = item["code"]
    name = item["name"]
    dual = kind == "cutout-duo" or cid == 751
    r_top = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))
    desc = (
        f'{name} ({rarity}, {code}) — official Dragon Ball Legends character artwork from the '
        f'owner-supplied dblegends.net/character/{cid} page bundle. Fan profile with attribution; '
        f'frame, layout and accent are original. Rights review pending.'
    )
    meta = (
        f'<metadata id="legends-source" data-roster-id="{cid}" data-dbl-code="{esc(code)}" '
        f'data-source="{esc(item["page"])}" data-asset="{esc(item["public_asset"]["path"])}" '
        f'data-asset-type="{esc(kind)}" data-rarity="{esc(rarity)}"/>'
    )

    # Art stage: shared box so every unit has the same perceived character scale.
    stage_top, stage_bottom = 34, 636
    stage_h = stage_bottom - stage_top

    if kind == "card":
        art_h = 560
        art_w = round(art_h / 2)
        ix, iy = (CARD_W - art_w) / 2, stage_bottom - art_h
        artwork = (
            f'<rect x="{ix + 6}" y="{iy + 12}" width="{art_w}" height="{art_h}" rx="20" fill="#000" opacity=".55"/>'
            f'<g clip-path="url(#art-clip)">'
            f'<rect x="{ix}" y="{iy}" width="{art_w}" height="{art_h}" fill="#0a1120"/>'
            f'<image href="{data_uri}" x="{ix}" y="{iy}" width="{art_w}" height="{art_h}" preserveAspectRatio="xMidYMid meet"/>'
            f'</g>'
            f'<rect x="{ix}" y="{iy}" width="{art_w}" height="{art_h}" rx="20" fill="none" stroke="url(#rim)" stroke-width="3"/>'
            f'<rect x="{ix - 8}" y="{iy - 8}" width="{art_w + 16}" height="{art_h + 16}" rx="26" fill="none" stroke="{primary}" stroke-width="1.5" opacity=".35"/>'
        )
    elif kind == "cutout-duo":
        art_w, art_h = 640, 520
        ix, iy = (CARD_W - art_w) / 2, stage_bottom - art_h
        artwork = (
            f'<image href="{data_uri}" x="{ix}" y="{iy}" width="{art_w}" height="{art_h}" '
            f'preserveAspectRatio="xMidYMax meet"/>'
        )
    else:
        art_w, art_h = 600, 580
        ix, iy = (CARD_W - art_w) / 2, stage_bottom - art_h
        artwork = (
            f'<image href="{data_uri}" x="{ix}" y="{iy}" width="{art_w}" height="{art_h}" '
            f'preserveAspectRatio="xMidYMax meet"/>'
        )

    nsize = name_size(display)
    tags = ["DUO"] if dual else []
    hero_glow_cx = CARD_W / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(name)} — {esc(rarity)} roster card</title>',
        f'<desc id="desc">{esc(desc)}</desc>',
        meta,
        '<defs>',
        f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".16"/>'
        f'<stop offset=".38" stop-color="{BG_PANEL}"/><stop offset="1" stop-color="{BG_PANEL_2}"/></linearGradient>',
        f'<radialGradient id="glow" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".42"/>'
        f'<stop offset=".55" stop-color="{primary}" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="{primary}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{primary}"/><stop offset="1" stop-color="{secondary}"/></linearGradient>',
        f'<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{primary}"/><stop offset="1" stop-color="{secondary}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{BG_PANEL}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{BG_PANEL}" stop-opacity=".96"/></linearGradient>',
        f'<linearGradient id="chip" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{r_top[0]}"/><stop offset="1" stop-color="{r_top[1]}"/></linearGradient>',
        f'<clipPath id="frame"><rect x="0" y="0" width="{CARD_W}" height="{CARD_H}" rx="30"/></clipPath>',
        '<clipPath id="art-clip"><rect x="' + f'{(CARD_W - 280) / 2:.0f}" y="{stage_bottom - 560}" width="280" height="560" rx="20"/></clipPath>',
        '</defs>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="{BG_DEEP}"/>',
        f'<rect width="{CARD_W}" height="{CARD_H}" fill="url(#bg)"/>',
        # Stage glow behind the artwork
        f'<ellipse cx="{hero_glow_cx:.0f}" cy="350" rx="330" ry="310" fill="url(#glow)"/>',
        # Faint diagonal energy streak (accent, restrained)
        f'<path d="M-40 250 L800 40 L800 120 L-40 330 Z" fill="{primary}" opacity=".05"/>',
        f'<path d="M-40 470 L800 300 L800 338 L-40 508 Z" fill="{secondary}" opacity=".05"/>',
        # Artwork
        artwork,
        # Blend the bottom of the art stage into the label panel
        f'<rect x="0" y="{stage_bottom - 70}" width="{CARD_W}" height="80" fill="url(#fade)"/>',
        # Label panel
        f'<rect x="0" y="{stage_bottom}" width="{CARD_W}" height="{CARD_H - stage_bottom}" fill="{BG_PANEL_2}"/>',
        f'<rect x="44" y="{stage_bottom - 1}" width="672" height="2" fill="url(#bar)" opacity=".9"/>',
        rarity_chip(44, 668, rarity, tags, "chip"),
        f'<text x="716" y="697" text-anchor="end" font-family="{FONT}" font-size="22" font-weight="700" '
        f'letter-spacing="1.6" fill="{INK}" opacity=".82">{esc(code)}</text>',
        f'<text x="44" y="786" font-family="{FONT}" font-size="{nsize}" font-weight="800" '
        f'letter-spacing="1" fill="{INK}">{esc(display)}</text>',
        f'<text x="44" y="836" font-family="{FONT}" font-size="21" font-weight="600" letter-spacing="1.8" '
        f'fill="{MUTED}">CHARACTER ID {cid}</text>',
        f'<text x="716" y="836" text-anchor="end" font-family="{FONT}" font-size="21" font-weight="600" '
        f'letter-spacing="1.8" fill="{MUTED}">DRAGON BALL LEGENDS</text>',
        # Corner accent marks (top corners only; the label panel stays clean)
        f'<path d="M40 78 L40 44 L74 44" fill="none" stroke="{primary}" stroke-width="3" opacity=".8"/>',
        f'<path d="M686 44 L720 44 L720 78" fill="none" stroke="{secondary}" stroke-width="3" opacity=".8"/>',
        '</g>',
        f'<rect x="1.5" y="1.5" width="{CARD_W - 3}" height="{CARD_H - 3}" rx="29" fill="none" stroke="{LINE}" stroke-width="3"/>',
        '</svg>',
        '',
    ]
    return "\n".join(p for p in parts if p)


def render_hero(item: dict, data_uri: str, primary: str, secondary: str) -> str:
    cid = item["id"]
    rarity = item["rarity"]
    code = item["code"]
    name = item["name"]
    desc = (
        f'{name} ({rarity}, {code}) — main hero banner. Official Dragon Ball Legends character '
        f'artwork from the owner-supplied dblegends.net/character/{cid} page bundle. Frame, layout, '
        f'cyan energy and typography are original. Fan profile with attribution; rights review pending.'
    )
    meta = (
        f'<metadata id="legends-source" data-roster-id="{cid}" data-dbl-code="{esc(code)}" '
        f'data-source="{esc(item["page"])}" data-asset="{esc(item["public_asset"]["path"])}" '
        f'data-asset-type="cutout" data-rarity="{esc(rarity)}" data-role="hero"/>'
    )
    top, bottom, dark = RARITY_STYLE.get(rarity, ("#cbd5e1", "#94a3b8", "#0b1220"))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {HERO_W} {HERO_H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{esc(name)} — ULTRA main hero banner</title>',
        f'<desc id="desc">{esc(desc)}</desc>',
        meta,
        '<defs>',
        '<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#050b18"/><stop offset=".52" stop-color="#081a33"/>'
        f'<stop offset="1" stop-color="{BG_DEEP}"/></linearGradient>',
        f'<radialGradient id="hglow" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".55"/>'
        f'<stop offset=".5" stop-color="{primary}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{primary}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="hglow2" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{secondary}" stop-opacity=".4"/>'
        f'<stop offset="1" stop-color="{secondary}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="hrim" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{primary}"/><stop offset="1" stop-color="{secondary}"/></linearGradient>',
        f'<linearGradient id="htitle" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#9fe6ff"/></linearGradient>',
        f'<linearGradient id="hline" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".95"/>'
        f'<stop offset=".7" stop-color="{secondary}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{secondary}" stop-opacity="0"/></linearGradient>',
        f'<linearGradient id="hchip" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>',
        '<clipPath id="hframe"><rect x="0" y="0" width="1600" height="900" rx="34"/></clipPath>',
        '</defs>',
        '<g clip-path="url(#hframe)">',
        f'<rect width="1600" height="900" fill="url(#hbg)"/>',
        # Energy atmosphere behind the hero (restrained diagonal beams + orbs)
        f'<ellipse cx="1190" cy="470" rx="560" ry="520" fill="url(#hglow)"/>',
        f'<ellipse cx="1010" cy="760" rx="430" ry="360" fill="url(#hglow2)"/>',
        f'<path d="M760 -40 L1030 -40 L520 940 L250 940 Z" fill="{primary}" opacity=".055"/>',
        f'<path d="M1060 -40 L1110 -40 L640 940 L590 940 Z" fill="{secondary}" opacity=".07"/>',
        f'<path d="M1350 -40 L1400 -40 L940 940 L890 940 Z" fill="{primary}" opacity=".05"/>',
        # Arc energy strokes
        f'<path d="M930 690 C 1010 540, 1120 440, 1330 380" fill="none" stroke="{primary}" stroke-width="3" opacity=".55"/>',
        f'<path d="M900 780 C 1040 730, 1210 720, 1470 640" fill="none" stroke="{secondary}" stroke-width="2.5" stroke-dasharray="26 20" opacity=".6"/>',
        f'<path d="M960 250 C 1060 150, 1230 100, 1420 96" fill="none" stroke="{primary}" stroke-width="2" opacity=".35"/>',
        # Energy sparks
        f'<circle cx="975" cy="330" r="5" fill="{primary}" opacity=".9"/>',
        f'<circle cx="1420" cy="300" r="4" fill="#ffffff" opacity=".8"/>',
        f'<circle cx="900" cy="560" r="4" fill="{secondary}" opacity=".9"/>',
        f'<circle cx="1490" cy="540" r="3" fill="{primary}" opacity=".8"/>',
        # Hero artwork: large, bottom-anchored, contained
        f'<ellipse cx="1175" cy="884" rx="330" ry="34" fill="#000" opacity=".55"/>',
        f'<image href="{data_uri}" x="975" y="52" width="400" height="836" preserveAspectRatio="xMidYMax meet"/>',
        # Foreground sweep so the artwork does not float
        f'<rect x="0" y="770" width="1600" height="130" fill="url(#hfoot)" opacity=".9"/>',
        # Identity block
        f'<text x="96" y="148" font-family="{FONT}" font-size="24" font-weight="700" letter-spacing="6" fill="#78dcff">DRAGON BALL LEGENDS · FAN PROFILE</text>',
        f'<rect x="96" y="196" width="188" height="50" rx="25" fill="url(#hchip)"/>',
        f'<text x="190" y="231" text-anchor="middle" font-family="{FONT}" font-size="27" font-weight="800" letter-spacing="3.4" fill="{dark}">ULTRA</text>',
        f'<text x="310" y="231" font-family="{FONT}" font-size="24" font-weight="700" letter-spacing="4.6" fill="#bfe6ff">MAIN HERO</text>',
        f'<text x="96" y="438" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="2" fill="url(#htitle)">SSGSS</text>',
        f'<text x="96" y="588" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="2" fill="url(#htitle)">VEGITO</text>',
        f'<text x="96" y="650" font-family="{FONT}" font-size="28" font-weight="700" letter-spacing="4" fill="#b7c9e6">SUPER SAIYAN GOD SS VEGITO</text>',
        f'<rect x="96" y="692" width="760" height="3" fill="url(#hline)"/>',
        f'<text x="96" y="748" font-family="{FONT}" font-size="26" font-weight="700" letter-spacing="2" fill="{INK}">{esc(code)}</text>',
        f'<text x="292" y="748" font-family="{FONT}" font-size="26" font-weight="600" letter-spacing="2" fill="{MUTED}">· CHARACTER ID {cid}</text>',
        f'<text x="96" y="828" font-family="{FONT}" font-size="21" font-weight="600" letter-spacing="1.8" fill="{MUTED}">OFFICIAL CHARACTER ARTWORK · dblegends.net/character/{cid}</text>',
        # Corner accents
        f'<path d="M60 128 L60 60 L128 60" fill="none" stroke="{primary}" stroke-width="4" opacity=".85"/>',
        f'<path d="M1532 772 L1540 840 L1472 840" fill="none" stroke="{secondary}" stroke-width="4" opacity=".85"/>',
        f'<path d="M1532 128 L1540 60 L1472 60" fill="none" stroke="{primary}" stroke-width="2.5" opacity=".45"/>',
        '</g>',
        f'<rect x="0" y="0" width="1600" height="900" rx="34" fill="none" stroke="url(#hrim)" stroke-width="2" opacity=".55"/>',
        '</svg>',
        '',
    ]
    # foot gradient must live in defs; build it explicitly in order
    foot = f'<linearGradient id="hfoot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG_DEEP}" stop-opacity="0"/><stop offset="1" stop-color="{BG_DEEP}" stop-opacity=".96"/></linearGradient>'
    out = []
    for part in parts:
        if part == '<defs>':
            out.append(part)
            out.append(f' {foot}')
        else:
            out.append(part)
    return "\n".join(p for p in out if p)


def render_svg(item: dict, data_uri: str, kind: str) -> str:
    cid = item["id"]
    _, _, _, primary, secondary = PLAN[cid]
    if cid == 554:
        return render_hero(item, data_uri, primary, secondary)
    return render_card(item, data_uri, kind, primary, secondary)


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
        code, sources, kind, *_ = cfg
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
