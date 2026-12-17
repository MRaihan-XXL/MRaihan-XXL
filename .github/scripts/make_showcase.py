"""Organic-aura Legends Showcase.

Uses verified transparent cutouts and builds original, character-specific
energy choreography around them. No generic circles, zig-zag stickers or
pretend limb segmentation: full-body cutouts receive restrained pose motion;
true joint articulation is reserved for separately segmented source layers.
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "generated"
GEN.mkdir(exist_ok=True)

DISPLAY = "Impact, 'Bahnschrift Condensed', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"
ICE, SKY, CYAN, BLUE, BRIGHT, SLATE = "#e6f1ff", "#79c0ff", "#39c5ff", "#1f6feb", "#58a6ff", "#8b949e"
NAVY, PANEL, PANEL2 = "#080b12", "#0d1424", "#0a1220"
RARITY = {"ULTRA": ("UL", BLUE), "LEGEND": ("LR", CYAN)}

def uri(path: Path) -> str:
    return "data:image/webp;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

data = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
supports = [c for c in data["characters"] if c["role"] == "support"]
assert len(supports) == 8, "showcase requires exactly eight supporting characters"
assert sum(c["rarity"] == "ULTRA" for c in supports) == 4
assert sum(c["rarity"] == "LEGEND" for c in supports) == 4

DEFS = """<defs>
<pattern id="grain" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="0.8" fill="#79c0ff" opacity="0.10"/></pattern>
<radialGradient id="field"><stop offset="0" stop-color="#18304c" stop-opacity=".66"/><stop offset=".62" stop-color="#0d1424" stop-opacity=".20"/><stop offset="1" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<filter id="auraBlur" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="auraSoft" x="-45%" y="-45%" width="190%" height="190%"><feGaussianBlur stdDeviation="3.5"/></filter>
<filter id="charShadow" x="-55%" y="-45%" width="210%" height="210%"><feGaussianBlur in="SourceAlpha" stdDeviation="7" result="blur"/><feOffset dy="10" dx="3" result="offset"/><feComponentTransfer><feFuncA type="linear" slope=".72"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="frameSheen" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e6f1ff" stop-opacity=".9"/><stop offset=".48" stop-color="#39c5ff" stop-opacity=".15"/><stop offset="1" stop-color="#1f6feb" stop-opacity=".7"/></linearGradient>
</defs>
<style><![CDATA[
@keyframes auraBreathe { 0%,100% { opacity:.25; transform:scale(.97); } 50% { opacity:.62; transform:scale(1.045); } }
@keyframes ribbonTravel { to { stroke-dashoffset:-260; } }
@keyframes ribbonReverse { to { stroke-dashoffset:220; } }
@keyframes particleRise { 0% { opacity:0; transform:translateY(12px) scale(.7); } 20%,80% { opacity:.9; } 100% { opacity:0; transform:translateY(-24px) scale(1.15); } }
@keyframes characterFloat { 0%,100% { transform:translateY(0) rotate(-.15deg); } 50% { transform:translateY(-5px) rotate(.2deg); } }
@keyframes depthPulse { 0%,100% { opacity:.24; } 50% { opacity:.42; } }
@keyframes frameGlint { to { stroke-dashoffset:-120; } }
.aura-field { transform-box:fill-box; transform-origin:center; animation:auraBreathe 5.8s ease-in-out infinite; }
.ribbon-a { animation:ribbonTravel 8s linear infinite; }
.ribbon-b { animation:ribbonReverse 11s linear infinite; }
.character-motion { transform-box:fill-box; transform-origin:center bottom; animation:characterFloat 6.2s ease-in-out infinite; }
.depth-echo { animation:depthPulse 5s ease-in-out infinite; }
.frame-glint { animation:frameGlint 4.6s linear infinite; }
.particle { animation:particleRise 3.8s ease-in-out infinite; }
@media (prefers-reduced-motion:reduce) {
 .aura-field,.ribbon-a,.ribbon-b,.character-motion,.depth-echo,.particle,.frame-glint { animation:none !important; }
}
]]></style>"""

CELL_W, CELL_H, GAP, X0, Y0 = 276, 318, 12, 28, 92
parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 780" width="1200" height="780" role="img" aria-label="Eight Dragon Ball Legends supporting characters with original animated aura and layered frame depth">',
    DEFS,
    f'<rect width="1200" height="780" fill="{NAVY}"/>',
    '<rect width="1200" height="780" fill="url(#grain)"/>',
    f'<text x="28" y="42" font-family="{DISPLAY}" font-size="34" fill="{ICE}">LEGENDS SHOWCASE</text>',
    f'<text x="28" y="63" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">THE CHOSEN EIGHT &#183; 4 ULTRA + 4 LEGEND &#183; DBL IDS VERIFIED</text>',
    f'<text x="1172" y="42" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="17" fill="{SKY}">eight units. no duplicates.</text>',
    f'<line x1="28" y1="74" x2="1172" y2="74" stroke="{BLUE}" stroke-opacity="0.7"/>',
]

for i, c in enumerate(supports):
    row, col = divmod(i, 4)
    x = X0 + col * (CELL_W + GAP)
    y = Y0 + row * (CELL_H + GAP)
    art = uri(ROOT / c["art"])
    code, rarity_color = RARITY[c["rarity"]]
    aura = c.get("aura", CYAN)
    secondary = c.get("aura_secondary", ICE)
    delay = round(i * 0.37, 2)
    cx = x + CELL_W / 2
    aura_paths = [
        (f"M{x+32},{y+226} C{x+5},{y+174} {x+54},{y+142} {x+72},{y+101} C{x+92},{y+62} {x+88},{y+47} {x+119},{y+29}",
         f"M{x+207},{y+38} C{x+247},{y+82} {x+211},{y+124} {x+239},{y+160} C{x+262},{y+189} {x+235},{y+216} {x+218},{y+232}"),
        (f"M{x+42},{y+232} C{x+12},{y+181} {x+88},{y+162} {x+91},{y+115} C{x+94},{y+76} {x+57},{y+57} {x+82},{y+28}",
         f"M{x+225},{y+224} C{x+263},{y+176} {x+198},{y+145} {x+202},{y+104} C{x+207},{y+69} {x+251},{y+55} {x+229},{y+28}"),
        (f"M{x+24},{y+188} C{x+60},{y+150} {x+40},{y+91} {x+99},{y+58} C{x+126},{y+43} {x+142},{y+31} {x+151},{y+18}",
         f"M{x+251},{y+191} C{x+211},{y+156} {x+240},{y+105} {x+183},{y+70} C{x+164},{y+58} {x+153},{y+38} {x+151},{y+18}"),
        (f"M{x+30},{y+226} C{x+65},{y+184} {x+22},{y+139} {x+68},{y+99} C{x+95},{y+76} {x+108},{y+91} {x+124},{y+48}",
         f"M{x+244},{y+226} C{x+209},{y+184} {x+252},{y+139} {x+206},{y+99} C{x+179},{y+76} {x+166},{y+91} {x+150},{y+48}"),
    ][i % 4]

    # Each card has its own organic energy silhouette; no circular backplate.
    # The asymmetric ribbons are deliberately different from the character cutout.
    parts += [
        f'<rect x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" rx="2" fill="{PANEL}" stroke="{BLUE}" stroke-opacity=".58" stroke-width="1.4"/>',
        f'<rect x="{x+1}" y="{y+1}" width="{CELL_W-2}" height="{CELL_H-64}" fill="url(#field)" opacity=".78"/>',
        f'<g class="aura-field" style="animation-delay:-{delay}s">',
        f'<path d="{aura_paths[0]}" fill="none" stroke="{aura}" stroke-width="22" stroke-linecap="round" stroke-opacity=".22" filter="url(#auraBlur)"/>',
        f'<path d="{aura_paths[0]}" fill="none" stroke="{aura}" stroke-width="5" stroke-linecap="round" stroke-opacity=".86"/>',
        f'<path d="{aura_paths[1]}" fill="none" stroke="{secondary}" stroke-width="3.2" stroke-linecap="round" stroke-opacity=".82"/>',
        '</g>',
        f'<path class="ribbon-a" d="M{x+18},{y+204} C{x+64},{y+105} {x+85},{y+68} {x+138},{y+76} S{x+213},{y+151} {x+258},{y+99}" fill="none" stroke="{aura}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="38 48" opacity=".9" style="animation-delay:-{delay}s"/>',
        f'<path class="ribbon-b" d="M{x+22},{y+124} C{x+72},{y+192} {x+132},{y+227} {x+174},{y+190} S{x+227},{y+129} {x+254},{y+170}" fill="none" stroke="{secondary}" stroke-width="1.7" stroke-linecap="round" stroke-dasharray="14 44" opacity=".56" style="animation-delay:-{delay*1.4}s"/>',
        # A faint offset silhouette supplies depth, not a cartoon outline.
        f'<image href="{art}" x="{x+2}" y="{y-15}" width="272" height="272" preserveAspectRatio="xMidYMax meet" opacity=".22" filter="url(#auraSoft)" class="depth-echo"/>',
        # The transparent original cutout is kept intact and proportionally scaled.
        f'<g class="character-motion" style="animation-delay:-{delay}s"><image href="{art}" x="{x-7}" y="{y-24}" width="290" height="284" preserveAspectRatio="xMidYMax meet" filter="url(#charShadow)"/></g>',
        # A foreground rail crosses the silhouette to establish a true layered frame cue.
        f'<path d="M{x+2},{y+14} V{y+3} H{x+42}" fill="none" stroke="url(#frameSheen)" stroke-width="4"/>',
        f'<path d="M{x+CELL_W-42},{y+3} H{x+CELL_W-2} V{y+14}" fill="none" stroke="{CYAN}" stroke-width="3"/>',
        f'<path d="M{x+2},{y+202} V{y+231}" fill="none" stroke="{aura}" stroke-width="3" stroke-opacity=".9"/>',
        f'<path d="M{x+CELL_W-2},{y+202} V{y+231}" fill="none" stroke="{aura}" stroke-width="3" stroke-opacity=".9"/>',
        f'<path class="frame-glint" d="M{x+4},{y+218} C{x+24},{y+211} {x+46},{y+211} {x+68},{y+218}" fill="none" stroke="{ICE}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="24 48" opacity=".92" style="animation-delay:-{delay}s"/>',
        f'<path d="M{x+CELL_W-68},{y+186} Q{x+CELL_W-38},{y+174} {x+CELL_W-4},{y+186}" fill="none" stroke="{aura}" stroke-width="2" stroke-opacity=".9"/>',
        f'<circle class="particle" cx="{x+48}" cy="{y+170}" r="2.2" fill="{ICE}" style="animation-delay:-{delay}s"/>',
        f'<circle class="particle" cx="{x+220}" cy="{y+92}" r="1.7" fill="{aura}" style="animation-delay:-{delay+1.1}s"/>',
        f'<rect x="{x}" y="{y+CELL_H-62}" width="{CELL_W}" height="62" fill="{PANEL2}" fill-opacity=".98"/>',
        f'<line x1="{x}" y1="{y+CELL_H-62}" x2="{x+CELL_W}" y2="{y+CELL_H-62}" stroke="{aura}" stroke-opacity=".85" stroke-width="1.5"/>',
        f'<text x="{x+12}" y="{y+CELL_H-34}" font-family="{DISPLAY}" font-size="18" fill="{ICE}">{c.get("display", c["name"]).upper()[:18]}</text>',
        f'<text x="{x+12}" y="{y+CELL_H-14}" font-family="{MONO}" font-size="9" letter-spacing=".5" fill="{SKY}">{c["code"]} &#183; {c["element"]}</text>',
        f'<rect x="{x+CELL_W-48}" y="{y+CELL_H-52}" width="38" height="22" fill="{NAVY}" stroke="{rarity_color}" stroke-width="2"/>',
        f'<text x="{x+CELL_W-29}" y="{y+CELL_H-36}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="bold" fill="{rarity_color}">{code}</text>',
    ]

parts += [
    f'<text x="28" y="766" font-family="{MONO}" font-size="9" fill="{SLATE}">TRANSPARENT SOURCE CUTOUTS &#183; ORGANIC AURA CHOREOGRAPHY &#183; LAYERED DEPTH &#183; REDUCED-MOTION SAFE</text>',
    '</svg>',
]
out = GEN / "character-showcase.svg"
out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
