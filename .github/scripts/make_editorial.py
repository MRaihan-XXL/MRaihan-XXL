"""Cinematic hero with genuine out-of-bounds frame occlusion.

Composition order:
  L1 background / identity panel
  L2 architectural frame BEHIND character (full frame + ghost word)
  L3 character clipped INSIDE frame (same source image)
  L4 SAME character clipped OUTSIDE frame (perfect registration)
  L5 foreground frame SHARDS + cast shadow occluding the character (3D pop-out)
  L6 aura, lightning, particles, rim light
  L7 dedicated metadata panel + live strip markers

The full hair is inside the canvas (image y >= 8). Frame shards are intentional
occluders, not accidental crops. Static composition is complete without motion.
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
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="10" dy="12" stdDeviation="0" flood-color="#000000" flood-opacity="0.88"/></filter>
<filter id="softshadow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
<radialGradient id="aurag" cx="50%" cy="42%" r="60%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.55"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.26"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<linearGradient id="shard" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1f6feb"/><stop offset="100%" stop-color="#0a1220"/></linearGradient>
<clipPath id="inFrame"><rect x="570" y="70" width="380" height="400"/></clipPath>
<clipPath id="outFrame"><path clip-rule="evenodd" d="M0,0 H1200 V560 H0 Z M570,70 H950 V470 H570 Z"/></clipPath>
<image id="vegito" href="{vegito}" x="556" y="40" width="381" height="820" preserveAspectRatio="xMidYMid meet"/>
<style><![CDATA[
@keyframes drift {{ 0%,100% {{ transform:translate(0,0); }} 50% {{ transform:translate(4px,-6px); }} }}
@keyframes flicker {{ 0%,100% {{ opacity:1; }} 48% {{ opacity:0.82; }} 52% {{ opacity:1; }} }}
@keyframes aurapulse {{ 0%,100% {{ opacity:0.7; }} 50% {{ opacity:1; }} }}
@keyframes floaty {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(-9px); }} }}
@keyframes sweep {{ 0% {{ transform:translateY(70px); }} 100% {{ transform:translateY(470px); }} }}
@keyframes bob {{ 0%,100% {{ transform:translateY(0) scale(1); }} 50% {{ transform:translateY(-4px) scale(1.006); }} }}
@keyframes dash {{ to {{ stroke-dashoffset:-160; }} }}
@keyframes shard {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(2px); }} }}
.drift {{ animation:drift 9s ease-in-out infinite; }}
.flick {{ animation:flicker 4.2s ease-in-out infinite; }}
.aura {{ animation:aurapulse 5.5s ease-in-out infinite; }}
.floaty {{ animation:floaty 7s ease-in-out infinite; }}
.sweep {{ animation:sweep 6.5s linear infinite; }}
.bob {{ animation:bob 6.4s ease-in-out infinite; transform-origin:770px 300px; }}
.arc {{ animation:dash 3.2s linear infinite; }}
.shard {{ animation:shard 5.5s ease-in-out infinite; }}
@media (prefers-reduced-motion: reduce) {{ .drift,.flick,.aura,.floaty,.sweep,.bob,.arc,.shard {{ animation:none !important; }} }}
]]></style>
</defs>"""

particles = "\n".join(
    f'<circle class="floaty" cx="{cx}" cy="{cy}" r="{r}" '
    f'fill="{"#79c0ff" if i % 2 else "#39c5ff"}" opacity="0.8">'
    f'<animateTransform attributeName="transform" type="translate" values="0 0; 0 -9; 0 0" '
    f'dur="{6.0 + (i % 4) * 0.5}s" begin="-{d}s" repeatCount="indefinite"/></circle>'
    for i, (cx, cy, r, d) in enumerate([
        (520, 110, 2.0, 0.0), (548, 52, 1.6, 1.1), (995, 96, 2.2, 0.5),
        (1040, 250, 1.7, 2.0), (528, 340, 1.8, 3.1), (1002, 388, 2.1, 1.6),
        (618, 450, 1.5, 2.5), (972, 28, 1.7, 0.9), (705, 30, 1.9, 1.8),
    ])
)
bolts = "\n".join(
    f'<path class="flick" d="{p}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.72">'
    f'<animate attributeName="opacity" values="1;0.8;1;0.86;1" dur="{3.8 + d}s" repeatCount="indefinite"/></path>'
    for p, d in [
        ("M505,40 L521,88 L507,96 L527,138", 0.0),
        ("M1010,44 L998,88 L1012,96 L996,136", 0.5),
        ("M462,196 L478,230 L466,238 L484,268", 1.1),
    ]
)

LIVE = f'''<g id="live-bar">
<rect x="520" y="526" width="652" height="28" fill="{PANEL2}" stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1"/>
<text x="532" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{CYAN}">STREAK &#183; &#8212;</text>
<text x="700" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{SKY}">30D &#183; &#8212;</text>
<text x="864" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{ICE}">LAST PUSH &#183; &#8212;</text>
<text x="1160" y="545" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">LIVE</text>
</g>'''

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" width="1200" height="560" role="img" aria-label="Rey — SSB Vegito emerging through a blue architectural frame, foreground shards occluding the character, live GitHub status">
{DEFS}
<!-- L1 background -->
<rect width="1200" height="560" fill="{NAVY}"/>
<rect width="1200" height="560" fill="url(#halftone)"/>
<rect width="1200" height="560" filter="url(#inknoise)" opacity="0.05"/>
<g stroke="{BLUE}" stroke-opacity="0.4" stroke-width="2"><path d="M1200,18 L840,18 M1200,58 L790,58 M1200,98 L750,98 M1200,510 L800,510"/></g>
<rect x="44" y="86" width="400" height="300" fill="{PANEL}" transform="rotate(-2 44 86)"/>
<rect x="44" y="86" width="400" height="300" fill="none" stroke="{BRIGHT}" stroke-width="3" transform="rotate(-2 44 86)"/>
<g transform="rotate(-2 44 86)">
<text x="76" y="200" font-family="{DISPLAY}" font-size="116" fill="{ICE}">REY</text>
<rect x="76" y="218" width="220" height="5" fill="{CYAN}"/>
<text x="76" y="256" font-family="{MONO}" font-size="14" fill="{SKY}">EMBEDDED / WEB / AI TOOLING</text>
<text x="76" y="312" font-family="{SERIF}" font-size="18" font-style="italic" fill="#9fb7d8">Still building.</text>
<text x="76" y="348" font-family="{MONO}" font-size="10" fill="{SLATE}">MRAIHAN-XXL &#183; PROFILE 2026</text>
</g>

<!-- L2 frame BEHIND the character -->
<rect x="570" y="70" width="380" height="400" fill="{PANEL2}"/>
<rect x="576" y="76" width="368" height="388" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<text x="1170" y="170" text-anchor="end" font-family="{DISPLAY}" font-size="140" fill="none" stroke="{CYAN}" stroke-opacity="0.3" stroke-width="2">VEGITO</text>
<ellipse cx="770" cy="230" rx="250" ry="210" fill="url(#aurag)" class="aura" opacity="0.7">
<animate attributeName="opacity" values="0.7;1;0.7" dur="5.5s" repeatCount="indefinite"/></ellipse>
{bolts}
<path class="arc" d="M588,340 C650,438 900,438 962,296" fill="none" stroke="{CYAN}" stroke-width="3" stroke-opacity="0.5" stroke-dasharray="80 40">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="3.2s" repeatCount="indefinite"/></path>
<path class="arc" d="M612,126 C700,52 890,62 952,182" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-opacity="0.55" stroke-dasharray="60 50">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="4.4s" begin="-1.6s" repeatCount="indefinite"/></path>
<rect class="sweep" x="576" y="76" width="368" height="2" fill="{CYAN}" opacity="0.25" clip-path="url(#inFrame)">
<animateTransform attributeName="transform" type="translate" values="0 70;0 470" dur="6.5s" repeatCount="indefinite"/></rect>

<!-- L3 inside frame / L4 outside frame: same registered image -->
<g class="bob">
<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="6.4s" repeatCount="indefinite"/>
<g filter="url(#hardshadow)" clip-path="url(#inFrame)" class="drift"><use href="#vegito"/></g>
<g filter="url(#hardshadow)" clip-path="url(#outFrame)" class="drift"><use href="#vegito"/></g>
</g>

<!-- cast shadow: character pressing through the frame -->
<path d="M600,452 L900,452 L930,484 L560,484 Z" fill="#000000" opacity="0.55" filter="url(#softshadow)"/>

<!-- L5 foreground frame shards: visible occlusion of the character -->
<rect class="shard" x="570" y="70" width="380" height="12" fill="url(#shard)" stroke="{CYAN}" stroke-width="2"/>
<rect class="shard" style="animation-delay:-1.9s" x="570" y="461" width="210" height="9" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<rect class="shard" style="animation-delay:-0.8s" x="941" y="70" width="9" height="150" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<path class="arc" d="M556,392 C620,470 880,472 968,380" fill="none" stroke="{ICE}" stroke-width="2" stroke-opacity="0.35" stroke-dasharray="48 62">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="3.6s" begin="-2.3s" repeatCount="indefinite"/></path>
<rect x="570" y="70" width="11" height="46" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<rect x="940" y="70" width="10" height="46" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<path d="M570,79 L950,79 M570,470 L780,470 M950,220 L950,470" fill="none" stroke="{ICE}" stroke-opacity="0.35" stroke-width="1"/>
<path d="M570,64 L570,70 L596,70 M950,70 L950,96 M570,470 L570,444" fill="none" stroke="{CYAN}" stroke-width="4"/>

<!-- L6 foreground sparks -->
{particles}

<!-- L7 dedicated metadata panel (clear of the silhouette) -->
<rect x="28" y="484" width="1144" height="76" fill="{NAVY}" fill-opacity="0.94"/>
<rect x="28" y="484" width="1144" height="1.5" fill="{CYAN}" fill-opacity="0.65"/>
<text x="44" y="515" font-family="{DISPLAY}" font-size="26" fill="{ICE}">SUPER SAIYAN GOD SS VEGITO</text>
<rect x="44" y="524" width="52" height="24" fill="{NAVY}" stroke="{BLUE}" stroke-width="2"/>
<text x="70" y="541" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{CYAN}">UL</text>
<text x="108" y="541" font-family="{MONO}" font-size="12" fill="{SKY}">DBL61-01U &#183; ULTRA &#183; MAIN IDENTITY</text>
<!--LIVE:START-->
{LIVE}
<!--LIVE:END-->
</svg>'''

out = A / "cover-editorial.svg"
out.write_text(cover, encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
