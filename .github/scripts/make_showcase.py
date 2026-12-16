"""Legends Showcase: asymmetric editorial composition of verified UL/LR units.

Reads data/characters.json (roles + codes) and assets/characters/*.webp.
Writes generated/character-showcase.svg with base64-embedded art (camo-safe).
Static design; motion = CSS keyframes only (no JS).
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
GEN = ROOT / "generated"
GEN.mkdir(exist_ok=True)

DISPLAY = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"

ICE = "#e6f1ff"
SKY = "#79c0ff"
CYAN = "#39c5ff"
BLUE = "#1f6feb"
BRIGHT = "#58a6ff"
SLATE = "#8b949e"
NAVY = "#080b12"
PANEL = "#0d1424"
PANEL2 = "#0a1220"

RARITY_COLOR = {"ULTRA": "#1f6feb", "LEGEND": "#39c5ff"}
RARITY_LABEL = {"ULTRA": "UL", "LEGEND": "LR"}


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


data = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
by_role = {}
for c in data["characters"]:
    by_role.setdefault(c["role"], []).append(c)
featured = by_role["featured"][0]
supports = {c["id"]: c for c in by_role["support"]}

# geometry: (id, x, y, w, h, label_h)
CARDS = [
    (729, 44, 100, 356, 610, 64),
    (748, 424, 100, 252, 580, 60),
    (754, 700, 140, 252, 540, 60),
]
# floating cutouts: (id, x, y, size)
CUTOUTS = [
    (656, 984, 132, 184),
    (666, 1000, 400, 176),
]

COMMON = """<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.16"/></pattern>
<filter id="inknoise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="7" dy="9" stdDeviation="0" flood-color="#000000" flood-opacity="0.85"/></filter>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="aurag" cx="50%" cy="42%" r="60%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.55"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.28"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<style><![CDATA[
@keyframes drift { 0%,100% { transform:translate(0,0); } 50% { transform:translate(7px,-9px); } }
@keyframes flicker { 0%,100% { opacity:1; } 48% { opacity:0.84; } 52% { opacity:1; } }
@keyframes aurapulse { 0%,100% { opacity:0.75; } 50% { opacity:1; } }
@keyframes floaty { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-10px); } }
.drift { animation:drift 9s cubic-bezier(0.32,0.72,0,1) infinite; }
.flick { animation:flicker 4.2s cubic-bezier(0.32,0.72,0,1) infinite; }
.aura { animation:aurapulse 5.5s ease-in-out infinite; }
.floaty { animation:floaty 7s ease-in-out infinite; }
]]></style>
</defs>"""


def card_svg(cid: int, x: int, y: int, w: int, h: int, label_h: int) -> str:
    c = supports.get(cid) or featured
    uri = data_uri(ROOT / c["art"], "image/webp")
    art_h = h - label_h
    # portrait art (1:2) fits by height, scene cards; cutouts handled elsewhere
    aw = min(w - 24, int(art_h * 0.5)) if c["art_style"] == "scene" else min(w - 24, art_h)
    ah = min(art_h - 16, aw * 2) if c["art_style"] == "scene" else aw
    if c["art_style"] == "scene":
        aw = min(w - 24, (art_h - 16) // 2)
        ah = aw * 2
    ax = x + (w - aw) // 2
    ay = y + (art_h - ah) // 2
    rc = RARITY_COLOR[c["rarity"]]
    rl = RARITY_LABEL[c["rarity"]]
    label_y = y + h - label_h
    chip_w = 46
    return f'''
<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PANEL}" stroke="{BRIGHT}" stroke-width="3"/>
<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" fill="none" stroke="{CYAN}" stroke-opacity="0.65" stroke-width="1.5"/>
<image href="{uri}" x="{ax}" y="{ay}" width="{aw}" height="{ah}" preserveAspectRatio="xMidYMid meet"/>
<rect x="{x}" y="{label_y}" width="{w}" height="{label_h}" fill="{PANEL2}"/>
<rect x="{x}" y="{label_y}" width="{w}" height="1.5" fill="{CYAN}" fill-opacity="0.7"/>
<text x="{x + 14}" y="{label_y + label_h // 2 + 2}" font-family="{DISPLAY}" font-size="21" fill="{ICE}">{c.get("display", c["name"]).upper()}</text>
<text x="{x + 14}" y="{label_y + label_h - 14}" font-family="{MONO}" font-size="9" letter-spacing="1" fill="{SKY}">{c["code"]} &#183; {c["element"]}</text>
<rect x="{x + w - chip_w - 12}" y="{label_y + 12}" width="{chip_w}" height="24" fill="{NAVY}" stroke="{rc}" stroke-width="2"/>
<text x="{x + w - chip_w // 2 - 12}" y="{label_y + 29}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{rc}">{rl}</text>
</g>'''


def cutout_svg(cid: int, x: int, y: int, size: int, delay: float) -> str:
    c = supports[cid]
    uri = data_uri(ROOT / c["art"], "image/webp")
    rc = RARITY_COLOR[c["rarity"]]
    return f'''
<g class="floaty" style="animation-delay:-{delay}s">
<ellipse cx="{x + size // 2}" cy="{y + size // 2 + 8}" rx="{size // 2 + 6}" ry="{size // 2 - 10}" fill="url(#aurag)" class="aura"/>
<g filter="url(#hardshadow)">
<image href="{uri}" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid meet"/>
</g>
<rect x="{x + 6}" y="{y + size + 8}" width="{size - 12}" height="40" fill="{PANEL2}" stroke="{rc}" stroke-width="1.5"/>
<text x="{x + size // 2}" y="{y + size + 26}" text-anchor="middle" font-family="{DISPLAY}" font-size="15" fill="{ICE}">{c.get("display", c["name"]).upper()}</text>
<text x="{x + size // 2}" y="{y + size + 41}" text-anchor="middle" font-family="{MONO}" font-size="8" letter-spacing="1" fill="{SKY}">{c["code"]} &#183; {RARITY_LABEL[c["rarity"]]}</text>
</g>'''


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760" width="1200" height="760" role="img" aria-label="Legends showcase: SSGSS Gogeta featured with Vegeta, Majin Vegeta, Beast Gohan and Perfect Cell — all rarity-verified">',
    COMMON,
    f'<rect width="1200" height="760" fill="{NAVY}"/>',
    f'<rect width="1200" height="760" fill="url(#halftone)"/>',
    f'<rect width="1200" height="760" filter="url(#inknoise)" opacity="0.05"/>',
    # header
    f'<text x="44" y="56" font-family="{DISPLAY}" font-size="38" fill="{ICE}">LEGENDS SHOWCASE</text>',
    f'<text x="44" y="80" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{CYAN}">5 UNITS &#183; ULTRA / LEGEND ONLY &#183; DBL CODE VERIFIED</text>',
    f'<text x="1156" y="56" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="20" fill="{SKY}">selected by code, not by taste</text>',
    # energy rail between cards and cutouts
    f'<rect x="968" y="100" width="2" height="560" fill="{CYAN}" fill-opacity="0.35"/>',
    # featured aura behind first card
    f'<ellipse cx="222" cy="380" rx="230" ry="330" fill="url(#aurag)" class="aura"/>',
]

for cid, x, y, w, h, lh in CARDS:
    parts.append(card_svg(cid, x, y, w, h, lh))
for i, (cid, x, y, size) in enumerate(CUTOUTS):
    parts.append(cutout_svg(cid, x, y, size, delay=i * 1.7))

# featured flicker tag
parts.append(f'<g class="flick"><text x="44" y="736" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{CYAN}">FEATURED: DBL95-01U &#183; SUPER SAIYAN GOD SS GOGETA</text></g>')
parts.append(f'<text x="1156" y="736" text-anchor="end" font-family="{MONO}" font-size="10" fill="{SLATE}">ART: DRAGON BALL LEGENDS / DBLEGENDS.NET &#183; FAN USE WITH CREDIT</text>')
parts.append("</svg>")

out = GEN / "character-showcase.svg"
out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
