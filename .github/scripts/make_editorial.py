"""Vegito hero: articulated original parts + extreme out-of-bounds compositing.

All character pixels come from the original transparent DBL61-01U cutout,
partitioned into six registered alpha layers (assets/characters/parts/).
The aura is the original scene5_oura_01 Spine sprite. Layer registration is
exact: every part is placed by its source-alpha bounding box with the same
scale as the original artwork. SMIL drives subtle independent motion; CSS
keyframes remain only as a fallback for inline SVG viewing.

Live strip markers are injected by render_hero.py and must survive regeneration.
"""
import base64
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
PARTS = A / "characters" / "parts"
LAYOUT = json.loads((PARTS / "parts_layout.json").read_text(encoding="utf-8"))


def uri(path: Path, mime: str = "image/webp") -> str:
    raw = path.read_bytes()
    if mime == "image/webp" and path.suffix.lower() == ".webp":
        # Keep the six original-alpha layers but avoid a multi-megabyte README hero.
        with Image.open(path) as source:
            buffer = io.BytesIO()
            source.convert("RGBA").save(
                buffer, format="WEBP", quality=89, alpha_quality=100, method=6, exact=True
            )
            raw = buffer.getvalue()
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


DISPLAY = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"
ICE, SKY, CYAN, BLUE, BRIGHT, SLATE = "#e6f1ff", "#79c0ff", "#39c5ff", "#1f6feb", "#58a6ff", "#8b949e"
NAVY, PANEL, PANEL2 = "#080b12", "#0d1424", "#0a1220"

# full original artwork geometry inside the hero canvas
SX, SY, SW = 535, 42, 430
S = SW / 629  # source cutout width
AURA_X, AURA_Y, AURA_W = 500, 5, 510

part_defs = []
for name, meta in LAYOUT.items():
    l, t, r, b = meta["bbox"]
    part_defs.append(
        f'<image id="veg_{name}" href="{uri(PARTS / f"veg_{name}.webp")}" '
        f'x="{SX + l * S:.1f}" y="{SY + t * S:.1f}" '
        f'width="{(r - l) * S:.1f}" height="{(b - t) * S:.1f}" preserveAspectRatio="none"/>'
    )
aura_uri = uri(PARTS / "veg_aura.webp")

DEFS = f"""<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.16"/></pattern>
<filter id="inknoise"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
<filter id="hardshadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="10" dy="12" stdDeviation="0" flood-color="#000000" flood-opacity="0.88"/></filter>
<filter id="softshadow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="auraglow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="12" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="aurag" cx="50%" cy="42%" r="60%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.68"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.26"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<linearGradient id="shard" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1f6feb"/><stop offset="100%" stop-color="#0a1220"/></linearGradient>
<clipPath id="inFrame"><rect x="570" y="70" width="380" height="400"/></clipPath>
<clipPath id="outFrame"><path clip-rule="evenodd" d="M0,0 H1200 V560 H0 Z M570,70 H950 V470 H570 Z"/></clipPath>\n<clipPath id="heroPopout"><path d="M520,24 H990 V422 L930,450 H650 L520,350 Z"/></clipPath>
{''.join(part_defs)}
<style><![CDATA[
@keyframes flicker {{ 0%,100% {{ opacity:1; }} 48% {{ opacity:0.82; }} 52% {{ opacity:1; }} }}
@keyframes floaty {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(-9px); }} }}\n.hero-motion {{ display:inline; }}\n.hero-static {{ display:none; }}
@keyframes dash {{ to {{ stroke-dashoffset:-160; }} }}
.flick {{ animation:flicker 4.2s ease-in-out infinite; }}
.floaty {{ animation:floaty 7s ease-in-out infinite; }}
.arc {{ animation:dash 3.2s linear infinite; }}
@media (prefers-reduced-motion: reduce) {{ .hero-motion {{ display:none !important; }} .hero-static {{ display:inline !important; }} .flick,.floaty,.arc {{ animation:none !important; }} }}
]]></style>
</defs>"""

particles = "\n".join(
    f'<circle class="floaty" cx="{cx}" cy="{cy}" r="{r}" fill="{"#79c0ff" if i % 2 else "#39c5ff"}" opacity="0.8">'
    f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" '
    f'dur="6.4s" begin="-{d}s" repeatCount="indefinite"/></circle>'
    for i, (cx, cy, r, d) in enumerate([
        (520, 110, 2.0, 0.0), (548, 52, 1.6, 1.1), (995, 96, 2.2, 0.5),
        (1040, 250, 1.7, 2.0), (528, 340, 1.8, 3.1), (1002, 388, 2.1, 1.6),
        (618, 450, 1.5, 2.5), (972, 28, 1.7, 0.9), (705, 30, 1.9, 1.8),
    ])
)
bolts = "\n".join(
    f'<path class="flick" d="{p}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.72">'
    f'<animate attributeName="opacity" values="1;0.8;1;0.86;1" dur="6.4s" begin="-{d}s" repeatCount="indefinite"/></path>'
    for p, d in [
        ("M505,40 L521,88 L507,96 L527,138", 0.0),
        ("M1010,44 L998,88 L1012,96 L996,136", 0.5),
        ("M462,196 L478,230 L466,238 L484,268", 1.1),
    ]
)

# articulated body: each <use> is one registered original-alpha layer
CHAR = f'''<g class="hero-depth-echo" transform="translate(7 11)" opacity="0.34" filter="url(#softshadow)">{''.join(part_defs)}</g>
<g filter="url(#hardshadow)">
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 4.2;0 0" dur="5.6s" begin="-1.1s" repeatCount="indefinite"/><use href="#veg_legs"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;3.4 0;0 0" dur="5.4s" begin="-0.4s" repeatCount="indefinite"/><use href="#veg_lower_body"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4.4;0 0" dur="5.8s" begin="-0.8s" repeatCount="indefinite"/><use href="#veg_torso"/></g>
<g><animateTransform attributeName="transform" type="rotate" values="-3.0 725 131;3.0 725 131;-3.0 725 131" dur="5.2s" begin="-0.2s" repeatCount="indefinite"/><use href="#veg_arm_left"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;6.0 -3.5;0 0" dur="5.6s" begin="-0.6s" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="rotate" values="-2.6 871 355;2.6 871 355;-2.6 871 355" dur="5.6s" additive="sum" repeatCount="indefinite"/><use href="#veg_arm_hands"/></g>
<g><animateTransform attributeName="transform" type="rotate" values="-2.4 829 222;2.4 829 222;-2.4 829 222" dur="5.8s" begin="-0.4s" repeatCount="indefinite"/><use href="#veg_hair_head"/></g>
</g>'''

LIVE = f'''<g id="live-bar">
<rect x="520" y="526" width="652" height="28" fill="{PANEL2}" stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1"/>
<text x="532" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{CYAN}">STREAK &#183; &#8212;</text>
<text x="700" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{SKY}">30D &#183; &#8212;</text>
<text x="864" y="545" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{ICE}">LAST PUSH &#183; &#8212;</text>
<text x="1160" y="545" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">LIVE</text>
</g>'''

cover = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" width="1200" height="560" role="img" aria-label="Rey — articulated SSB Vegito bursting through a blue architectural frame with original aura, energy arcs and live GitHub status">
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

<!-- L2 environment + L3 rear frame -->
<rect x="570" y="70" width="380" height="400" fill="{PANEL2}"/>
<rect x="576" y="76" width="368" height="388" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<text x="1170" y="170" text-anchor="end" font-family="{DISPLAY}" font-size="140" fill="none" stroke="{CYAN}" stroke-opacity="0.3" stroke-width="2">VEGITO</text>
<ellipse cx="770" cy="230" rx="250" ry="210" fill="url(#aurag)" opacity="0.7">
<animate attributeName="opacity" values="0.7;1;0.7" dur="6.4s" repeatCount="indefinite"/></ellipse>
<image href="{aura_uri}" x="{AURA_X - 28}" y="{AURA_Y - 24}" width="{AURA_W + 56}" height="{AURA_W + 56}" opacity="0.34" filter="url(#softshadow)">
<animate attributeName="opacity" values="0.20;0.48;0.20" dur="4.8s" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="rotate" values="-0.8 755 255;0.8 755 255;-0.8 755 255" dur="5.6s" repeatCount="indefinite"/></image>
<image href="{aura_uri}" x="{AURA_X - 14}" y="{AURA_Y - 10}" width="{AURA_W + 28}" height="{AURA_W + 28}" opacity="0.48" filter="url(#auraglow)">
<animate attributeName="opacity" values="0.42;0.78;0.42" dur="5.2s" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="rotate" values="-1 755 255;1 755 255;-1 755 255" dur="8.4s" repeatCount="indefinite"/></image>
<path d="M550,250 C605,82 890,32 965,220 C1002,312 930,430 798,462 C660,494 546,390 550,250Z" fill="none" stroke="{CYAN}" stroke-width="4" stroke-opacity="0.25" stroke-dasharray="26 18 5 30" filter="url(#auraglow)">
<animate attributeName="stroke-dashoffset" from="0" to="-158" dur="4.2s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0.12;0.46;0.12" dur="5.4s" repeatCount="indefinite"/></path>
<path d="M548,330 C570,250 548,170 608,98 L594,155 L646,92 L633,164 C700,72 820,54 898,110 L865,120 L948,188 L906,178 C970,245 964,326 930,382" fill="none" stroke="{CYAN}" stroke-width="4" stroke-opacity="0.38" stroke-dasharray="18 26" filter="url(#auraglow)">
<animate attributeName="stroke-dashoffset" from="0" to="-176" dur="3.6s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0.18;0.55;0.18" dur="4.8s" repeatCount="indefinite"/></path>
{bolts}
<path class="arc" d="M588,340 C650,438 900,438 962,296" fill="none" stroke="{CYAN}" stroke-width="3" stroke-opacity="0.5" stroke-dasharray="80 40">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="3.2s" repeatCount="indefinite"/></path>
<path class="arc" d="M612,126 C700,52 890,62 952,182" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-opacity="0.55" stroke-dasharray="60 50">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="6.4s" begin="-1.6s" repeatCount="indefinite"/></path>
<rect class="arc" x="576" y="76" width="368" height="2" fill="{CYAN}" opacity="0.25" clip-path="url(#inFrame)">
<animateTransform attributeName="transform" type="translate" values="0 70;0 470" dur="6.4s" repeatCount="indefinite"/></rect>

<!-- L4/L5 registered articulated character: inside + outside frame -->
<g class="hero-motion" clip-path="url(#inFrame)">{CHAR}</g>
<g class="hero-motion" clip-path="url(#outFrame)">{CHAR}</g>
<g class="hero-static" clip-path="url(#inFrame)"><image href="{uri(ROOT / "assets" / "characters" / "cut_554.webp")}" x="{SX}" y="{SY}" width="{SW}" height="{SW * 1353 / 629:.1f}" preserveAspectRatio="none"/></g>
<g class="hero-static" clip-path="url(#outFrame)"><image href="{uri(ROOT / "assets" / "characters" / "cut_554.webp")}" x="{SX}" y="{SY}" width="{SW}" height="{SW * 1353 / 629:.1f}" preserveAspectRatio="none"/></g>

<!-- L7 cast/contact shadows -->
<path d="M600,452 L900,452 L930,484 L560,484 Z" fill="#000000" opacity="0.55" filter="url(#softshadow)"/>
<path d="M884,384 L950,360 L962,396 L900,420 Z" fill="#000000" opacity="0.45" filter="url(#softshadow)"/>

<!-- L6 extreme foreground frame fragments occluding the character -->
<rect x="570" y="70" width="380" height="12" fill="url(#shard)" stroke="{CYAN}" stroke-width="2"/>
<rect x="570" y="461" width="210" height="9" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<rect x="941" y="70" width="9" height="150" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<rect x="570" y="70" width="11" height="46" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<rect x="570" y="300" width="54" height="7" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5" opacity="0.9"/>
<rect x="906" y="430" width="44" height="8" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5" opacity="0.9"/>
<path d="M570,79 L950,79 M570,470 L780,470 M950,220 L950,470" fill="none" stroke="{ICE}" stroke-opacity="0.35" stroke-width="1"/>
<path d="M570,64 L570,70 L596,70 M950,70 L950,96 M570,470 L570,444" fill="none" stroke="{CYAN}" stroke-width="4"/>
<!-- Foreground pop-out: selected head/shoulder/hand pixels sit above the frame. -->
<g class="hero-motion" clip-path="url(#heroPopout)">{CHAR}</g>
<g class="hero-static" clip-path="url(#heroPopout)"><image href="{uri(ROOT / "assets" / "characters" / "cut_554.webp")}" x="{SX}" y="{SY}" width="{SW}" height="{SW * 1353 / 629:.1f}" preserveAspectRatio="none"/></g>
<path class="arc" d="M556,392 C620,470 880,472 968,380" fill="none" stroke="{ICE}" stroke-width="2" stroke-opacity="0.35" stroke-dasharray="48 62">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="3.2s" begin="-2.3s" repeatCount="indefinite"/></path>
{particles}

<!-- L9 identity + live metadata -->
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
