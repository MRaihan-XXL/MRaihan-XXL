#!/usr/bin/env python3
"""Build the nine Legends roster cards from one design system.

One template, one typography scale, one frame language. Each unit gets its own
accent palette, aura motif and motion profile. Character artwork from the
owner-supplied dblegends.net page bundles keeps its source alpha.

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

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/legends"
CHAR_DIR = ASSETS / "characters"
OUT_JSON = ROOT / "generated/legends-cards.json"

DISPLAY = "'Arial Narrow','Roboto Condensed','Helvetica Neue',Impact,sans-serif"
MONO = "ui-monospace,'Cascadia Mono','Segoe UI Mono',Consolas,'Courier New',monospace"

UNITS = [
    dict(id=508, slug="508-gogeta", display="SSGSS GOGETA", name="Super Saiyan God SS Gogeta",
         code="DBL54-05U", rarity="ULTRA", role="SUPPORT", aura="ribbon",
         accent="#4fb4ff", accent2="#b9e8ff", tier="B-2.5D-layered",
         art="Transparent character cutout (source alpha preserved)", treatment="alpha cutout", h=672),
    dict(id=495, slug="495-lss-broly", display="LSS BROLY", name="Legendary Super Saiyan Broly",
         code="DBL51-03U", rarity="ULTRA", role="SUPPORT", aura="eruption",
         accent="#b8ff45", accent2="#8a6bff", tier="B-2.5D-layered",
         art="Transparent character cutout (source alpha preserved)", treatment="alpha cutout", h=672),
    dict(id=735, slug="735-ssj3-goku-ssj2-vegeta", display="SSJ3 GOKU & SSJ2 VEGETA",
         name="Super Saiyan 3 Goku & Super Saiyan 2 Vegeta",
         code="DBL97-01U", rarity="ULTRA", role="SUPPORT · DUO", aura="dual",
         accent="#ffd24a", accent2="#58c8ff", tier="B-2.5D-layered",
         art="Dual transparent cutout, both fighters composed wide", treatment="alpha cutout", h=570),
    dict(id=680, slug="680-ssj-goku", display="SSJ GOKU", name="Super Saiyan Goku",
         code="DBL85-01U", rarity="ULTRA", role="SUPPORT", aura="flame",
         accent="#ffc247", accent2="#ff7a3c", tier="B-2.5D-layered",
         art="Transparent character cutout (source alpha preserved)", treatment="alpha cutout", h=672),
    dict(id=730, slug="730-broly-fury", display="BROLY: FURY", name="Broly: Fury",
         code="DBL95-02L", rarity="LEGEND", role="SUPPORT", aura="impact",
         accent="#86ff6e", accent2="#e6d9ff", tier="B-2.5D-layered",
         art="Transparent character cutout (segmented from the official master)",
         treatment="alpha cutout", h=672),
    dict(id=751, slug="751-ssj4-goku-vegeta", display="SSJ4 GOKU & VEGETA",
         name="Super Saiyan 4 Goku & Vegeta",
         code="DBL101-01L", rarity="LEGEND", role="SUPPORT · DUO", aura="primal",
         accent="#ff5d5d", accent2="#ffd24a", tier="B-2.5D-layered",
         art="Dual transparent cutout (segmented from the official master)",
         treatment="alpha cutout", h=672),
    dict(id=726, slug="726-goku-black-rose", display="SSJ ROSÉ GOKU BLACK",
         name="Super Saiyan Rosé Ultra Supervillain Goku Black",
         code="DBL94-04L", rarity="LEGEND", role="SUPPORT", aura="dark",
         accent="#ff4fd8", accent2="#8b5bff", tier="B-2.5D-layered",
         art="Transparent character cutout (segmented from the official master)",
         treatment="alpha cutout", h=672),
    dict(id=717, slug="717-super-vegito", display="SUPER VEGITO", name="Super Vegito",
         code="DBL92-01L", rarity="LEGEND", role="SUPPORT", aura="shockwave",
         accent="#ffd24a", accent2="#3fc6ff", tier="B-2.5D-layered",
         art="Transparent character cutout (source alpha preserved)", treatment="alpha cutout", h=672),
]


def fid(value: float) -> str:
    return ("%.1f" % value).rstrip("0").rstrip(".")


def embed(path: Path) -> tuple[str, int, int, float]:
    raw = path.read_bytes()
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    data = base64.b64encode(raw).decode("ascii")
    alpha = im.getchannel("A").histogram()[0] / (im.width * im.height)
    return data, im.width, im.height, alpha


def place(unit, width, height):
    """Fit artwork to a fixed baseline so every card shares one optical scale."""
    target_h = unit["h"]
    scale = target_h / height
    w = width * scale
    if w > 720:
        w, scale = 720, 720 / width
        target_h = height * scale
    x = 380 - w / 2
    bottom = 636
    return x, bottom - target_h, w, target_h


def aura_layers(u, rnd):
    """Multi-layer energy: independent timing per layer, per-unit geometry."""
    a, a2 = u["accent"], u["accent2"]
    out = []
    # ambient glow
    out.append(f'<ellipse class="fx pulse-slow" cx="380" cy="380" rx="250" ry="255" fill="url(#gA)" opacity=".62"/>')
    out.append(f'<ellipse class="fx pulse-mid" cx="{360 + u["id"] % 40}" cy="372" rx="180" ry="196" fill="url(#gB)" opacity=".72"/>')
    out.append(f'<ellipse class="fx pulse-fast" cx="380" cy="392" rx="104" ry="120" fill="url(#gW)" opacity=".8"/>')
    # sweeping energy arcs behind the character (independent timing)
    blades = 6 if u["aura"] in ("ribbon", "shockwave") else 7
    for i in range(blades):
        ang = (360 / blades) * i + (u["id"] % 7)
        rad = math.radians(ang)
        x1, y1 = 380 + math.cos(rad) * 82, 356 + math.sin(rad) * 82
        x2, y2 = 380 + math.cos(rad + 0.42) * 330, 356 + math.sin(rad + 0.42) * 330
        col = a if i % 2 == 0 else a2
        out.append(
            f'<path class="fx blade" d="M{fid(x1)} {fid(y1)} Q{fid((x1 + x2) / 2 + 30)} {fid((y1 + y2) / 2 - 30)} {fid(x2)} {fid(y2)}" '
            f'fill="none" stroke="{col}" stroke-width="{fid(2 + i % 3)}" stroke-linecap="round" '
            f'opacity="{fid(0.3 + 0.08 * (i % 3))}" '
            f'style="animation-delay:-{fid(i * 1.7)}s;animation-duration:{fid(22 + i % 5 * 3)}s"/>'
        )
    # rotating energy rings
    out.append(f'<ellipse class="fx spin" cx="380" cy="356" rx="252" ry="252" fill="none" stroke="{a}" '
               f'stroke-width="2" stroke-dasharray="30 30" opacity=".7" style="animation-duration:38s"/>')
    out.append(f'<ellipse class="fx spin-rev" cx="380" cy="360" rx="190" ry="202" fill="none" stroke="{a2}" '
               f'stroke-width="1.6" stroke-dasharray="14 24" opacity=".62" style="animation-duration:27s"/>')
    out.append(f'<ellipse class="fx spin" cx="380" cy="352" rx="140" ry="146" fill="none" stroke="{a}" '
               f'stroke-width="3" stroke-dasharray="4 30" opacity=".5" style="animation-delay:-9s;animation-duration:19s"/>')

    motif = u["aura"]
    if motif in ("electric", "dark", "shockwave", "ribbon", "impact", "primal"):
        n = 3 if motif != "shockwave" else 2
        for i in range(n):
            x0 = rnd.randint(120, 300)
            y0 = rnd.randint(80, 260)
            x1 = x0 + rnd.randint(180, 300)
            y1 = y0 + rnd.randint(90, 240)
            pts = [(x0, y0)]
            seg = 7
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln, dx / ln
            for k in range(1, seg):
                t = k / seg
                off = (rnd.random() * 2 - 1) * 30 * math.sin(math.pi * t)
                pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
            pts.append((x1, y1))
            d = "M" + " L".join(f"{fid(x)} {fid(y)}" for x, y in pts)
            out.append(
                f'<g class="bolt" style="animation-delay:-{fid(i * 2.1 + 0.4)}s;animation-duration:{fid(3.6 + i * 0.7)}s">'
                f'<path d="{d}" fill="none" stroke="{a}" stroke-width="7" stroke-linecap="round" opacity=".22"/>'
                f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity=".9"/></g>'
            )
    if motif in ("ribbon", "dual", "primal", "dark"):
        for i in range(3):
            y = 190 + i * 130 + rnd.randint(-20, 20)
            col = a if i % 2 == 0 else a2
            out.append(
                f'<path class="fx drift" d="M40 {y} C 190 {y - 90}, 320 {y + 80}, 460 {y - 10} '
                f'S 690 {y + 60}, 730 {y - 30}" fill="none" stroke="{col}" stroke-width="{fid(2 + i * 0.8)}" '
                f'stroke-linecap="round" opacity=".45" style="animation-delay:-{fid(i * 2.3)}s;'
                f'animation-duration:{fid(9 + i * 2)}s"/>'
            )
    if motif in ("eruption", "flame", "impact", "primal"):
        spikes = 7 if motif == "eruption" else 5
        for i in range(spikes):
            x = 120 + i * (520 / max(1, spikes - 1)) + rnd.randint(-18, 18)
            hgt = rnd.randint(150, 300)
            col = a if i % 2 == 0 else a2
            out.append(
                f'<path class="fx rise" d="M{fid(x)} 620 L{fid(x + 26)} {fid(620 - hgt)} L{fid(x + 54)} 620 Z" '
                f'fill="{col}" opacity=".18" style="animation-delay:-{fid(i * 1.35)}s;'
                f'animation-duration:{fid(4.4 + i % 3 * 0.9)}s"/>'
            )
    if motif == "dual":
        out.append(f'<path class="fx drift" d="M96 120 C 40 300, 60 460, 130 620" fill="none" stroke="{a}" '
                   f'stroke-width="3" opacity=".5" style="animation-duration:10s"/>')
        out.append(f'<path class="fx drift" d="M664 120 C 720 300, 700 460, 630 620" fill="none" stroke="{a2}" '
                   f'stroke-width="3" opacity=".5" style="animation-delay:-3.4s;animation-duration:11s"/>')
    if motif == "shockwave":
        out.append(f'<ellipse class="fx shock" cx="380" cy="356" rx="120" ry="120" fill="none" stroke="{a}" '
                   f'stroke-width="3" opacity=".5"/>')
        out.append(f'<ellipse class="fx shock-alt" cx="380" cy="356" rx="120" ry="120" fill="none" stroke="{a2}" '
                   f'stroke-width="2" opacity=".4"/>')

    # motion particles
    for i in range(11):
        x = rnd.randint(96, 664)
        y = rnd.randint(240, 600)
        r = rnd.choice([1.6, 2.2, 2.8, 3.4])
        col = a if i % 3 else a2
        out.append(
            f'<circle class="fx rise-pt" cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="{fid(rnd.uniform(0.5, 0.9))}" '
            f'style="animation-delay:-{fid(rnd.uniform(0, 6))}s;animation-duration:{fid(rnd.uniform(4.6, 8.4))}s;'
            f'--dy:-{rnd.randint(26, 70)}px"/>'
        )
    # foreground sweep
    out.append(f'<rect class="fx sweep" x="-160" y="74" width="200" height="548" fill="url(#sweep)" opacity=".25"/>')
    return "\n".join(out)


def foreground_energy(u, rnd):
    """Energy that crosses in front of the artwork, so the aura reads as 3D."""
    a, a2 = u["accent"], u["accent2"]
    out = []
    for i in range(2):
        x0 = rnd.choice([70, 690])
        y0 = rnd.randint(120, 300)
        x1 = x0 + (-1 if x0 > 380 else 1) * rnd.randint(140, 260)
        y1 = y0 + rnd.randint(120, 260)
        seg = 6
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        pts = [(x0, y0)]
        for k in range(1, seg):
            t = k / seg
            off = (rnd.random() * 2 - 1) * 22 * math.sin(math.pi * t)
            pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
        pts.append((x1, y1))
        d = "M" + " L".join(f"{fid(px)} {fid(py)}" for px, py in pts)
        out.append(
            f'<g class="bolt" style="animation-delay:-{fid(i * 1.5 + 0.7)}s;animation-duration:{fid(4.1 + i)}s">'
            f'<path d="{d}" fill="none" stroke="{a2}" stroke-width="5" stroke-linecap="round" opacity=".2"/>'
            f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" opacity=".6"/></g>'
        )
    for i in range(4):
        out.append(
            f'<circle class="fx rise-pt" cx="{rnd.randint(80, 680)}" cy="{rnd.randint(430, 600)}" r="{fid(rnd.uniform(1.8, 3.2))}" '
            f'fill="{a2}" opacity=".8" style="animation-delay:-{fid(rnd.uniform(0, 5))}s;'
            f'animation-duration:{fid(rnd.uniform(4, 7))}s;--dy:-{rnd.randint(40, 90)}px"/>'
        )
    return "\n".join(out)


def card_svg(u):
    image_path = CHAR_DIR / f"{u['id']}.webp"
    data, iw, ih, transparent = embed(image_path)
    rnd = random.Random(u["id"] * 7919 + 13)
    x, y, w, h = place(u, iw, ih)
    a, a2 = u["accent"], u["accent2"]
    rarity_edge = "#ffe9a8" if u["rarity"] == "ULTRA" else "#a9d4ff"

    style = f"""<style>
.pulse-slow{{transform-box:fill-box;transform-origin:center;animation:lgsPulse 7.4s ease-in-out infinite}}
.pulse-mid{{transform-box:fill-box;transform-origin:center;animation:lgsPulse 5.6s ease-in-out infinite;animation-delay:-2.2s}}
.pulse-fast{{transform-box:fill-box;transform-origin:center;animation:lgsPulse 4.2s ease-in-out infinite;animation-delay:-1.1s}}
.blade{{transform-box:fill-box;transform-origin:center;animation:lgsSpin 40s linear infinite}}
.spin{{transform-box:fill-box;transform-origin:center;animation:lgsSpin 38s linear infinite}}
.spin-rev{{transform-box:fill-box;transform-origin:center;animation:lgsSpinRev 27s linear infinite}}
.bolt{{animation:lgsFlicker 3.4s steps(1,end) infinite}}
.drift{{transform-box:fill-box;animation:lgsDrift 9s ease-in-out infinite alternate}}
.rise{{transform-box:fill-box;transform-origin:bottom center;animation:lgsRise 5.2s ease-in-out infinite}}
.rise-pt{{transform-box:fill-box;animation:lgsFloatUp 6.4s ease-out infinite}}
.sweep{{animation:lgsSweep 8.5s ease-in-out infinite}}
.shock{{transform-box:fill-box;transform-origin:center;animation:lgsShock 6.4s ease-out infinite}}
.shock-alt{{transform-box:fill-box;transform-origin:center;animation:lgsShock 6.4s ease-out infinite;animation-delay:-3.2s}}
.char{{transform-box:fill-box;transform-origin:center bottom;animation:lgsFloatChar 6.8s ease-in-out infinite}}
@keyframes lgsPulse{{0%,100%{{opacity:.68;transform:scale(.97)}}50%{{opacity:1;transform:scale(1.05)}}}}
@keyframes lgsSpin{{to{{transform:rotate(360deg)}}}}
@keyframes lgsSpinRev{{to{{transform:rotate(-360deg)}}}}
@keyframes lgsFlicker{{0%,100%{{opacity:.28}}6%{{opacity:1}}11%{{opacity:.34}}17%{{opacity:.95}}24%{{opacity:.3}}52%{{opacity:.62}}70%{{opacity:.36}}84%{{opacity:.88}}}}
@keyframes lgsDrift{{0%{{opacity:.35;transform:translate(-12px,8px)}}100%{{opacity:.85;transform:translate(12px,-10px)}}}}
@keyframes lgsRise{{0%,100%{{opacity:.12;transform:scaleY(.72)}}50%{{opacity:.5;transform:scaleY(1.04)}}}}
@keyframes lgsFloatUp{{0%{{opacity:0;transform:translateY(0)}}16%{{opacity:.9}}100%{{opacity:0;transform:translateY(var(--dy,-40px))}}}}
@keyframes lgsSweep{{0%,100%{{opacity:0;transform:translateX(0)}}45%{{opacity:.35;transform:translateX(560px)}}70%{{opacity:0;transform:translateX(680px)}}}}
@keyframes lgsShock{{0%{{opacity:.55;transform:scale(.55)}}70%{{opacity:0;transform:scale(1.35)}}100%{{opacity:0;transform:scale(1.35)}}}}
@keyframes lgsFloatChar{{0%,100%{{transform:translateY(0) rotate(-.4deg)}}50%{{transform:translateY(-10px) rotate(.4deg)}}}}
@media (prefers-reduced-motion:reduce){{.fx,.char{{animation:none!important}}}}
</style>"""

    defs = f"""<defs>
<radialGradient id="gA" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{a}" stop-opacity=".9"/><stop offset=".45" stop-color="{a}" stop-opacity=".3"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
<radialGradient id="gB" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{a2}" stop-opacity=".8"/><stop offset=".5" stop-color="{a2}" stop-opacity=".22"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient>
<radialGradient id="gW" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff" stop-opacity=".55"/><stop offset=".6" stop-color="#ffffff" stop-opacity=".1"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}" stop-opacity=".26"/><stop offset=".44" stop-color="#0b1324"/><stop offset="1" stop-color="#070c17"/></linearGradient>
<linearGradient id="portal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1a30"/><stop offset=".55" stop-color="#07101f"/><stop offset="1" stop-color="#040811"/></linearGradient>
<linearGradient id="rule" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}"/><stop offset=".7" stop-color="{a2}" stop-opacity=".4"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></linearGradient>
<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a2}" stop-opacity="0"/><stop offset=".5" stop-color="{a2}" stop-opacity=".55"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></linearGradient>
<linearGradient id="ink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{a2}"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070c17" stop-opacity="0"/><stop offset=".55" stop-color="#070c17" stop-opacity=".55"/><stop offset=".92" stop-color="#070c17" stop-opacity=".96"/><stop offset="1" stop-color="#070c17" stop-opacity="1"/></linearGradient>
<radialGradient id="vignette" cx=".5" cy=".42" r=".72"><stop offset=".55" stop-color="#02040a" stop-opacity="0"/><stop offset="1" stop-color="#02040a" stop-opacity=".72"/></radialGradient>
<radialGradient id="shadow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000000" stop-opacity=".62"/><stop offset="1" stop-color="#000000" stop-opacity="0"/></radialGradient>
<linearGradient id="charFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".82" stop-color="#ffffff"/><stop offset=".95" stop-color="#ffffff" stop-opacity=".35"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<mask id="charFadeMask" maskContentUnits="objectBoundingBox"><rect x="0" y="0" width="1" height="1" fill="url(#charFade)"/></mask>
<clipPath id="frame"><rect x="0" y="0" width="760" height="900" rx="26"/></clipPath>
<clipPath id="portalClip"><rect x="64" y="74" width="632" height="548" rx="18"/></clipPath>
</defs>"""

    aria = (f"<title id=\"title\">{html.escape(u['name'])} — {u['rarity']} roster card</title>"
            f"<desc id=\"desc\">{html.escape(u['name'])} ({u['rarity']}, {u['code']}), character ID {u['id']}. "
            f"Original layered {u['aura']} aura, {u['treatment']}, 2.5D pop-out card. "
            f"Source: https://dblegends.net/character/{u['id']}. "
            f"Fan profile with attribution; no anatomical rig is claimed.</desc>"
            f"<metadata id=\"legends-unit\" data-roster-id=\"{u['id']}\" data-dbl-code=\"{u['code']}\" "
            f"data-rarity=\"{u['rarity']}\" data-aura=\"{u['aura']}\" data-motion-tier=\"{u['tier']}\" "
            f"data-background-treatment=\"{u['treatment']}\" "
            f"data-asset=\"assets/legends/characters/{u['id']}.webp\" "
            f"data-page=\"https://dblegends.net/character/{u['id']}\"/>")

    body = f"""<g clip-path="url(#frame)">
<rect width="760" height="900" fill="#04070f"/>
<rect width="760" height="900" fill="url(#bg)"/>
{aura_layers(u, rnd)}
<g clip-path="url(#portalClip)">
<rect x="64" y="74" width="632" height="548" fill="url(#portal)"/>
<rect x="64" y="74" width="632" height="548" fill="{a}" opacity=".13"/>
<path d="M64 200 H696 M64 340 H696 M64 480 H696" stroke="{a2}" stroke-width="1" opacity=".07"/>
</g>
<ellipse cx="380" cy="640" rx="{fid(min(w * 0.58, 236))}" ry="20" fill="url(#shadow)"/>
<g class="char">
<image href="data:image/webp;base64,{data}" x="{fid(x)}" y="{fid(y)}" width="{fid(w)}" height="{fid(h)}" preserveAspectRatio="xMidYMax meet"/>
<rect x="0" y="470" width="760" height="178" fill="url(#fade)"/>
</g>
{foreground_energy(u, rnd)}
<rect width="760" height="900" fill="url(#vignette)"/>
<rect x="0" y="648" width="760" height="252" fill="#070c17"/>
<rect x="64" y="646" width="632" height="3" fill="url(#rule)"/>
<rect x="64" y="670" width="126" height="42" rx="3" fill="{a}" opacity=".16"/>
<rect x="64" y="670" width="126" height="42" rx="3" fill="none" stroke="{rarity_edge}" stroke-width="1.8" opacity=".95"/>
<text x="127" y="698" text-anchor="middle" font-family="{MONO}" font-size="17" font-weight="700" letter-spacing="1.8" fill="{rarity_edge}">{u['rarity']}</text>
<text x="208" y="698" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{a2}">{u['role']}</text>
<text x="696" y="698" text-anchor="end" font-family="{MONO}" font-size="18" font-weight="700" letter-spacing="1.2" fill="#eef5ff">{u['code']}</text>
<text x="64" y="780" font-family="{DISPLAY}" font-size="{62 if len(u['display']) <= 18 else 50}" font-weight="700" letter-spacing="{0.4 if len(u['display']) <= 18 else 0}" fill="url(#ink)">{html.escape(u['display'])}</text>
<text x="64" y="814" font-family="{MONO}" font-size="16" letter-spacing=".8" fill="#a9bcd8">{html.escape(u['name'].upper())}</text>
<text x="64" y="862" font-family="{MONO}" font-size="16" font-weight="700" letter-spacing="1.6" fill="#f4f8ff" opacity=".88">CHARACTER ID {u['id']}</text>
<text x="696" y="862" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="1.6" fill="{a}" opacity=".9">DRAGON BALL LEGENDS</text>
<path d="M38 104 L38 40 L102 40" fill="none" stroke="{a}" stroke-width="3" opacity=".85"/>
<path d="M722 40 L658 40 M722 40 L722 104" fill="none" stroke="{a2}" stroke-width="3" opacity=".7"/>
<path d="M38 640 L38 606 M38 640 L72 640" fill="none" stroke="{a}" stroke-width="2" opacity=".5"/>
<path d="M722 606 L722 640 L688 640" fill="none" stroke="{a2}" stroke-width="2" opacity=".5"/>
</g>
<rect x="1.5" y="1.5" width="757" height="897" rx="25" fill="none" stroke="{a}" stroke-width="1.6" opacity=".4"/>"""

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 900" role="img" '
           f'aria-labelledby="title desc">\n{aria}\n{style}\n{defs}\n{body}\n</svg>\n')
    return svg, dict(id=u["id"], file=f"assets/legends/{u['slug']}.svg", display=u["display"],
                     name=u["name"], code=u["code"], rarity=u["rarity"], aura=u["aura"],
                     accent=u["accent"], accent2=u["accent2"], motion_tier=u["tier"],
                     background_treatment=u["treatment"], alpha_transparent_fraction=round(transparent, 3),
                     source_pixels=f"{iw}x{ih}")


def main():
    ids = [u["id"] for u in UNITS]
    assert len(ids) == len(set(ids)), "duplicate character ids"
    manifest = []
    for u in UNITS:
        svg, meta = card_svg(u)
        (ASSETS / f"{u['slug']}.svg").write_text(svg, encoding="utf-8", newline="\n")
        manifest.append(meta)
        print("wrote", meta["file"], meta["alpha_transparent_fraction"])
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "schema_version": 1,
        "generated_by": "tools/build_legends_cards.py",
        "design_system": {"display_font": DISPLAY, "label_font": MONO, "card_viewbox": "760x900"},
        "hero": {"roster_id": 554, "file": "assets/cover-editorial.svg"},
        "cards": manifest,
    }, indent=2) + "\n", encoding="utf-8")
    print("cards:", len(manifest), "unique ids:", len({m['id'] for m in manifest}))


if __name__ == "__main__":
    main()
