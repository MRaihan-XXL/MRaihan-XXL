"""Legends Showcase: one Vegito hero + exactly eight supports in a 4x2 grid.

Reads data/characters.json (single source of truth) and assets/characters/cut_*.webp.
Writes generated/character-showcase.svg with base64-embedded WebP art (camo-safe).
Lightweight CSS idle animation per character; the full composition is complete
without animation (static fallback). No JavaScript.
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "assets"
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
hero = next(c for c in data["characters"] if c["role"] == "hero")
supports = [c for c in data["characters"] if c["role"] == "support"]
assert len(supports) == 8, "showcase requires exactly eight supporting characters"

DEFS = """<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.15"/></pattern>
<filter id="softglow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="heroaura" cx="50%" cy="45%" r="55%"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.62"/><stop offset="60%" stop-color="#12305f" stop-opacity="0.24"/><stop offset="100%" stop-color="#080b12" stop-opacity="0"/></radialGradient>
<style><![CDATA[
@keyframes floaty { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-7px); } }
@keyframes aurapulse { 0%,100% { opacity:0.5; transform:scale(1); } 50% { opacity:0.9; transform:scale(1.06); } }
@keyframes cellpulse { 0%,100% { opacity:0.10; } 50% { opacity:0.20; } }
@keyframes dash { to { stroke-dashoffset:-140; } }
.floaty { animation:floaty 7s ease-in-out infinite; }
.aura { animation:aurapulse 5s ease-in-out infinite; transform-origin:center; }
.cellAura { animation:cellpulse 5s ease-in-out infinite; opacity:0.12; }
.cardArc { animation:dash 3.4s linear infinite; }
@media (prefers-reduced-motion: reduce) { .floaty,.aura,.cellAura,.cardArc { animation:none !important; } }
]]></style>
</defs>"""

parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900" width="1200" height="900" role="img" aria-label="Legends Showcase: SSB Vegito hero with eight rarity-verified supporting characters in a four-by-two grid">',
    DEFS,
    f'<rect width="1200" height="900" fill="{NAVY}"/>',
    f'<rect width="1200" height="900" fill="url(#halftone)"/>',
    f'<text x="28" y="42" font-family="{DISPLAY}" font-size="34" fill="{ICE}">LEGENDS SHOWCASE</text>',
    f'<text x="28" y="62" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">1 HERO &#183; 8 SUPPORTS &#183; 4 x 2 &#183; DBL CODE VERIFIED</text>',
    f'<text x="1172" y="42" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="18" fill="{SKY}">the chosen eight</text>',
    f'<line x1="28" y1="72" x2="1172" y2="72" stroke="{BLUE}" stroke-opacity="0.6"/>',
]

# ---- featured hero band (separate from the 4x2 grid) ----
huri = uri(ROOT / hero["art"])
hcode, hcol = RARITY[hero["rarity"]]
parts += [
    f'<ellipse cx="150" cy="168" rx="170" ry="80" fill="url(#heroaura)" class="aura" opacity="0.7">'
    f'<animate attributeName="opacity" values="0.7;1;0.7" dur="5.5s" repeatCount="indefinite"/></ellipse>',
    f'<rect x="28" y="82" width="1144" height="144" fill="{PANEL}" stroke="{BRIGHT}" stroke-width="2"/>',
    f'<path d="M28,104 L28,82 L52,82 M1172,204 L1172,226 L1148,226" fill="none" stroke="{CYAN}" stroke-width="3"/>',
    f'<g class="floaty"><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="6.4s" repeatCount="indefinite"/>'
    f'<image href="{huri}" x="52" y="86" width="150" height="132" preserveAspectRatio="xMidYMax meet"/></g>',
    f'<text x="232" y="118" font-family="{DISPLAY}" font-size="34" fill="{ICE}">VEGITO</text>',
    f'<text x="232" y="140" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{CYAN}">SUPER SAIYAN GOD SS &#183; MAIN IDENTITY</text>',
    f'<rect x="232" y="156" width="54" height="26" fill="{NAVY}" stroke="{hcol}" stroke-width="2"/>',
    f'<text x="259" y="174" text-anchor="middle" font-family="{MONO}" font-size="13" font-weight="bold" fill="{hcol}">{hcode}</text>',
    f'<text x="296" y="174" font-family="{MONO}" font-size="12" fill="{SKY}">{hero["code"]} &#183; ULTRA</text>',
    f'<text x="1172" y="174" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="16" fill="{SLATE}">frame-breaking hero &#8594; cover</text>',
]

# ---- 4x2 equal supporting grid ----
CELL_W, CELL_H, GAP, X0, Y0 = 276, 300, 12, 28, 240
for i, c in enumerate(supports[:8]):
    row, col = divmod(i, 4)
    x = X0 + col * (CELL_W + GAP)
    y = Y0 + row * (CELL_H + GAP)
    url = uri(ROOT / c["art"])
    code, rcol = RARITY[c["rarity"]]
    aura = c.get("aura", CYAN)
    delay = round(i * 0.43, 2)
    parts += [
        f'<rect x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" fill="{PANEL}" stroke="{BLUE}" stroke-opacity="0.75" stroke-width="1.5"/>',
        f'<path d="M{x + 20},{y + 154} C{x + 2},{y + 80} {x + 62},{y + 20} {x + 132},{y + 34} C{x + 206},{y + 6} {x + 274},{y + 76} {x + 252},{y + 154}" fill="none" stroke="{aura}" stroke-width="5" stroke-opacity="0.28" filter="url(#softglow)" stroke-dasharray="42 24">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-132" dur="{round(4.0 + (i % 3) * 0.55, 2)}s" begin="-{delay}s" repeatCount="indefinite"/></path>',
        f'<path class="cardArc" d="M{x + 12},{y + 188} Q{x + 80},{y + 104} {x + 142},{y + 166} T{x + 264},{y + 118}" fill="none" stroke="{aura}" stroke-width="2" stroke-opacity="0.8" stroke-dasharray="18 34">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-156" dur="{round(3.0 + (i % 4) * 0.4, 2)}s" begin="-{delay}s" repeatCount="indefinite"/></path>',
        f'<path class="cardArc" d="M{x + 26},{y + 180} Q{x + CELL_W / 2:.0f},{y + 214} {x + CELL_W - 26},{y + 150}" fill="none" stroke="{aura}" stroke-width="2.5" stroke-opacity="0.55" stroke-dasharray="46 34">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-140" dur="{round(3.1 + (i % 4) * 0.45, 2)}s" begin="-{delay}s" repeatCount="indefinite"/></path>',
        f'<g class="floaty"><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="{round(5.8 + (i % 4) * 0.35, 2)}s" begin="-{delay}s" repeatCount="indefinite"/>'
        f'<image href="{url}" x="{x + 1}" y="{y - 14}" width="274" height="250" preserveAspectRatio="xMidYMid meet"/></g>',
        # foreground frame corners create a restrained out-of-bounds illusion
        f'<path d="M{x + 2},{y + 28} V{y + 4} H{x + 28} M{x + CELL_W - 28},{y + 4} H{x + CELL_W - 2} V{y + 28}" fill="none" stroke="{CYAN}" stroke-width="3" stroke-linecap="square"/>',
        f'<path d="M{x + 2},{y + CELL_H - 78} V{y + CELL_H - 4} H{x + 28} M{x + CELL_W - 28},{y + CELL_H - 4} H{x + CELL_W - 2} V{y + CELL_H - 78}" fill="none" stroke="{aura}" stroke-width="2" stroke-opacity="0.85"/>',
        f'<rect x="{x}" y="{y + CELL_H - 60}" width="{CELL_W}" height="60" fill="{PANEL2}"/>',
        f'<rect x="{x}" y="{y + CELL_H - 60}" width="{CELL_W}" height="1.5" fill="{aura}" fill-opacity="0.8"/>',
        f'<text x="{x + 12}" y="{y + CELL_H - 30}" font-family="{DISPLAY}" font-size="17" fill="{ICE}">{c.get("display", c["name"]).upper()[:18]}</text>',
        f'<text x="{x + 12}" y="{y + CELL_H - 13}" font-family="{MONO}" font-size="9" letter-spacing="0.5" fill="{SKY}">{c["code"]} &#183; {c["element"]}</text>',
        f'<rect x="{x + CELL_W - 48}" y="{y + CELL_H - 50}" width="38" height="22" fill="{NAVY}" stroke="{rcol}" stroke-width="2"/>',
        f'<text x="{x + CELL_W - 29}" y="{y + CELL_H - 34}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="bold" fill="{rcol}">{code}</text>',
    ]

parts.append(
    f'<text x="28" y="890" font-family="{MONO}" font-size="9" fill="{SLATE}">'
    f'ART: DRAGON BALL LEGENDS / DBLEGENDS.NET &#183; FAN USE WITH CREDIT &#183; © BANDAI NAMCO</text>'
)
parts.append("</svg>")

out = GEN / "character-showcase.svg"
out.write_text("\n".join(parts), encoding="utf-8")
print("wrote", out, out.stat().st_size // 1024, "KB")
