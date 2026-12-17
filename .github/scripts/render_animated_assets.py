#!/usr/bin/env python3
"""Render GitHub-safe animated GIF fallbacks for the hero and all eight showcase units.

The SVG remains the vector/static source of truth. GIFs provide visible motion in
GitHub README contexts that do not animate embedded SVG/CSS/SMIL consistently.
This renderer uses original repository cutouts and procedural energy only.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "assets" / "characters"
OUT = ROOT / "assets"
W, H = 1200, 780
FRAMES, DURATION = 16, 110
NAVY = (7, 11, 19)
ICE = (230, 241, 255)
SKY = (121, 192, 255)
CYAN = (57, 197, 255)

def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT_TITLE = font(34, True)
FONT_NAME = font(18, True)
FONT_META = font(10)
FONT_SMALL = font(9)

def rgba_art(character: dict) -> Image.Image:
    path = ROOT / character["art"]
    im = Image.open(path).convert("RGBA")
    # Preserve the original transparent silhouette; fit without stretching.
    im.thumbnail((250, 248), Image.Resampling.LANCZOS)
    return im

def aura_layer(size: tuple[int, int], color: tuple[int, int, int], phase: float, strength: float = 1.0, kind: str = "electric") -> Image.Image:
    w, h = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    pulse = 0.92 + 0.10 * math.sin(phase)
    cx, cy = w // 2, int(h * .54)
    rx, ry = int(w * .38 * pulse), int(h * .43 * pulse)
    gd.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=(*color, int(58 * strength)))
    glow = glow.filter(ImageFilter.GaussianBlur(max(8, w // 24)))
    layer.alpha_composite(glow)
    d = ImageDraw.Draw(layer)
    # Jagged, character-specific energy tongues, deliberately asymmetric.
    count = 17
    for i in range(count):
        a = math.tau * i / count + phase * .045
        inner = .82
        outer = 1.10 + .12 * math.sin(phase * 1.7 + i * 1.9)
        x1 = cx + math.cos(a) * rx * inner
        y1 = cy + math.sin(a) * ry * inner
        x2 = cx + math.cos(a + .045 * math.sin(phase+i)) * rx * outer
        y2 = cy + math.sin(a + .045 * math.sin(phase+i)) * ry * outer
        d.line((x1, y1, x2, y2), fill=(*color, int((115 + 55*math.sin(phase+i)) * strength)), width=2 if i % 3 else 4)
    d.ellipse((cx-rx*.86, cy-ry*.9, cx+rx*.86, cy+ry*.9), outline=(*color, int(145*strength)), width=2)
    # Distinct motion language for each character's energy signature.
    if kind in ("eruption", "flare"):
        spikes = 13 if kind == "eruption" else 21
        for i in range(spikes):
            xx = cx-rx + (2*rx*i/(spikes-1))
            rise = ry*(.45 + .38*abs(math.sin(i*1.73+phase)))
            sway = math.sin(phase*1.4+i*2.2)*9
            d.line((xx,cy+ry*.62,xx+sway,cy-rise,xx+sway*1.5,cy-rise-ry*.12),
                   fill=(*color,int((145+65*math.sin(phase+i))*strength)),width=4 if kind=="eruption" else 2)
    elif kind == "flow":
        for j in range(3):
            box=(cx-rx*(.70+j*.09),cy-ry*(.78+j*.05),cx+rx*(.70+j*.09),cy+ry*(.78+j*.05))
            start=int((phase*24+j*95)%360)
            d.arc(box,start,start+205,fill=(*color,int(155*strength)),width=3)
    elif kind == "impact":
        for scale in (.52,.72,.94,1.12):
            pulse_ring=scale*(.97+.05*math.sin(phase*1.8+scale*5))
            d.ellipse((cx-rx*pulse_ring,cy-ry*pulse_ring,cx+rx*pulse_ring,cy+ry*pulse_ring),
                      outline=(*color,int(135*strength)),width=2)
    elif kind == "kinetic":
        for j in range(7):
            yy=cy-ry*.7+j*ry*.23
            shift=math.sin(phase*1.5+j)*13
            d.line((cx-rx*.95+shift,yy+18,cx-rx*.25+shift,yy-12),fill=(*color,int(165*strength)),width=3)
            d.line((cx+rx*.35-shift,yy+12,cx+rx*.92-shift,yy-18),fill=(*color,int(145*strength)),width=2)
    else:
        for j in range(5):
            xx=cx-rx*.7+j*rx*.35
            d.line((xx,cy-ry*.35,xx+9,cy-ry*.1,xx-4,cy+ry*.06,xx+12,cy+ry*.25),
                   fill=(*color,int(170*strength)),width=2)
    return layer

def draw_card_background(canvas: Image.Image, character: dict, x: int, y: int, phase: float, kind: str):
    d = ImageDraw.Draw(canvas)
    w, h = 276, 318
    d.rounded_rectangle((x, y, x+w, y+h), radius=3, fill=(11,20,35), outline=(41,73,109), width=2)
    aura = tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary = tuple(bytes.fromhex(character.get("aura_secondary", "#ffffff").lstrip("#")))
    plate = aura_layer((w-8, 256), aura, phase, .95, kind)
    canvas.alpha_composite(plate, (x+4, y+3))
    # Secondary energy accents.
    d = ImageDraw.Draw(canvas)
    d.arc((x+28, y+28, x+w-22, y+250), 195, 350, fill=(*secondary, 150), width=2)
    d.arc((x+18, y+38, x+w-28, y+246), 18, 165, fill=(*aura, 180), width=2)
    # Short lightning strokes flicker at staggered phases.
    if math.sin(phase*2.1 + int(character["id"])) > .28:
        d.line((x+24, y+78, x+43, y+98, x+31, y+116, x+54, y+137), fill=(*secondary, 230), width=3)
    if math.sin(phase*1.7 + int(character["id"])*.7) > .35:
        d.line((x+w-28, y+88, x+w-48, y+110, x+w-34, y+128, x+w-58, y+150), fill=(*secondary, 210), width=2)
    d.line((x+2, y+256, x+w-2, y+256), fill=(*aura, 230), width=2)
    d.rectangle((x, y+257, x+w, y+h), fill=(8,17,30,255))
    d.text((x+12, y+270), character.get("display", character["name"]).upper()[:18], font=FONT_NAME, fill=ICE)
    d.text((x+12, y+296), f'{character["code"]}  ·  {character["element"]}', font=FONT_META, fill=SKY)
    rarity = "UL" if character["rarity"] == "ULTRA" else "LR"
    d.rectangle((x+w-49, y+267, x+w-10, y+289), outline=(*aura,255), width=2)
    d.text((x+w-30, y+270), rarity, font=FONT_META, fill=(*aura,255), anchor="mm")

def render_showcase(characters: list[dict]):
    frames = []
    positions = [(28 + col*288, 92 + row*330) for row in range(2) for col in range(4)]
    for frame in range(FRAMES):
        phase = math.tau * frame / FRAMES
        canvas = Image.new("RGBA", (W,H), (*NAVY,255))
        d = ImageDraw.Draw(canvas)
        # Scouter-like technical backdrop.
        for yy in range(8, H, 22):
            for xx in range(8, W, 22):
                d.ellipse((xx,yy,xx+1,yy+1), fill=(35,83,126,70))
        d.text((28, 22), "LEGENDS SHOWCASE", font=FONT_TITLE, fill=ICE)
        d.text((29, 61), "THE CHOSEN EIGHT  ·  4 ULTRA + 4 LEGEND  ·  DBL IDS VERIFIED", font=FONT_SMALL, fill=CYAN)
        d.text((1172, 32), "eight units. no duplicates.", font=font(14), fill=SKY, anchor="ra")
        d.line((28, 74, 1172, 74), fill=(31,111,235,190), width=2)
        for index, (character, (x,y)) in enumerate(zip(characters, positions)):
            kinds = {508:"kinetic",495:"eruption",586:"flow",680:"flare",730:"eruption",748:"electric",754:"electric",717:"impact"}
            kind = kinds.get(int(character["id"]), "electric")
            draw_card_background(canvas, character, x, y, phase + index*.47, kind)
            art = rgba_art(character)
            bob = math.sin(phase + index*.63) * (2.2 + (index%3)*.5)
            tilt = math.sin(phase*.72 + index) * .45
            art = art.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
            ax = x + (276-art.width)//2
            ay = int(y - 12 + bob + (248-art.height)*.48)
            # Rear body stays inside the card. The upper silhouette is re-layered
            # through a dedicated mask so feet cannot cross the frame.
            art_layer = Image.new("RGBA", canvas.size, (0,0,0,0))
            art_layer.alpha_composite(art, (ax, ay))
            card_mask = Image.new("L", canvas.size, 0)
            ImageDraw.Draw(card_mask).rectangle((x+2,y+4,x+274,y+255), fill=255)
            transparent = Image.new("RGBA", canvas.size, (0,0,0,0))
            canvas.alpha_composite(Image.composite(art_layer, transparent, card_mask))
            # Top rail sits between the rear cutout and the selected foreground.
            fd = ImageDraw.Draw(canvas)
            aura = tuple(bytes.fromhex(character["aura"].lstrip("#")))
            fd.line((x+3,y+4,x+273,y+4), fill=(*aura,235), width=4)
            # Character-specific upper pop-out window: it never reaches the legs.
            pop_mask = Image.new("L", canvas.size, 0)
            ImageDraw.Draw(pop_mask).polygon([
                (x+34,y+18),(x+58,y-8),(x+112,y-12),(x+174,y-7),
                (x+225,y+22),(x+248,y+70),(x+236,y+116),(x+211,y+145),
                (x+177,y+151),(x+140,y+132),(x+103,y+151),(x+70,y+132),
                (x+43,y+96),(x+28,y+55)
            ], fill=255)
            canvas.alpha_composite(Image.composite(art_layer, transparent, pop_mask))
            # Corner brackets remain in the foreground as a separate depth plane.
            fd = ImageDraw.Draw(canvas)
            fd.line((x+3,y+4,x+48,y+4,x+3,y+4,x+3,y+42), fill=(*aura,235), width=3)
            fd.line((x+228,y+4,x+273,y+4,x+273,y+42), fill=(*aura,235), width=3)
        d = ImageDraw.Draw(canvas)
        d.text((28, 766), "ORIGINAL PROCEDURAL ENERGY  ·  ANIMATED IDLE  ·  LAYERED 2.5D COMPOSITION", font=FONT_SMALL, fill=(139,148,158,255))
        frames.append(canvas.convert("RGB"))
    return frames

def render_hero(hero: dict):
    frames = []
    art_src = Image.open(ROOT / hero["art"]).convert("RGBA")
    art_src.thumbnail((455, 470), Image.Resampling.LANCZOS)
    aura = tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    for frame in range(FRAMES):
        phase = math.tau * frame / FRAMES
        canvas = Image.new("RGBA", (1200,560), (8,11,18,255))
        d = ImageDraw.Draw(canvas)
        for yy in range(8,560,22):
            for xx in range(8,1200,22):
                d.ellipse((xx,yy,xx+1,yy+1), fill=(35,83,126,70))
        # Identity panel.
        d.polygon([(44,86),(444,72),(454,372),(54,386)], fill=(13,20,36,255), outline=(88,166,255,255))
        d.text((76,150), "REY", font=font(92,True), fill=ICE)
        d.rectangle((76,218,296,223), fill=CYAN)
        d.text((76,254), "EMBEDDED / WEB / AI TOOLING", font=font(13), fill=SKY)
        d.text((76,312), "Still building.", font=font(20), fill=(159,183,216,255))
        d.text((76,348), "MRAIHAN-XXL  ·  PROFILE 2026", font=FONT_SMALL, fill=(139,148,158,255))
        # Aura and frame behind the hero.
        aura_img = aura_layer((470,500), aura, phase, 1.35, "electric")
        canvas.alpha_composite(aura_img, (540,34))
        d = ImageDraw.Draw(canvas)
        d.rectangle((570,70,950,470), outline=CYAN, width=3)
        d.line((570,70,950,70), fill=ICE, width=4)
        d.line((570,470,780,470), fill=CYAN, width=7)
        bob = math.sin(phase) * 1.6
        hero_art = art_src.rotate(math.sin(phase*.8)*.18, resample=Image.Resampling.BICUBIC, expand=True)
        px = 748 - hero_art.width//2
        py = int(34 + bob + (460-hero_art.height)*.45)
        # Rear body is clipped to the frame so legs cannot spill into the footer.
        body_layer = Image.new("RGBA", canvas.size, (0,0,0,0))
        body_layer.alpha_composite(hero_art, (px,py))
        frame_mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(frame_mask).rectangle((570,70,950,470), fill=255)
        canvas.alpha_composite(Image.composite(body_layer, Image.new("RGBA", canvas.size, (0,0,0,0)), frame_mask))
        # Only the upper silhouette is allowed to cross the top/sides as a pop-out.
        popout_mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(popout_mask).polygon([(625,70),(650,48),(715,43),(785,50),(840,82),(884,142),(916,225),(900,300),(880,354),(850,374),(820,355),(790,335),(750,360),(710,344),(680,312),(650,270),(630,210)], fill=255)
        canvas.alpha_composite(Image.composite(body_layer, Image.new("RGBA", canvas.size, (0,0,0,0)), popout_mask))
        # Foreground frame fragments are redrawn above the body; lower legs remain behind it.
        d = ImageDraw.Draw(canvas)
        d.line((570,70,950,70), fill=(57,197,255,255), width=10)
        d.line((570,470,780,470), fill=(57,197,255,255), width=8)
        d.text((44,515), "SUPER SAIYAN GOD SS VEGITO", font=FONT_NAME, fill=ICE)
        d.text((44,542), "ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY", font=FONT_META, fill=SKY)
        frames.append(canvas.convert("RGB"))
    return frames

def save_gif(frames, path: Path):
    # Quantize to a shared palette to keep README assets reasonably small.
    palette = frames[0].convert("P", palette=Image.Palette.ADAPTIVE, colors=192)
    converted = [palette] + [f.quantize(palette=palette) for f in frames[1:]]
    converted[0].save(path, save_all=True, append_images=converted[1:], duration=DURATION,
                      loop=0, optimize=True, disposal=2)
    print(f"{path.relative_to(ROOT)}: {path.stat().st_size/1024:.1f} KiB, {len(frames)} frames")

def render_dashboard():
    snap = json.loads((ROOT / "generated" / "snapshot.json").read_text(encoding="utf-8"))
    light, heavy = snap.get("light", {}), snap.get("heavy", {})
    daily = light.get("daily_90d", [])[-90:]
    languages = heavy.get("languages", [])[:8]
    repos = light.get("repos", [])[:6]
    frames = []
    for frame in range(FRAMES):
        progress = (frame + 1) / FRAMES
        canvas = Image.new("RGB", (1200, 660), NAVY)
        d = ImageDraw.Draw(canvas)
        for yy in range(8, 660, 22):
            for xx in range(8, 1200, 22):
                d.point((xx, yy), fill=(35, 83, 126))
        d.text((28, 24), "DEVELOPER INTELLIGENCE", font=FONT_TITLE, fill=ICE)
        d.text((29, 64), "LIVE SNAPSHOT  ·  VERIFIED GITHUB DATA  ·  UTC", font=FONT_SMALL, fill=CYAN)
        d.line((28, 82, 1172, 82), fill=(31, 111, 235), width=2)
        panels = [(28,104,570,350),(602,104,1172,350),(28,374,570,620),(602,374,1172,620)]
        titles = ["CONTRIBUTION TREND","LANGUAGE BYTES","PUSH ACTIVITY · 90 DAYS","REPOSITORY PERFORMANCE"]
        for box, title in zip(panels, titles):
            d.rounded_rectangle(box, radius=4, fill=(11,20,35), outline=(41,73,109), width=2)
            d.text((box[0]+18,box[1]+14), title, font=FONT_NAME, fill=ICE)
            d.line((box[0]+18,box[1]+44,box[2]-18,box[1]+44), fill=CYAN, width=1)
        # Actual contribution counts, progressively revealed.
        vals = [max(0, int(x.get("count",0))) for x in daily]
        vmax = max(vals or [1]) or 1
        n = max(2, int(len(vals)*progress))
        pts = [(int(54+494*i/max(1,len(vals)-1)), int(308-130*v/vmax)) for i,v in enumerate(vals[:n])]
        if len(pts)>1: d.line(pts, fill=CYAN, width=3)
        d.text((54,148), f"30D CONTRIBUTIONS  {light.get('contributions_30d','—')}", font=FONT_META, fill=SKY)
        # Language shares from GitHub's byte totals.
        colors = [(255,220,88),(88,166,255),(57,197,255),(255,130,80),(80,205,180),(208,120,220),(180,190,210),(120,150,180)]
        max_share = max([float(x.get("share",0)) for x in languages] or [1]) or 1
        for i,item in enumerate(languages):
            yy=164+i*21; share=float(item.get("share",0))
            d.text((622,yy),str(item.get("name",""))[:14],font=FONT_SMALL,fill=ICE)
            bw=int(340*(share/max_share)*progress)
            d.rounded_rectangle((742,yy+2,742+max(1,bw),yy+13),radius=3,fill=colors[i%len(colors)])
            d.text((1100,yy),f"{share*100:.1f}%",font=FONT_SMALL,fill=SKY)
        # Real daily activity values; only brightness pulses.
        cells=light.get("days",[])[-90:]
        vmax=max([int(x.get("count",0)) for x in cells] or [1]) or 1
        for i,item in enumerate(cells):
            col=i%18; row=i//18; value=int(item.get("count",0))
            alpha=.22+.72*(value/vmax); pulse=.88+.12*math.sin(frame*.55+i*.31)
            shade=int(25+180*alpha*pulse); xx=54+col*26; yy=438+row*30
            d.rounded_rectangle((xx,yy,xx+17,yy+17),radius=2,fill=(20,shade//2,min(255,shade+30)))
        d.text((54,592),f"ACTIVE DAYS  {light.get('active_days_365','—')}  ·  STREAK  {light.get('current_streak','—')} DAYS",font=FONT_META,fill=SKY)
        # Current repository ranking; values are never fabricated.
        max_stars=max([int(x.get("stars",0)) for x in repos] or [1]) or 1
        for i,item in enumerate(repos):
            yy=440+i*27; stars=int(item.get("stars",0))
            d.text((622,yy),str(item.get("name",""))[:21],font=FONT_SMALL,fill=ICE)
            bw=int(285*(stars/max_stars)*progress)
            d.rectangle((825,yy+3,825+max(2,bw),yy+14),fill=CYAN)
            d.text((1120,yy),f"★ {stars}",font=FONT_SMALL,fill=SKY)
        d.text((28,642),"SOURCE: GENERATED/SNAPSHOT.JSON  ·  METRICS ARE NOT SYNTHETIC",font=FONT_SMALL,fill=(139,148,158))
        frames.append(canvas)
    return frames

def main():
    data = json.loads((ROOT / "data" / "characters.json").read_text(encoding="utf-8"))
    supports = [c for c in data["characters"] if c["role"] == "support"]
    hero = next(c for c in data["characters"] if c["role"] == "hero")
    if len(supports) != 8:
        raise SystemExit(f"Expected eight support characters, found {len(supports)}")
    save_gif(render_showcase(supports), OUT / "character-showcase-animated.gif")
    save_gif(render_hero(hero), OUT / "cover-animated.gif")
    save_gif(render_dashboard(), OUT / "intel-dashboard-animated.gif")

if __name__ == "__main__":
    main()
