"""Cinematic Legends Showcase v2.

Builds character-specific energy choreography and layered 2.5D depth from
verified transparent cutouts. If a future character rig manifest exists at
assets/characters/rigs/<id>/rig.json, its registered body-part layers are
rendered independently. Otherwise the source cutout remains intact and gets
parallax, atmospheric depth, and foreground frame crossings; the generator
never invents anatomical joints from arbitrary image crops.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path
from xml.sax.saxutils import escape

from original_energy import energy_defs, energy_group, energy_styles

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "generated"
ART = ROOT / "assets" / "characters"
GEN.mkdir(exist_ok=True)

DISPLAY = "Impact, 'Bahnschrift Condensed', 'Arial Narrow Bold', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', Courier, monospace"
ICE, SKY, CYAN, BLUE, BRIGHT, SLATE = "#e6f1ff", "#79c0ff", "#39c5ff", "#1f6feb", "#58a6ff", "#8b949e"
NAVY, PANEL, PANEL2 = "#070b13", "#0b1423", "#08111e"
RARITY = {"ULTRA": ("UL", BLUE), "LEGEND": ("LR", CYAN)}

STYLE = {
    508: {"kind": "kinetic", "aura": "#58a6ff", "secondary": "#d7f0ff", "glow": "#247bff", "phase": 0.0, "float": 5.5, "tilt": 0.22},
    495: {"kind": "eruption", "aura": "#86efac", "secondary": "#c084fc", "glow": "#35d878", "phase": 0.7, "float": 3.5, "tilt": 0.12},
    586: {"kind": "flow", "aura": "#e6f1ff", "secondary": "#9edcff", "glow": "#a8dfff", "phase": 1.4, "float": 4.8, "tilt": 0.18},
    680: {"kind": "flare", "aura": "#ffc83d", "secondary": "#fff0a8", "glow": "#ff8c1a", "phase": 2.1, "float": 3.6, "tilt": 0.12},
    730: {"kind": "eruption", "aura": "#86efac", "secondary": "#d8a6ff", "glow": "#39d98a", "phase": 2.8, "float": 6.0, "tilt": 0.28},
    748: {"kind": "electric", "aura": "#39c5ff", "secondary": "#b9f3ff", "glow": "#138fff", "phase": 3.5, "float": 4.2, "tilt": 0.16},
    754: {"kind": "electric", "aura": "#fbbf24", "secondary": "#fff0a8", "glow": "#e59b16", "phase": 4.2, "float": 3.8, "tilt": 0.12},
    717: {"kind": "impact", "aura": "#79c0ff", "secondary": "#f5d58c", "glow": "#347fff", "phase": 4.9, "float": 5.0, "tilt": 0.2},
}

def data_uri(path: Path) -> str:
    raw = base64.b64encode(path.read_bytes()).decode("ascii")
    mime = "image/webp" if path.suffix.lower() == ".webp" else "image/png"
    return f"data:{mime};base64,{raw}"

def rig_manifest(character_id: int) -> dict | None:
    """Optional explicit rig support; never infer joints from arbitrary crops."""
    path = ART / "rigs" / str(character_id) / "rig.json"
    if not path.is_file():
        return None
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if not manifest.get("parts"):
        raise ValueError(f"Rig manifest {path} has no parts")
    for part in manifest["parts"]:
        asset = ROOT / part["asset"]
        if not asset.is_file():
            raise FileNotFoundError(f"Missing rig layer: {asset}")
        if len(part.get("pivot", [])) != 2 or len(part.get("size", [])) != 2:
            raise ValueError(f"Rig part {part.get('name')} needs pivot and size")
    return manifest

def svg_rig_layers(manifest: dict, x: int, y: int, delay: float) -> str:
    """Render explicitly authored transparent layers around declared pivots."""
    nodes = []
    for index, part in enumerate(manifest["parts"]):
        px, py = part["pivot"]
        left, top = part.get("position", [0, 0])
        width, height = part["size"]
        motion = part.get("motion", {})
        axis = motion.get("axis", "translate")
        values = motion.get("values", "0 0;0 -2;0 0")
        duration = motion.get("duration", "5.8s")
        begin = motion.get("begin", f"-{delay + index * .13:.2f}s")
        if axis == "rotate":
            anim = (f'<animateTransform attributeName="transform" type="rotate" '
                    f'values="{escape(values)}" dur="{escape(duration)}" begin="{escape(begin)}" '
                    f'repeatCount="indefinite"/>')
        else:
            anim = (f'<animateTransform attributeName="transform" type="translate" '
                    f'values="{escape(values)}" dur="{escape(duration)}" begin="{escape(begin)}" '
                    f'repeatCount="indefinite"/>')
        uri = data_uri(ROOT / part["asset"])
        nodes.append(
            f'<g transform="translate({x + px:.2f} {y + py:.2f})"><g>{anim}'
            f'<image href="{uri}" x="{left-px:.2f}" y="{top-py:.2f}" '
            f'width="{width:.2f}" height="{height:.2f}" preserveAspectRatio="none"/></g></g>'
        )
    return '<g class="rigged-character">' + "".join(nodes) + '</g>'

DEFS = r"""<defs>
<pattern id="microgrid" width="22" height="22" patternUnits="userSpaceOnUse">
 <path d="M22 0H0V22" fill="none" stroke="#79c0ff" stroke-opacity=".035" stroke-width=".7"/>
 <circle cx="1" cy="1" r=".8" fill="#79c0ff" opacity=".12"/>
</pattern>
<linearGradient id="frameMetal" x1="0" y1="0" x2="1" y2="1">
 <stop stop-color="#e6f1ff"/><stop offset=".28" stop-color="#39c5ff"/>
 <stop offset=".62" stop-color="#123b68"/><stop offset="1" stop-color="#58a6ff"/>
</linearGradient>
<filter id="auraBloom" x="-90%" y="-90%" width="280%" height="280%">
 <feGaussianBlur stdDeviation="12" result="blur"/><feColorMatrix in="blur" type="saturate" values="1.5"/>
 <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="auraSoft" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="4.5"/></filter>
<filter id="charDepth" x="-65%" y="-55%" width="230%" height="230%">
 <feGaussianBlur in="SourceAlpha" stdDeviation="8" result="blur"/>
 <feOffset in="blur" dx="8" dy="12" result="shadow"/>
 <feComponentTransfer in="shadow" result="shadowAlpha"><feFuncA type="linear" slope=".72"/></feComponentTransfer>
 <feMerge><feMergeNode in="shadowAlpha"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="edgeLight" x="-70%" y="-70%" width="240%" height="240%">
 <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="plasmaEdge" x="-85%" y="-85%" width="270%" height="270%">
 <feTurbulence type="fractalNoise" baseFrequency="0.018 0.065" numOctaves="2" seed="13" result="plasmaNoise"/>
 <feDisplacementMap in="SourceGraphic" in2="plasmaNoise" scale="6" xChannelSelector="R" yChannelSelector="G" result="plasmaDistorted"/>
 <feGaussianBlur in="plasmaDistorted" stdDeviation=".65" result="plasmaSoft"/>
 <feMerge><feMergeNode in="plasmaSoft"/><feMergeNode in="plasmaDistorted"/></feMerge>
</filter>
</defs>
<style><![CDATA[
@keyframes auraPulse{0%,100%{opacity:.36;transform:scale(.97)}50%{opacity:.78;transform:scale(1.045)}}
@keyframes currentFlow{to{stroke-dashoffset:-260}}
@keyframes reverseFlow{to{stroke-dashoffset:230}}
@keyframes characterHover{0%,100%{transform:translate3d(0,0,0) rotate(calc(var(--tilt,.16deg) * -1))}50%{transform:translate3d(0,calc(var(--float,4px) * -1),0) rotate(var(--tilt,.16deg))}}
@keyframes depthShift{0%,100%{opacity:.28;transform:translate(3px,5px)}50%{opacity:.46;transform:translate(7px,9px)}}
@keyframes bodyBreath{0%,100%{transform:scale(1,1)}48%{transform:scale(1.012,.994)}68%{transform:scale(1.006,.998)}}
@keyframes bodyEnergy{0%,100%{filter:brightness(1) saturate(1)}50%{filter:brightness(1.055) saturate(1.08)}}
@keyframes characterPopout{0%,100%{transform:translate3d(0,0,0) rotate(calc(var(--tilt,.16deg) * -.8)) scale(1.012)}50%{transform:translate3d(1px,calc(var(--float,4px) * -1.12),0) rotate(var(--tilt,.16deg)) scale(1.018)}}
@keyframes particleDrift{0%{opacity:0;transform:translate(0,10px) scale(.6)}20%,78%{opacity:.9}100%{opacity:0;transform:translate(7px,-24px) scale(1.15)}}
@keyframes lightningFlash{0%,86%,100%{opacity:.08}89%{opacity:.95}92%{opacity:.25}95%{opacity:.82}}
@keyframes frameScan{to{stroke-dashoffset:-180}}
@keyframes shockwave{0%{opacity:0;transform:scale(.82)}22%{opacity:.5}100%{opacity:0;transform:scale(1.12)}}
@keyframes plasmaFlicker{0%,100%{opacity:.48;stroke-dashoffset:0}50%{opacity:1;stroke-dashoffset:-42}}
.plasma-flicker{animation:plasmaFlicker 2.2s ease-in-out infinite}
.character-hover{transform-box:fill-box;transform-origin:center 72%;animation:characterHover var(--duration,6.2s) cubic-bezier(.45,0,.55,1) infinite;will-change:transform;backface-visibility:hidden}.popout-layer .character-hover{animation-name:characterPopout;animation-duration:5.9s}.body-breathe{transform-box:fill-box;transform-origin:center 78%;animation:bodyBreath 5.2s ease-in-out infinite,bodyEnergy 4.8s ease-in-out infinite;will-change:transform,filter}.motion-static{display:none}
.depth-layer{transform-box:fill-box;transform-origin:center;animation:depthShift 5.6s ease-in-out infinite}
.aura-core{transform-box:fill-box;transform-origin:center;animation:auraPulse 4.8s ease-in-out infinite}
.energy-current{animation:currentFlow 7s linear infinite}
.energy-current-reverse{animation:reverseFlow 9s linear infinite}
.particle{animation:particleDrift 3.7s ease-in-out infinite}
.lightning{animation:lightningFlash 4.4s steps(1,end) infinite}
.frame-scan{animation:frameScan 5.2s linear infinite}
.shockwave{transform-box:fill-box;transform-origin:center;animation:shockwave 4.8s ease-out infinite}
.db-aura{transform-box:fill-box;transform-origin:center;animation:auraPulse 5.2s ease-in-out infinite}
@media(prefers-reduced-motion:reduce){
  /* Freeze character motion, but never remove the character or its aura. */
  .motion-layer{display:inline!important;animation:none!important;transform:none!important}
  .motion-static{display:none!important}
  .depth-layer,.aura-core,.energy-current,.energy-current-reverse,.particle,.lightning,.frame-scan,.shockwave,.plasma-flicker,.db-aura,.body-breathe,.character-hover{animation:none!important;transition:none!important}
  .fx-motion{display:inline!important;opacity:.9!important}
  .fx-static{display:inline!important;opacity:1!important}
  .aura-core,.db-aura{opacity:.9!important}
}
]]></style>""" + "<style><![CDATA[" + energy_styles() + "]]></style>"

CELL_W, CELL_H, GAP, X0, Y0 = 276, 318, 12, 28, 92
ART_H = CELL_H - 62

def aura_paths(x: int, y: int, kind: str) -> tuple[str, str, str]:
    paths = {
      "kinetic": (
        f"M{x+34},{y+226} C{x+2},{y+180} {x+54},{y+148} {x+68},{y+104} C{x+82},{y+66} {x+104},{y+48} {x+133},{y+22}",
        f"M{x+238},{y+226} C{x+269},{y+184} {x+217},{y+146} {x+230},{y+107} C{x+242},{y+73} {x+201},{y+48} {x+188},{y+25}",
        f"M{x+20},{y+196} Q{x+90},{y+108} {x+134},{y+118} T{x+257},{y+70}"),
      "eruption": (
        f"M{x+48},{y+232} C{x+9},{y+187} {x+58},{y+148} {x+42},{y+108} L{x+70},{y+82} L{x+60},{y+51} L{x+111},{y+20}",
        f"M{x+220},{y+235} C{x+265},{y+188} {x+215},{y+154} {x+246},{y+113} L{x+220},{y+82} L{x+239},{y+50} L{x+178},{y+18}",
        f"M{x+28},{y+210} Q{x+78},{y+164} {x+100},{y+115} T{x+145},{y+28}"),
      "flow": (
        f"M{x+28},{y+224} C{x+88},{y+194} {x+8},{y+143} {x+68},{y+102} C{x+108},{y+75} {x+73},{y+46} {x+128},{y+22}",
        f"M{x+246},{y+222} C{x+190},{y+190} {x+268},{y+145} {x+208},{y+105} C{x+170},{y+77} {x+208},{y+45} {x+153},{y+20}",
        f"M{x+25},{y+162} C{x+86},{y+90} {x+185},{y+208} {x+252},{y+112}"),
      "flare": (
        f"M{x+35},{y+230} C{x+2},{y+168} {x+68},{y+150} {x+54},{y+101} Q{x+43},{y+57} {x+124},{y+19}",
        f"M{x+240},{y+232} C{x+273},{y+170} {x+207},{y+150} {x+222},{y+101} Q{x+233},{y+57} {x+152},{y+19}",
        f"M{x+18},{y+178} Q{x+134},{y+35} {x+258},{y+180}"),
      "electric": (
        f"M{x+38},{y+230} L{x+20},{y+180} L{x+54},{y+151} L{x+35},{y+112} L{x+78},{y+78} L{x+67},{y+39} L{x+122},{y+18}",
        f"M{x+235},{y+232} L{x+256},{y+185} L{x+220},{y+152} L{x+245},{y+112} L{x+203},{y+78} L{x+216},{y+39} L{x+160},{y+18}",
        f"M{x+20},{y+198} L{x+90},{y+132} L{x+117},{y+151} L{x+181},{y+88} L{x+257},{y+125}"),
      "impact": (
        f"M{x+34},{y+226} C{x+4},{y+182} {x+58},{y+144} {x+52},{y+101} Q{x+49},{y+54} {x+130},{y+19}",
        f"M{x+240},{y+226} C{x+270},{y+182} {x+216},{y+144} {x+222},{y+101} Q{x+225},{y+54} {x+144},{y+19}",
        f"M{x+20},{y+204} Q{x+132},{y+245} {x+257},{y+178}")
    }
    return paths[kind]

def lightning_path(x: int, y: int, idx: int) -> str:
    paths = [
      f"M{x+34},{y+62} l13,18 -8,7 17,19 -5,8",
      f"M{x+245},{y+86} l-14,17 9,8 -18,19 6,9",
      f"M{x+57},{y+202} l14,-13 -5,-9 17,-15",
      f"M{x+221},{y+188} l-13,-12 7,-10 -16,-15"]
    return paths[idx % len(paths)]

def main() -> None:
    data = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
    supports = [c for c in data["characters"] if c["role"] == "support"]
    assert len(supports) == 8, "showcase requires exactly eight supporting characters"
    assert sum(c["rarity"] == "ULTRA" for c in supports) == 4
    assert sum(c["rarity"] == "LEGEND" for c in supports) == 4
    ids = [c["id"] for c in supports]
    assert len(set(ids)) == 8, "duplicate character IDs are not allowed"

    parts = [
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 780" width="1200" height="780" role="img" aria-label="Eight Dragon Ball Legends characters with character-specific animated energy and layered 2.5D pop-out depth">',
      DEFS, f'<rect width="1200" height="780" fill="{NAVY}"/>',
      '<rect width="1200" height="780" fill="url(#microgrid)"/>',
      f'<text x="28" y="42" font-family="{DISPLAY}" font-size="34" letter-spacing=".6" fill="{ICE}">LEGENDS SHOWCASE</text>',
      f'<text x="28" y="63" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">THE CHOSEN EIGHT &#183; 4 ULTRA + 4 LEGEND &#183; DBL IDS VERIFIED</text>',
      f'<text x="1172" y="42" text-anchor="end" font-family="{SERIF}" font-style="italic" font-size="17" fill="{SKY}">eight units. no duplicates.</text>',
      f'<line x1="28" y1="74" x2="1172" y2="74" stroke="{BLUE}" stroke-opacity=".72"/>',
      '<defs>'
    ]
    for c in supports:
        aura_path = ART / f"aura_{c['id']}.webp"
        if not aura_path.is_file():
            raise FileNotFoundError(f"Missing character-specific aura plate: {aura_path}")
        art_path = ROOT / c["art"]
        if not art_path.is_file():
            raise FileNotFoundError(f"Missing character artwork: {art_path}")
        style = STYLE[c["id"]]
        parts.append(energy_defs(f"support-{c['id']}", style["aura"], style["secondary"]))
    parts.append('</defs>')

    rigged_count = 0
    for i, c in enumerate(supports):
        row, col = divmod(i, 4)
        x, y = X0 + col * (CELL_W + GAP), Y0 + row * (CELL_H + GAP)
        style = STYLE[c["id"]]
        aura_path = ART / f"aura_{c['id']}.webp"
        if not aura_path.is_file():
            raise FileNotFoundError(f"Missing character-specific aura plate: {aura_path}")
        aura_uri = data_uri(aura_path)
        aura, secondary, glow = style["aura"], style["secondary"], style["glow"]
        kind, delay = style["kind"], style["phase"]
        code, rarity_color = RARITY[c["rarity"]]
        art_x, art_y = x - 10, y - 25
        art_uri = data_uri(ROOT / c["art"])
        clip_id = f"art-clip-{c['id']}"
        g1, g2, g3 = aura_paths(x, y, kind)
        rig = rig_manifest(c["id"])
        if rig:
            rigged_count += 1

        parts += [
          f'<clipPath id="{clip_id}"><rect x="{x-8}" y="{y-44}" width="{CELL_W+16}" height="{ART_H+48}"/></clipPath>',
          f'<clipPath id="popout-clip-{c["id"]}"><path d="M{x-10},{y-44} H{x+CELL_W+10} V{y+int(ART_H*.42)} Q{x+CELL_W+4},{y+int(ART_H*.48)} {x+CELL_W-28},{y+int(ART_H*.44)} H{x+28} Q{x-4},{y+int(ART_H*.48)} {x-10},{y+int(ART_H*.42)} Z"/></clipPath>',
          f'<radialGradient id="atmo-{c["id"]}" cx="50%" cy="43%" r="68%"><stop offset="0" stop-color="{glow}" stop-opacity=".40"/><stop offset=".42" stop-color="{aura}" stop-opacity=".14"/><stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></radialGradient>',
          f'<linearGradient id="bolt-{c["id"]}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{secondary}"/><stop offset="1" stop-color="{aura}"/></linearGradient>',
          f'<filter id="char-fx-{c["id"]}" x="-75%" y="-65%" width="250%" height="230%">'
          f'<feGaussianBlur in="SourceAlpha" stdDeviation="8" result="shadowBlur"/>'
          f'<feOffset in="shadowBlur" dx="8" dy="12" result="shadow"/>'
          f'<feMorphology in="SourceAlpha" operator="dilate" radius="2.1" result="edge"/>'
          f'<feGaussianBlur in="edge" stdDeviation="3.2" result="edgeBlur"/>'
          f'<feFlood flood-color="{aura}" flood-opacity=".9" result="edgeColor"/>'
          f'<feComposite in="edgeColor" in2="edgeBlur" operator="in" result="rim"/>'
          f'<feMerge><feMergeNode in="shadow"/><feMergeNode in="rim"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
          f'<g class="character-card" data-character="{c["id"]}" data-rarity="{c["rarity"]}">',
          f'<rect x="{x}" y="{y}" width="{CELL_W}" height="{CELL_H}" rx="3" fill="{PANEL}" stroke="#29496d" stroke-width="1.2"/>',
          f'<rect x="{x+1}" y="{y+1}" width="{CELL_W-2}" height="{ART_H}" fill="url(#atmo-{c["id"]})"/>',
          f'<path d="M{x+12},{y+ART_H-12} L{x+12},{y+12} L{x+CELL_W-12},{y+12} L{x+CELL_W-12},{y+ART_H-12}" fill="none" stroke="{aura}" stroke-opacity=".12" stroke-width="1"/>',

          energy_group(
              f"support-{c['id']}", x + CELL_W / 2, y + ART_H * .49,
              CELL_W * .43, ART_H * .47, aura, secondary,
              seed=c["id"], phase=delay, kind=kind, data_id=c["id"]
          ),
          f'<image class="db-aura" data-aura-character="{c["id"]}" href="{aura_uri}" x="{art_x-62}" y="{art_y-60}" width="420" height="414" preserveAspectRatio="none" opacity=".20"/>',
          f'<path class="energy-current" d="{lightning_path(x,y,2)}" fill="none" stroke="{secondary}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".62" stroke-dasharray="14 24 3 22"/>',
          f'<g clip-path="url(#{clip_id})">',

          (svg_rig_layers(rig, art_x, art_y, delay) if rig else
           f'<image class="motion-static" href="{art_uri}" x="{art_x}" y="{art_y}" width="296" height="294" preserveAspectRatio="xMidYMax meet" filter="url(#char-fx-{c["id"]})"/>'
           f'<g class="character-hover motion-layer"><animateTransform attributeName="transform" type="translate" values="0 0;0 -{style["float"]:.1f};0 0" dur="6.2s" begin="-{delay:.2f}s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="rotate" values="-{style["tilt"]:.2f} {x+CELL_W/2} {y+ART_H*.72:.1f};{style["tilt"]:.2f} {x+CELL_W/2} {y+ART_H*.72:.1f};-{style["tilt"]:.2f} {x+CELL_W/2} {y+ART_H*.72:.1f}" dur="7.8s" begin="-{delay+0.4:.2f}s" additive="sum" repeatCount="indefinite"/><image class="body-breathe" href="{art_uri}" x="{art_x}" y="{art_y}" width="296" height="294" preserveAspectRatio="xMidYMax meet" filter="url(#char-fx-{c["id"]})"/></g>'),
          '</g>',
          f'<path class="lightning" d="{lightning_path(x,y,0)}" fill="none" stroke="url(#bolt-{c["id"]})" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#edgeLight)" style="animation-delay:-{delay:.2f}s"/>',
          f'<path class="lightning" d="{lightning_path(x,y,1)}" fill="none" stroke="{secondary}" stroke-width="1.8" stroke-linecap="round" style="animation-delay:-{delay+1.1:.2f}s"/>',
          f'<circle class="particle" cx="{x+48}" cy="{y+158}" r="2.1" fill="{ICE}" style="animation-delay:-{delay:.2f}s"/>',
          f'<circle class="particle" cx="{x+224}" cy="{y+88}" r="1.7" fill="{aura}" style="animation-delay:-{delay+1.0:.2f}s"/>',
          f'<circle class="particle" cx="{x+183}" cy="{y+222}" r="1.4" fill="{secondary}" style="animation-delay:-{delay+2.0:.2f}s"/>',
          f'<path d="M{x+2},{y+4} H{x+48} M{x+CELL_W-48},{y+4} H{x+CELL_W-2} M{x+2},{y+4} V{y+42} M{x+CELL_W-2},{y+4} V{y+42}" fill="none" stroke="url(#frameMetal)" stroke-width="4"/>',
          f'<path d="M{x+2},{y+ART_H-34} V{y+ART_H-8} H{x+35} M{x+CELL_W-2},{y+ART_H-34} V{y+ART_H-8} H{x+CELL_W-35}" fill="none" stroke="{aura}" stroke-width="2.4" stroke-opacity=".9"/>',
          f'<path class="frame-scan" d="M{x+4},{y+12} H{x+CELL_W-4}" fill="none" stroke="{ICE}" stroke-width="1.4" stroke-dasharray="26 90" opacity=".85"/>',
          f'<g class="popout-layer" data-popout="{c["id"]}" clip-path="url(#popout-clip-{c["id"]})">',
          (svg_rig_layers(rig, art_x, art_y, delay) if rig else
           f'<image class="motion-static" href="{art_uri}" x="{art_x}" y="{art_y}" width="296" height="294" preserveAspectRatio="xMidYMax meet" filter="url(#char-fx-{c["id"]})"/>'
           f'<g class="character-hover motion-layer" style="--float:{style["float"]:.1f}px;--tilt:{style["tilt"]:.2f}deg;--duration:{6.2 + (i % 3) * .35:.2f}s;animation-delay:-{delay:.2f}s"><image class="body-breathe" href="{art_uri}" x="{art_x}" y="{art_y}" width="296" height="294" preserveAspectRatio="xMidYMax meet" filter="url(#char-fx-{c["id"]})"/></g>'),
          '</g>',
          f'<rect x="{x}" y="{y+ART_H}" width="{CELL_W}" height="{CELL_H-ART_H}" fill="{PANEL2}" stroke="#29496d" stroke-width="1"/>',
          f'<path d="M{x},{y+ART_H} H{x+CELL_W}" stroke="{aura}" stroke-width="1.8" stroke-opacity=".9"/>',
          f'<text x="{x+12}" y="{y+ART_H+27}" font-family="{DISPLAY}" font-size="18" fill="{ICE}">{escape(c.get("display", c["name"]).upper()[:18])}</text>',
          f'<text x="{x+12}" y="{y+ART_H+47}" font-family="{MONO}" font-size="9" letter-spacing=".5" fill="{SKY}">{escape(c["code"])} &#183; {escape(c["element"])}</text>',
          f'<rect x="{x+CELL_W-48}" y="{y+ART_H+10}" width="38" height="22" fill="{NAVY}" stroke="{rarity_color}" stroke-width="2"/>',
          f'<text x="{x+CELL_W-29}" y="{y+ART_H+26}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="bold" fill="{rarity_color}">{code}</text>',
          '</g>'
        ]

    parts += [
      f'<metadata id="rig-status" data-rigged-count="{rigged_count}" data-support-count="{len(supports)}"/>',
      f'<text x="28" y="766" font-family="{MONO}" font-size="9" letter-spacing=".4" fill="{SLATE}">VERIFIED TRANSPARENT ART &#183; CHARACTER-SPECIFIC ENERGY &#183; LAYERED POP-OUT DEPTH &#183; REDUCED-MOTION SAFE</text>',
      '</svg>'
    ]
    out = GEN / "character-showcase.svg"
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1024:.1f} KB)")
    print("cards:", ", ".join(f'{c["id"]}:{c["rarity"]}' for c in supports))
    print(f"rigged: {rigged_count}; 2.5D fallback: {len(supports)-rigged_count}")

if __name__ == "__main__":
    main()
