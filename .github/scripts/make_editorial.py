"""Manga editorial cover + roster. Human typography (Impact/Georgia/Courier), ink & paper, no HUD glow."""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
TEMP = Path(r"C:\Users\WORKPLUS\AppData\Local\Temp\opencode")


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


goku = data_uri(A / "rose-waist.png", "image/png")
ICONS = [
    ("roster_beast_gohan.png", "GOHAN"),
    ("roster_perfect_cell.png", "CELL"),
    ("roster_majin_vegeta.png", "VEGETA"),
    ("roster_super_vegito.png", "VEGITO"),
]
ICON_URIS = [data_uri(A / n, "image/png") for n, _ in ICONS]

DISPLAY = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"

COMMON = """<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#f0b429" opacity="0.22"/></pattern>
<filter id="inknoise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="7" dy="9" stdDeviation="0" flood-color="#000000" flood-opacity="0.85"/></filter>
<style><![CDATA[
@keyframes drift { 0%,100% { transform:translate(0,0) rotate(0deg); } 50% { transform:translate(8px,-6px) rotate(1deg); } }
.drift { animation:drift 9s cubic-bezier(0.32,0.72,0,1) infinite; }
@keyframes flicker { 0%,100% { opacity:1; } 48% { opacity:0.86; } 52% { opacity:1; } }
.flick { animation:flicker 4.2s cubic-bezier(0.32,0.72,0,1) infinite; }
]]></style>
</defs>"""

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 480" width="1200" height="480" role="img" aria-label="Rey — manga editorial cover">
{COMMON}
<rect width="1200" height="480" fill="#06080d"/>
<rect width="1200" height="480" fill="url(#halftone)"/>
<rect width="1200" height="480" filter="url(#inknoise)" opacity="0.05"/>
<g stroke="#1f6feb" stroke-opacity="0.45" stroke-width="2">
<path d="M1200,20 L820,20 M1200,60 L760,60 M1200,100 L700,100 M1200,400 L760,400 M1200,440 L820,440"/>
</g>
<text x="1090" y="340" text-anchor="end" font-family="{DISPLAY}" font-size="240" fill="none" stroke="#1f6feb" stroke-opacity="0.35" stroke-width="2">ROSE</text>

<rect x="52" y="94" width="378" height="292" fill="#f2ead9" transform="rotate(-2 52 94)"/>
<rect x="52" y="94" width="378" height="292" fill="none" stroke="#06080d" stroke-width="4" transform="rotate(-2 52 94)"/>
<g transform="rotate(-2 52 94)">
<text x="84" y="212" font-family="{DISPLAY}" font-size="122" fill="#06080d">REY</text>
<rect x="84" y="230" width="228" height="5" fill="#d42b2b"/>
<text x="84" y="270" font-family="{MONO}" font-size="14" fill="#06080d">EMBEDDED / WEB / AI TOOLING</text>
<text x="84" y="330" font-family="{SERIF}" font-size="18" font-style="italic" fill="#222">Still building.</text>
<text x="84" y="362" font-family="{MONO}" font-size="11" fill="#555">MRAIHAN-XXL &#183; PROFILE 2026</text>
</g>

<g class="drift" filter="url(#hardshadow)">
<image href="{goku}" x="296" y="20" width="330" height="448" preserveAspectRatio="xMidYMax meet"/>
</g>

<g class="flick">
<text x="1050" y="450" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="#f0b429">FORM 01 / SUPER SAIYAN ROSE</text>
</g>
<text x="52" y="450" font-family="{MONO}" font-size="10" fill="#8b949e">INK, HALFTONE &amp; CUT-IN &#183; FAN ART WITH CREDIT</text>
</svg>'''

(A / "cover-editorial.svg").write_text(cover, encoding="utf-8")

roster = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 430" width="1200" height="430" role="img" aria-label="Gohan, Cell, Vegeta and Vegito breaking out of ink frames">
{COMMON}
<rect width="1200" height="430" fill="#06080d"/>
<rect width="1200" height="430" fill="url(#halftone)"/>
<rect width="1200" height="430" filter="url(#inknoise)" opacity="0.05"/>
<text x="44" y="52" font-family="{DISPLAY}" font-size="34" fill="#f2ead9">SSB ROSTER</text>
<text x="44" y="76" font-family="{MONO}" font-size="11" letter-spacing="2" fill="#f0b429">TAG 45 / FOUR SAIYANS / ONE FORM</text>
<text x="1156" y="52" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="19" fill="#8b949e">breaking the frame</text>
'''
for i, (uri, (_, label)) in enumerate(zip(ICON_URIS, ICONS)):
    x = 36 + i * 291
    roster += f'''
<g>
<rect x="{x}" y="116" width="268" height="250" fill="#0b1018" stroke="#f2ead9" stroke-width="3"/>
<rect x="{x + 6}" y="122" width="256" height="238" fill="none" stroke="#f0b429" stroke-opacity="0.7" stroke-width="1.5"/>
<rect x="{x}" y="332" width="268" height="34" fill="#f2ead9"/>
<text x="{x + 12}" y="356" font-family="{DISPLAY}" font-size="21" fill="#06080d">{label}</text>
<text x="{x + 256}" y="356" text-anchor="end" font-family="{MONO}" font-size="11" fill="#06080d">SSB</text>
<g class="drift" style="animation-delay:-{i * 1.1}s" filter="url(#hardshadow)">
<image href="{uri}" x="{x + 12}" y="64" width="244" height="244" preserveAspectRatio="xMidYMax meet"/>
</g>
</g>'''
roster += f'''<text x="44" y="412" font-family="{MONO}" font-size="10" fill="#8b949e">ART: DRAGON BALL LEGENDS / DBLEGENDS.NET &#183; FAN USE WITH CREDIT</text></svg>'''
(A / "roster-editorial.svg").write_text(roster, encoding="utf-8")

for name in ("cover-editorial.svg", "roster-editorial.svg"):
    print(name, (A / name).stat().st_size)
