"""Cinematic SSB hero: seven-layer frame-breaking composition.

Layers: background -> frame/geometric -> clipped character inside frame ->
foreground cutout outside frame -> aura/lighting -> particles/sparks ->
dedicated metadata panel. The two character layers reference the SAME <image>
with inverse clip paths, so registration is exact (no seams).

The <!--LIVE:START--> ... <!--LIVE:END--> block is injected by render_hero.py
from generated/snapshot.json; if never injected, the placeholder stays complete.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"


def uri(path: Path) -> str:
    return "data:image/webp;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


vegito = uri(A / "characters" / "cut_554.webp")
DISPLAY = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"
ICE, SKY, CYAN, BLUE, BRIGHT, SLATE = "#e6f1ff", "#79c0ff", "#39c5ff", "#1f6feb", "#58a6ff", "#8b949e"
NAVY, PANEL, PANEL2 = "#080b12", "#0d1424", "#0a1220"

DEFS = f"""<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.16"/></pattern>
<filter id="inknoise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="7" dy="9" stdDeviation="0" flood-color="#000000" flood-opacity="0.85"/></filter>
<radialGradient id="aurag" cx="50%" cy="42%" r="60%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.52"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.25"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<clipPath id="inFrame"><rect x="560" y="16" width="390" height="400"/></clipPath>
<clipPath id="outFrame"><path clip-rule="evenodd" d="M0,0 H1200 V520 H0 Z M560,16 H950 V416 H560 Z"/></clipPath>
<image id="vegito" href="{vegito}" x="540" y="-120" width="430" height="925" preserveAspectRatio="xMidYMid meet"/>
<style><![CDATA[
@keyframes drift {{ 0%,100% {{ transform:translate(0,0); }} 50% {{ transform:translate(5px,-7px); }} }}
@keyframes flicker {{ 0%,100% {{ opacity:1; }} 48% {{ opacity:0.82; }} 52% {{ opacity:1; }} }}
@keyframes aurapulse {{ 0%,100% {{ opacity:0.72; }} 50% {{ opacity:1; }} }}
@keyframes floaty {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(-9px); }} }}
@keyframes sweep {{ 0% {{ transform:translateY(-20px); }} 100% {{ transform:translateY(400px); }} }}
.drift {{ animation:drift 9s ease-in-out infinite; }}
.flick {{ animation:flicker 4.2s ease-in-out infinite; }}
.aura {{ animation:aurapulse 5.5s ease-in-out infinite; }}
.floaty {{ animation:floaty 7s ease-in-out infinite; }}
.sweep {{ animation:sweep 6.5s linear infinite; }}
@media (prefers-reduced-motion: reduce) {{ .drift,.flick,.aura,.floaty,.sweep {{ animation:none !important; }} }}
]]></style>
</defs>"""

PARTICLES = [
    (512, 94, 2.0, 0.0), (540, 40, 1.6, 1.1), (985, 82, 2.2, 0.5),
    (1020, 240, 1.7, 2.0), (540, 300, 1.8, 3.1), (990, 360, 2.1, 1.6),
    (620, 410, 1.5, 2.5), (970, 18, 1.7, 0.9),
]
particles = "\n".join(
    f'<circle class="floaty" style="animation-delay:-{d}s" cx="{cx}" cy="{cy}" r="{r}" '
    f'fill="{"#79c0ff" if i % 2 else "#39c5ff"}" opacity="0.8"/>'
    for i, (cx, cy, r, d) in enumerate(PARTICLES)
)
bolts = "\n".join(
    f'<path class="flick" style="animation-delay:-{d}s" d="{p}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.75"/>'
    for p, d in [
        ("M500,30 L516,78 L502,86 L522,128", 0.0),
        ("M1000,40 L988,84 L1002,92 L986,132", 1.4),
        ("M470,180 L486,214 L474,222 L492,252", 2.1),
    ]
)

LIVE_PLACEHOLDER = f'''<g id="live-bar">
<rect x="520" y="486" width="652" height="28" fill="{PANEL2}" stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1"/>
<text x="532" y="505" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{CYAN}">STREAK &#183; &#8212;</text>
<text x="700" y="505" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{SKY}">30D &#183; &#8212;</text>
<text x="864" y="505" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{ICE}">LAST PUSH &#183; &#8212;</text>
<text x="1160" y="505" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">LIVE</text>
</g>'''

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 520" width="1200" height="520" role="img" aria-label="Rey — SSB Vegito breaking the frame, cinematic blue energy, live GitHub status">
{DEFS}
<!-- L1 background -->
<rect width="1200" height="520" fill="{NAVY}"/>
<rect width="1200" height="520" fill="url(#halftone)"/>
<rect width="1200" height="520" filter="url(#inknoise)" opacity="0.05"/>
<g stroke="{BLUE}" stroke-opacity="0.4" stroke-width="2"><path d="M1200,18 L840,18 M1200,56 L790,56 M1200,94 L750,94 M1200,470 L800,470"/></g>

<!-- L2 frame + geometric ornaments -->
<rect x="44" y="70" width="400" height="300" fill="{PANEL}" transform="rotate(-2 44 70)"/>
<rect x="44" y="70" width="400" height="300" fill="none" stroke="{BRIGHT}" stroke-width="3" transform="rotate(-2 44 70)"/>
<g transform="rotate(-2 44 70)">
<text x="76" y="186" font-family="{DISPLAY}" font-size="116" fill="{ICE}">REY</text>
<rect x="76" y="204" width="220" height="5" fill="{CYAN}"/>
<text x="76" y="242" font-family="{MONO}" font-size="14" fill="{SKY}">EMBEDDED / WEB / AI TOOLING</text>
<text x="76" y="298" font-family="{SERIF}" font-size="18" font-style="italic" fill="#9fb7d8">Still building.</text>
<text x="76" y="334" font-family="{MONO}" font-size="10" fill="{SLATE}">MRAIHAN-XXL &#183; PROFILE 2026</text>
</g>
<rect x="560" y="16" width="390" height="400" fill="{PANEL2}"/>
<rect x="566" y="22" width="378" height="388" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<path d="M560,64 L560,16 L608,16 M902,16 L950,16 L950,64 M560,368 L560,416 L608,416 M902,416 L950,416 L950,368" fill="none" stroke="{CYAN}" stroke-width="4"/>
<text x="1164" y="150" text-anchor="end" font-family="{DISPLAY}" font-size="140" fill="none" stroke="{CYAN}" stroke-opacity="0.3" stroke-width="2">VEGITO</text>

<!-- L5a atmosphere behind character -->
<ellipse cx="770" cy="210" rx="260" ry="210" fill="url(#aurag)" class="aura"/>
{bolts}
<rect class="sweep" x="566" y="22" width="378" height="2" fill="{CYAN}" opacity="0.25" clip-path="url(#inFrame)"/>

<!-- L3 character clipped INSIDE the frame -->
<g filter="url(#hardshadow)" clip-path="url(#inFrame)" class="drift"><use href="#vegito"/></g>
<!-- L4 SAME character, clipped OUTSIDE the frame: perfect registration, natural break -->
<g filter="url(#hardshadow)" clip-path="url(#outFrame)" class="drift"><use href="#vegito"/></g>

<!-- L6 foreground particles and sparks -->
{particles}

<!-- L7 dedicated metadata area (clear of the silhouette) -->
<rect x="28" y="430" width="1144" height="88" fill="{NAVY}" fill-opacity="0.92"/>
<rect x="28" y="430" width="1144" height="1.5" fill="{CYAN}" fill-opacity="0.65"/>
<text x="44" y="460" font-family="{DISPLAY}" font-size="26" fill="{ICE}">SUPER SAIYAN GOD SS VEGITO</text>
<rect x="44" y="470" width="52" height="24" fill="{NAVY}" stroke="{BLUE}" stroke-width="2"/>
<text x="70" y="487" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{CYAN}">UL</text>
<text x="108" y="487" font-family="{MONO}" font-size="12" fill="{SKY}">DBL61-01U &#183; ULTRA &#183; MAIN IDENTITY</text>
<!--LIVE:START-->
{LIVE_PLACEHOLDER}
<!--LIVE:END-->
</svg>'''

out = A / "cover-editorial.svg"
out.write_text(cover, encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
