"""SSB cinematic cover with layered motion + reserved live-data slot.

Roster generation moved to make_showcase.py (Legends Showcase).
Hero art identity stays SSB Vegito 554 (DBL61-01U).

Live contract: renders markers <!--LIVE:START--> ... <!--LIVE:END--> around a
placeholder <g id="live-bar">. render_hero.py (CI) replaces the inner content
with values from generated/snapshot.json; if never injected, the placeholder
must still look complete (neutral dashes). Regenerating this file resets the
bar to placeholders until the next CI run re-injects (max 5 minutes).
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


hero = data_uri(A / "ssb-hero.png", "image/png")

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

COMMON = """<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.16"/></pattern>
<filter id="inknoise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="7" dy="9" stdDeviation="0" flood-color="#000000" flood-opacity="0.85"/></filter>
<radialGradient id="aurag" cx="50%" cy="45%" r="62%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.5"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.26"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<clipPath id="cut"><rect x="440" y="0" width="680" height="440"/></clipPath>
<style><![CDATA[
@keyframes drift { 0%,100% { transform:translate(0,0) rotate(0deg); } 50% { transform:translate(8px,-6px) rotate(1deg); } }
.drift { animation:drift 9s cubic-bezier(0.32,0.72,0,1) infinite; }
@keyframes flicker { 0%,100% { opacity:1; } 48% { opacity:0.86; } 52% { opacity:1; } }
.flick { animation:flicker 4.2s cubic-bezier(0.32,0.72,0,1) infinite; }
.flick2 { animation:flicker 2.6s cubic-bezier(0.32,0.72,0,1) infinite; }
@keyframes aurapulse { 0%,100% { opacity:0.72; } 50% { opacity:1; } }
.aura { animation:aurapulse 5.5s ease-in-out infinite; }
@keyframes floaty { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-9px); } }
.floaty { animation:floaty 7s ease-in-out infinite; }
@keyframes sweep { 0% { transform:translateY(-40px); } 100% { transform:translateY(440px); } }
.sweep { animation:sweep 6.5s linear infinite; }
]]></style>
</defs>"""

# particles: (cx, cy, r, delay)
PARTICLES = [
    (560, 120, 2.2, 0.0), (610, 70, 1.6, 1.2), (980, 100, 2.4, 0.6),
    (1030, 210, 1.8, 2.1), (575, 330, 1.7, 3.0), (1005, 350, 2.2, 1.7),
    (640, 420, 1.5, 2.6), (940, 60, 1.9, 0.9), (1090, 300, 1.6, 3.4),
    (540, 220, 1.5, 4.0), (870, 415, 2.0, 2.3), (760, 48, 1.7, 1.5),
]

particles_svg = "\n".join(
    f'<circle class="floaty" style="animation-delay:-{d}s" cx="{cx}" cy="{cy}" r="{r}" fill="{"#79c0ff" if i % 2 else "#39c5ff"}" opacity="0.75"/>'
    for i, (cx, cy, r, d) in enumerate(PARTICLES)
)

# lightning bolts near portrait top: (points, delay)
BOLTS = [
    ("M700,18 L714,72 L700,78 L720,132", 0.0),
    ("M905,24 L893,70 L907,76 L891,124", 1.3),
]

bolts_svg = "\n".join(
    f'<path class="flick2" style="animation-delay:-{d}s" d="{pts}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-opacity="0.9"/>'
    for pts, d in BOLTS
)

# corner brackets around portrait frame (x545..955, y36..440)
BR = 26
brackets = f'''
<path d="M545,{36 + BR} L545,36 L{545 + BR},36" fill="none" stroke="{CYAN}" stroke-width="4"/>
<path d="M{955 - BR},36 L955,36 L955,{36 + BR}" fill="none" stroke="{CYAN}" stroke-width="4"/>
<path d="M545,{440 - BR} L545,440 L{545 + BR},440" fill="none" stroke="{CYAN}" stroke-width="4"/>
<path d="M{955 - BR},440 L955,440 L955,{440 - BR}" fill="none" stroke="{CYAN}" stroke-width="4"/>'''

# live bar placeholder (injected later by render_hero.py)
LIVE_PLACEHOLDER = '''<g id="live-bar">
<rect x="44" y="446" width="1112" height="26" fill="{PANEL2}" stroke="{CYAN}" stroke-opacity="0.5" stroke-width="1"/>
<text x="60" y="463" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{SLATE}">STREAK &#183; &#8212;</text>
<text x="250" y="463" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{SLATE}">30D &#183; &#8212;</text>
<text x="440" y="463" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{SLATE}">LAST PUSH &#183; &#8212;</text>
<text x="1140" y="463" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">ART: DRAGON BALL LEGENDS / DBLEGENDS.NET</text>
</g>'''.format(PANEL2=PANEL2, CYAN=CYAN, SLATE=SLATE, MONO=MONO)

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-label="Rey — Super Saiyan Blue editorial cover with Vegito, layered energy and live GitHub status">
{COMMON}
<rect width="1200" height="480" fill="{NAVY}"/>
<rect width="1200" height="480" fill="url(#halftone)"/>
<rect width="1200" height="480" filter="url(#inknoise)" opacity="0.05"/>
<g stroke="{BLUE}" stroke-opacity="0.45" stroke-width="2">
<path d="M1200,20 L820,20 M1200,60 L760,60 M1200,100 L700,100 M1200,400 L760,400 M1200,440 L820,440"/>
</g>

<rect x="52" y="94" width="378" height="292" fill="{PANEL}" transform="rotate(-2 52 94)"/>
<rect x="52" y="94" width="378" height="292" fill="none" stroke="{BRIGHT}" stroke-width="3" transform="rotate(-2 52 94)"/>
<g transform="rotate(-2 52 94)">
<text x="84" y="212" font-family="{DISPLAY}" font-size="122" fill="{ICE}">REY</text>
<rect x="84" y="230" width="228" height="5" fill="{CYAN}"/>
<text x="84" y="270" font-family="{MONO}" font-size="14" fill="{SKY}">EMBEDDED / WEB / AI TOOLING</text>
<text x="84" y="330" font-family="{SERIF}" font-size="18" font-style="italic" fill="#9fb7d8">Still building.</text>
<text x="84" y="362" font-family="{MONO}" font-size="11" fill="{SLATE}">MRAIHAN-XXL &#183; PROFILE 2026</text>
</g>

<ellipse cx="750" cy="230" rx="300" ry="240" fill="url(#aurag)" class="aura"/>
{particles_svg}
{bolts_svg}
<rect x="545" y="36" width="410" height="404" fill="{PANEL2}" stroke="{ICE}" stroke-width="3"/>
<rect x="551" y="42" width="398" height="392" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<g clip-path="url(#cut)">
<rect class="sweep" x="551" y="42" width="398" height="2" fill="{CYAN}" opacity="0.3"/>
</g>
<g filter="url(#hardshadow)"><g clip-path="url(#cut)"><g class="drift">
<image href="{hero}" x="530" y="8" width="464" height="620"/>
</g></g></g>
{brackets}
<text x="1170" y="158" text-anchor="end" font-family="{DISPLAY}" font-size="150" fill="none" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="2">VEGITO</text>

<g class="flick">
<rect x="898" y="414" width="258" height="22" fill="{PANEL2}" fill-opacity="0.88"/>
<text x="1148" y="430" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{CYAN}">ULTRA / SUPER SAIYAN GOD SS VEGITO</text>
</g>
<!--LIVE:START-->
{LIVE_PLACEHOLDER}
<!--LIVE:END-->
</svg>'''

(A / "cover-editorial.svg").write_text(cover, encoding="utf-8")
print("cover-editorial.svg", (A / "cover-editorial.svg").stat().st_size)
