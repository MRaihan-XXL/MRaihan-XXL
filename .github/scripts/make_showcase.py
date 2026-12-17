"""Legends Showcase: exactly eight ULTRA / LEGEND supporting units in a 4x2 grid.

Uses existing transparent character cutouts. A restrained 2.5D treatment layers
character-colored energy behind each cutout, depth echoes beneath it, and
foreground frame fragments above it. Character idle motion uses SVG SMIL.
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
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.15"/></pattern>
<filter id="auraGlow" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="8" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="characterDepth" x="-45%" y="-35%" width="190%" height="190%"><feDropShadow dx="7" dy="10" stdDeviation="2" flood-color="#000000" flood-opacity="0.9"/></filter>
<linearGradient id="cardShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0d1424" stop-opacity="0"/><stop offset="100%" stop-color="#080b12" stop-opacity="0.5"/></linearGradient>
<style><![CDATA[
@keyframes auraPulse { 0%,100% { opacity:0.25; } 50% { opacity:0.58; } }
@keyframes energyFlow { to { stroke-dashoffset:-180; } }
@keyframes spark { 0%,100% { opacity:0.2; } 50% { opacity:1; } }
.auraPulse { animation:auraPulse 3.8s ease-in-out infinite; }
.energyFlow { animation:energyFlow 3.2s linear infinite; }
.spark { animation:spark 1.8s ease-in-out infinite; }
@media (prefers-reduced-motion: reduce) { .auraPulse,.energyFlow,.spark { animation:none !important; } }
]]></style>
</defs>"""

CELL_W, CELL_H, GAP, X0, Y0 = 276, 318, 12, 28, 92
parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 780" width="1200" height="780" role="img" aria-label="Eight Dragon Ball Legends supporting characters, four ULTRA and four LEGEND, in a 4 by 2 animated showcase">',
    DEFS,
    f'<rect width="1200" height="780" fill="{NAVY}"/>',
    '<rect width="1200" height="780" fill="url(#halftone)"/>',
    f'<text x="28" y="42" font-family="{DISPLAY}" font-size="34" fill="{ICE}">LEGENDS SHOWCASE</text>',
    f'<text x="28" y="63" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">THE CHOSEN EIGHT &#183; 4 ULTRA + 4 LEGEND &#183; DBL IDS VERIFIED</text>',
    f'<text x="1172" y="42" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="17" fill="{SKY}">eight units. no duplicates.</text>',
    f'<line x1="28" y1="74" x2="1172" y2="74" stroke="{BLUE}" stroke-opacity="0.7"/>',
]

for i, c in enumerate(supports):
    row, col = divmod(i, 4)
    x = X0 + col * (CELL_W + GAP)
    y = Y0 + row * (CELL_H + GAP)
    url = uri(ROOT / c["art"])
    code, rarity_color = RARITY[c["rarity"]]
    aura = c.get("aura", CYAN)
    delay = round(i * 0.31, 2)
    cx = x + CELL_W / 2

    parts += [
        # Base plate and character-specific aura field.
        f'<rect x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" fill="{PANEL}" stroke="{BLUE}" stroke-opacity="0.72" stroke-width="1.5"/>',
        f'<ellipse class="auraPulse" cx="{cx}" cy="{y + 126}" rx="94" ry="112" fill="{aura}" opacity="0.3" filter="url(#auraGlow)"><animate attributeName="rx" values="88;100;88" dur="4.2s" begin="-{delay}s" repeatCount="indefinite"/></ellipse>',
        f'<path class="auraPulse" d="M{x + 38},{y + 224} C{x + 13},{y + 184} {x + 53},{y + 160} {x + 39},{y + 122} L{x + 59},{y + 139} L{x + 65},{y + 75} L{x + 88},{y + 106} C{x + 101},{y + 43} {x + 157},{y + 36} {x + 174},{y + 88} L{x + 196},{y + 60} L{x + 206},{y + 133} L{x + 236},{y + 111} C{x + 219},{y + 172} {x + 263},{y + 187} {x + 237},{y + 226}" fill="none" stroke="{aura}" stroke-width="12" stroke-opacity="0.3" filter="url(#auraGlow)"/>',
        f'<path class="energyFlow" d="M{x + 25},{y + 212} Q{x + 55},{y + 102} {x + 120},{y + 83} T{x + 251},{y + 194}" fill="none" stroke="{aura}" stroke-width="3" stroke-opacity="0.8" stroke-dasharray="22 28"/>',
        f'<path class="energyFlow" d="M{x + 35},{y + 160} Q{x + 92},{y + 230} {x + 142},{y + 206} T{x + 245},{y + 135}" fill="none" stroke="{ICE}" stroke-width="1.5" stroke-opacity="0.5" stroke-dasharray="10 30"/>',
        f'<ellipse cx="{cx}" cy="{y + 247}" rx="82" ry="12" fill="#000000" opacity="0.55" filter="url(#auraGlow)"/>',
        # Offset alpha echo creates a visible thickness behind the original transparent cutout.
        f'<image href="{url}" x="{x + 7}" y="{y - 14}" width="276" height="268" preserveAspectRatio="xMidYMax meet" opacity="0.25" filter="url(#characterDepth)"/>',
        # Character gently floats and rotates; source pixels and proportions stay intact.
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="{5.8 + (i % 3) * 0.35:.2f}s" begin="-{delay}s" repeatCount="indefinite"/>',
        f'<g><animateTransform attributeName="transform" type="rotate" values="-0.35 {cx} {y + 132};0.35 {cx} {y + 132};-0.35 {cx} {y + 132}" dur="{6.2 + (i % 4) * 0.3:.2f}s" begin="-{delay}s" repeatCount="indefinite"/>',
        f'<image href="{url}" x="{x}" y="{y - 20}" width="276" height="268" preserveAspectRatio="xMidYMax meet" filter="url(#characterDepth)"/></g></g>',
        # Lower information plate covers the character's feet edge cleanly.
        f'<rect x="{x}" y="{y + CELL_H - 62}" width="{CELL_W}" height="62" fill="{PANEL2}" fill-opacity="0.97"/>',
        f'<line x1="{x}" y1="{y + CELL_H - 62}" x2="{x + CELL_W}" y2="{y + CELL_H - 62}" stroke="{aura}" stroke-opacity="0.85" stroke-width="1.5"/>',
        f'<text x="{x + 12}" y="{y + CELL_H - 34}" font-family="{DISPLAY}" font-size="18" fill="{ICE}">{c.get("display", c["name"]).upper()[:18]}</text>',
        f'<text x="{x + 12}" y="{y + CELL_H - 14}" font-family="{MONO}" font-size="9" letter-spacing="0.5" fill="{SKY}">{c["code"]} &#183; {c["element"]}</text>',
        f'<rect x="{x + CELL_W - 48}" y="{y + CELL_H - 52}" width="38" height="22" fill="{NAVY}" stroke="{rarity_color}" stroke-width="2"/>',
        f'<text x="{x + CELL_W - 29}" y="{y + CELL_H - 36}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="bold" fill="{rarity_color}">{code}</text>',
        # These foreground corners sit above the character, creating the out-of-bounds cue.
        f'<path d="M{x + 2},{y + 34} V{y + 4} H{x + 30} M{x + CELL_W - 30},{y + 4} H{x + CELL_W - 2} V{y + 34}" fill="none" stroke="{CYAN}" stroke-width="3.5"/>',
        f'<path d="M{x + 2},{y + 220} V{y + 252} H{x + 30} M{x + CELL_W - 30},{y + 252} H{x + CELL_W - 2} V{y + 220}" fill="none" stroke="{aura}" stroke-width="2.5"/>',
        f'<path class="spark" d="M{x + 18},{y + 92} l13,-20 l-3,17 l13,-7" fill="none" stroke="{aura}" stroke-width="2.5" stroke-linecap="round"/>',
        f'<path class="spark" d="M{x + CELL_W - 18},{y + 154} l-12,18 l3,-16 l-12,6" fill="none" stroke="{ICE}" stroke-width="2" stroke-linecap="round" style="animation-delay:{delay}s"/>',
    ]

parts += [
    f'<text x="28" y="766" font-family="{MONO}" font-size="9" fill="{SLATE}">EXISTING TRANSPARENT CHARACTER ART &#183; CUSTOM 2.5D DEPTH + IDLE MOTION &#183; FAN PROFILE</text>',
    '</svg>',
]

out = GEN / "character-showcase.svg"
out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
