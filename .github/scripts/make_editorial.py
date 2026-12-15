"""SSB cover + roster. Dark navy, blue/cyan energy, verified UL/LR/SP units."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
TEMP = Path(r"C:\Users\WORKPLUS\AppData\Local\Temp\opencode")


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


hero = data_uri(A / "ssb-hero.png", "image/png")
# (file, label, rarity chip, rarity color)
ICONS = [
    ("roster_ssb_gogeta.png", "GOGETA", "UL", "#1f6feb"),
    ("roster_ssb_vegeta.png", "VEGETA", "LR", "#39c5ff"),
    ("roster_ssb_vegito.png", "VEGITO", "SP", "#8b949e"),
]
ICON_URIS = [data_uri(A / n, "image/png") for n, _, _, _ in ICONS]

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
<style><![CDATA[
@keyframes drift { 0%,100% { transform:translate(0,0) rotate(0deg); } 50% { transform:translate(8px,-6px) rotate(1deg); } }
.drift { animation:drift 9s cubic-bezier(0.32,0.72,0,1) infinite; }
@keyframes flicker { 0%,100% { opacity:1; } 48% { opacity:0.86; } 52% { opacity:1; } }
.flick { animation:flicker 4.2s cubic-bezier(0.32,0.72,0,1) infinite; }
]]></style>
</defs>"""

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-label="Rey — Super Saiyan Blue editorial cover with Vegito">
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

<rect x="545" y="36" width="410" height="404" fill="{PANEL2}" stroke="{ICE}" stroke-width="3"/>
<rect x="551" y="42" width="398" height="392" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<defs><clipPath id="cut"><rect x="440" y="0" width="680" height="440"/></clipPath></defs>
<g filter="url(#hardshadow)"><g clip-path="url(#cut)"><g class="drift">
<image href="{hero}" x="530" y="8" width="464" height="620"/>
</g></g></g>
<text x="1170" y="158" text-anchor="end" font-family="{DISPLAY}" font-size="150" fill="none" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="2">VEGITO</text>

<g class="flick">
<text x="1050" y="466" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{CYAN}">ULTRA / SUPER SAIYAN GOD SS VEGITO</text>
</g>
<text x="52" y="466" font-family="{MONO}" font-size="10" fill="{SLATE}">SSB ENERGY SYSTEM &#183; ART: DRAGON BALL LEGENDS / DBLEGENDS.NET</text>
</svg>'''

(A / "cover-editorial.svg").write_text(cover, encoding="utf-8")

CARD_W, GAP, X0 = 346, 37, 44
roster = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 430" width="1200" height="430" role="img" aria-label="Gogeta, Vegeta and Vegito in verified-rarity SSB frames">
{COMMON}
<rect width="1200" height="430" fill="{NAVY}"/>
<rect width="1200" height="430" fill="url(#halftone)"/>
<rect width="1200" height="430" filter="url(#inknoise)" opacity="0.05"/>
<text x="44" y="52" font-family="{DISPLAY}" font-size="34" fill="{ICE}">SSB ROSTER</text>
<text x="44" y="76" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{CYAN}">3 UNITS &#183; RARITY VERIFIED</text>
<text x="1156" y="52" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="19" fill="{SKY}">blue beyond limits</text>
'''
for i, (uri, (_, label, rarity, rcolor)) in enumerate(zip(ICON_URIS, ICONS)):
    x = X0 + i * (CARD_W + GAP)
    roster += f'''
<g>
<rect x="{x}" y="116" width="{CARD_W}" height="250" fill="{PANEL}" stroke="{BRIGHT}" stroke-width="3"/>
<rect x="{x + 6}" y="122" width="{CARD_W - 12}" height="238" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<rect x="{x}" y="316" width="{CARD_W}" height="50" fill="{PANEL2}"/>
<rect x="{x}" y="316" width="{CARD_W}" height="1.5" fill="{CYAN}" fill-opacity="0.7"/>
<text x="{x + 14}" y="340" font-family="{DISPLAY}" font-size="22" fill="{ICE}">{label}</text>
<text x="{x + 14}" y="359" font-family="{MONO}" font-size="9" letter-spacing="1" fill="{SKY}">{rarity} UNIT</text>
<rect x="{x + CARD_W - 62}" y="324" width="48" height="24" fill="{NAVY}" stroke="{rcolor}" stroke-width="2"/>
<text x="{x + CARD_W - 38}" y="341" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{rcolor}">{rarity}</text>
<g class="drift" style="animation-delay:-{i * 1.1}s" filter="url(#hardshadow)">
<image href="{uri}" x="{x + (CARD_W - 248) // 2}" y="64" width="248" height="248" preserveAspectRatio="xMidYMax meet"/>
</g>
</g>'''
roster += f'''<text x="44" y="412" font-family="{MONO}" font-size="10" fill="{SLATE}">ART: DRAGON BALL LEGENDS / DBLEGENDS.NET &#183; DBL54-05U &#183; DBL100-01L &#183; DBL24-01S</text></svg>'''
(A / "roster-editorial.svg").write_text(roster, encoding="utf-8")

for name in ("cover-editorial.svg", "roster-editorial.svg"):
    print(name, (A / name).stat().st_size)
