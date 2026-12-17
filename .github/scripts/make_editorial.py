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
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
PARTS = A / "characters" / "parts"
LAYOUT = json.loads((PARTS / "parts_layout.json").read_text(encoding="utf-8"))


def uri(path: Path, mime: str = "image/webp") -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


DISPLAY = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"
ICE, SKY, CYAN, BLUE, BRIGHT, SLATE = "#e6f1ff", "#79c0ff", "#39c5ff", "#1f6feb", "#58a6ff", "#8b949e"
NAVY, PANEL, PANEL2 = "#080b12", "#0d1424", "#0a1220"

# full original artwork geometry inside the hero canvas
SX, SY, SW = 530, 10, 500
S = SW / 629  # source cutout width
AURA_X, AURA_Y, AURA_W = 520, 15, 520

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
<radialGradient id="aurag" cx="50%" cy="42%" r="60%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.55"/><stop offset="55%" stop-color="#12305f" stop-opacity="0.26"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<linearGradient id="shard" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1f6feb"/><stop offset="100%" stop-color="#0a1220"/></linearGradient>
<clipPath id="inFrame"><rect x="648" y="112" width="292" height="348"/></clipPath>
<clipPath id="outFrame"><path clip-rule="evenodd" d="M0,0 H1200 V560 H0 Z M648,112 H940 V460 H648 Z"/></clipPath>
{''.join(part_defs)}
<style><![CDATA[
@keyframes flicker {{ 0%,100% {{ opacity:1; }} 48% {{ opacity:0.82; }} 52% {{ opacity:1; }} }}
@keyframes floaty {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(-9px); }} }}
@keyframes dash {{ to {{ stroke-dashoffset:-160; }} }}
.flick {{ animation:flicker 4.2s ease-in-out infinite; }}
.floaty {{ animation:floaty 7s ease-in-out infinite; }}
.arc {{ animation:dash 3.2s linear infinite; }}
@media (prefers-reduced-motion: reduce) {{ .flick,.floaty,.arc {{ animation:none !important; }} }}
]]></style>
</defs>"""

particles = "\n".join(
    f'<circle class="floaty" cx="{cx}" cy="{cy}" r="{r}" fill="{"#79c0ff" if i % 2 else "#39c5ff"}" opacity="0.8">'
    f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" '
    f'dur="6.4s" begin="-{d}s" repeatCount="indefinite"/></circle>'
    for i, (cx, cy, r, d) in enumerate([
        (520, 90, 2.0, 0.0), (590, 40, 1.6, 1.1), (1060, 84, 2.2, 0.5),
        (1110, 250, 1.7, 2.0), (520, 360, 1.8, 3.1), (1080, 400, 2.1, 1.6),
        (620, 460, 1.5, 2.5), (1020, 28, 1.7, 0.9), (760, 24, 1.9, 1.8),
        (1140, 460, 1.4, 2.2), (560, 210, 1.5, 3.0), (1040, 480, 1.6, 1.3)
    ])
)
bolts = "\n".join(
    f'<path class="flick" d="{p}" fill="none" stroke="{CYAN}" stroke-width="2" stroke-opacity="0.72">'
    f'<animate attributeName="opacity" values="1;0.8;1;0.86;1" dur="6.4s" begin="-{d}s" repeatCount="indefinite"/></path>'
    for p, d in [
        ("M590,26 L610,72 L594,82 L616,124", 0.0),
        ("M1090,30 L1074,78 L1090,90 L1072,132", 0.5),
        ("M520,190 L540,230 L526,242 L546,280", 1.1)
    ]
)

# articulated body: each <use> is one registered original-alpha layer
CHAR = f'''<g filter="url(#hardshadow)">
<g><animateTransform attributeName="transform" type="translate" values="0 0;-1 0;-2 1;-1 0;0 0" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" begin="-0.3s" repeatCount="indefinite"/><use href="#veg_legs"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;1 -1;2 -2;1 -1;0 0" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" repeatCount="indefinite"/><use href="#veg_lower_body"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 -4;0 -2;0 0" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="rotate" values="0 790 330;-0.45 790 330;0.8 790 330;0.3 790 330;0 790 330" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" additive="sum" dur="6.4s" repeatCount="indefinite"/><use href="#veg_torso"/></g>
<g><animateTransform attributeName="transform" type="rotate" values="0 695 120;-1.1 695 120;1.5 695 120;0.5 695 120;0 695 120" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" begin="-0.2s" repeatCount="indefinite"/><use href="#veg_arm_left"/></g>
<g><animateTransform attributeName="transform" type="translate" values="0 0;3 -2;6 -4;3 -2;0 0" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" begin="-0.6s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="rotate" values="0 900 300;-0.8 900 300;1.6 900 300;0.5 900 300;0 900 300" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" additive="sum" dur="6.4s" repeatCount="indefinite"/><use href="#veg_arm_hands"/></g>
<g><animateTransform attributeName="transform" type="rotate" values="0 860 190;-0.9 860 190;1.2 860 190;0.4 860 190;0 860 190" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" begin="-0.4s" repeatCount="indefinite"/><use href="#veg_hair_head"/></g>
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
<path d="M648,112 L910,112 L940,142 L940,430 L910,460 L648,460 Z" fill="{PANEL2}"/>
<path d="M656,120 L902,120 L932,150 L932,422 L902,452 L656,452 Z" fill="none" stroke="{CYAN}" stroke-opacity="0.7" stroke-width="1.5"/>
<text x="1170" y="170" text-anchor="end" font-family="{DISPLAY}" font-size="140" fill="none" stroke="{CYAN}" stroke-opacity="0.3" stroke-width="2">VEGITO</text>
<ellipse cx="790" cy="275" rx="310" ry="270" fill="url(#aurag)" opacity="0.7">
<animate attributeName="opacity" values="0.7;1;0.7" dur="6.4s" repeatCount="indefinite"/></ellipse>
<g transform="translate(790 275)"><g><animateTransform attributeName="transform" type="scale" values="0.90;1.04;1.10;1.02;0.90" keyTimes="0;0.25;0.5;0.75;1" keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" calcMode="spline" dur="6.4s" repeatCount="indefinite"/><image href="{aura_uri}" x="-260" y="-260" width="520" height="520" opacity="0.45" filter="url(#auraglow)"><animate attributeName="opacity" values="0.30;0.56;0.72;0.50;0.30" keyTimes="0;0.25;0.5;0.75;1" dur="6.4s" repeatCount="indefinite"/></image></g></g>
{bolts}
<path class="arc" d="M588,340 C650,438 900,438 962,296" fill="none" stroke="{CYAN}" stroke-width="3" stroke-opacity="0.5" stroke-dasharray="80 40">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="3.2s" repeatCount="indefinite"/></path>
<path class="arc" d="M612,126 C700,52 890,62 952,182" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-opacity="0.55" stroke-dasharray="60 50">
<animate attributeName="stroke-dashoffset" from="0" to="-160" dur="6.4s" begin="-1.6s" repeatCount="indefinite"/></path>
<rect class="arc" x="576" y="76" width="368" height="2" fill="{CYAN}" opacity="0.25" clip-path="url(#inFrame)">
<animateTransform attributeName="transform" type="translate" values="0 70;0 470" dur="6.4s" repeatCount="indefinite"/></rect>

<!-- L4/L5 registered articulated character: inside + outside frame -->
<g clip-path="url(#inFrame)">{CHAR}</g>
<g clip-path="url(#outFrame)">{CHAR}</g>

<!-- L7 cast/contact shadows -->
<path d="M590,448 L920,448 L972,500 L552,500 Z" fill="#000000" opacity="0.60" filter="url(#softshadow)"/>
<path d="M930,365 L1040,338 L1062,396 L954,430 Z" fill="#000000" opacity="0.52" filter="url(#softshadow)"/>

<!-- L6 extreme foreground frame fragments occluding the character -->
<path d="M648,112 H780 L762,128 H648 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="2"/>
<path d="M910,112 H940 V252 L924,236 L930,192 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="2"/>
<path d="M648,424 L668,444 H810 L792,460 H648 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.8"/>
<path d="M882,460 L904,440 L940,452 V460 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<path d="M648,112 H660 V188 L648,176 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5"/>
<path d="M648,286 H724 L712,298 H648 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5" opacity="0.95"/>
<path d="M888,420 H940 L926,434 H888 Z" fill="url(#shard)" stroke="{CYAN}" stroke-width="1.5" opacity="0.95"/>
<path d="M648,120 L940,120 M648,452 L812,452 M940,252 L940,452" fill="none" stroke="{ICE}" stroke-opacity="0.35" stroke-width="1"/>
<path d="M648,98 L648,112 L676,112 M940,112 L940,140 M648,460 L648,432" fill="none" stroke="{CYAN}" stroke-width="4"/>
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
