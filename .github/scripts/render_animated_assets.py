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
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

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

def upper_body_art(path: Path, target=(270,270), keep=.70) -> Image.Image:
    """Crop to the upper silhouette so the character reads as a portrait, not a tiny full-body sticker."""
    im=Image.open(path).convert("RGBA")
    bbox=im.getchannel("A").getbbox()
    if not bbox: raise ValueError(f"No visible character pixels: {path}")
    l,t,r,b=bbox
    im=im.crop((l,t,r,min(b,t+int((b-t)*keep))))
    tw,th=target
    scale=min(tw/im.width,th/im.height)
    return im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.Resampling.LANCZOS)

def aura_layer(size, color, phase, strength=1.0, kind="electric"):
    """Angular, asymmetric aura tongues; no concentric target rings."""
    w,h=size
    layer=Image.new("RGBA",size,(0,0,0,0))
    glow=Image.new("RGBA",size,(0,0,0,0))
    gd=ImageDraw.Draw(glow)
    gd.ellipse((int(w*.24),int(h*.16),int(w*.76),int(h*.92)),fill=(*color,int(22*strength)))
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(max(7,w//30))))
    d=ImageDraw.Draw(layer)
    count={"eruption":17,"flare":23,"flow":11,"impact":9,"kinetic":15}.get(kind,15)
    for i in range(count):
        t=(i+1)/(count+1); x=int(w*(.06+.88*t))
        base=int(h*(.82+.08*math.sin(i*1.7)))
        reach=h*(.20+.19*abs(math.sin(i*1.31+phase*.7)))
        bend=math.sin(phase*1.5+i*2.3)*w*.035
        pts=[(x,base),(int(x+bend),int(base-reach*.55)),(int(x-bend*.45),int(base-reach)),(int(x+bend),int(base-reach*1.12))]
        alpha=int((85+75*(.5+.5*math.sin(phase*1.6+i)))*strength)
        d.line(pts,fill=(*color,alpha),width=3 if kind in ("eruption","flare") else 2)
    for i in range(4):
        x=int(w*(.12+i*.24)); y=int(h*(.24+.13*(i%2))); drift=int(math.sin(phase+i)*10)
        d.line((x,y+34,x+drift+12,y+4,x+drift+4,y-12),fill=(*color,int(110*strength)),width=2)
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

def render_showcase(characters):
    frames=[]
    positions=[(28+col*288,92+row*330) for row in range(2) for col in range(4)]
    kinds={508:"kinetic",495:"eruption",586:"flow",680:"flare",730:"eruption",748:"kinetic",754:"flare",717:"impact"}
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(W,H),(*NAVY,255)); d=ImageDraw.Draw(canvas)
        for yy in range(8,H,22):
            for xx in range(8,W,22): d.point((xx,yy),fill=(35,83,126,70))
        d.text((28,22),"LEGENDS SHOWCASE",font=FONT_TITLE,fill=ICE)
        d.text((29,61),"THE CHOSEN EIGHT  ·  4 ULTRA + 4 LEGEND  ·  DBL IDS VERIFIED",font=FONT_SMALL,fill=CYAN)
        d.line((28,74,1172,74),fill=(31,111,235,190),width=2)
        for i,(ch,(x,y)) in enumerate(zip(characters,positions)):
            w,h=276,318; aura=tuple(bytes.fromhex(ch["aura"].lstrip("#")))
            d=ImageDraw.Draw(canvas)
            d.rounded_rectangle((x,y,x+w,y+h),radius=3,fill=(9,17,29),outline=(41,73,109),width=2)
            energy=aura_layer((w-8,252),aura,phase+i*.47,.9,kinds.get(int(ch["id"]),"electric"))
            canvas.alpha_composite(energy,(x+4,y+3))
            art=upper_body_art(ROOT/ch["art"],(270,270),.60)
            bob=math.sin(phase+i*.63)*1.4
            art=art.rotate(math.sin(phase*.72+i)*.18,resample=Image.Resampling.BICUBIC,expand=True)
            ax=x+(w-art.width)//2; ay=int(y-12+bob)
            layer=Image.new("RGBA",canvas.size,(0,0,0,0)); layer.alpha_composite(art,(ax,ay))
            transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
            rear=Image.new("L",canvas.size,0); ImageDraw.Draw(rear).rectangle((x+2,y+4,x+w-2,y+256),fill=255)
            canvas.alpha_composite(Image.composite(layer,transparent,rear))
            # Open top frame: head/hair/shoulders/raised arm cross its edge.
            d=ImageDraw.Draw(canvas)
            d.line((x+2,y+5,x+2,y+252),fill=(*aura,220),width=2)
            d.line((x+w-2,y+5,x+w-2,y+252),fill=(*aura,220),width=2)
            d.line((x+2,y+256,x+w-2,y+256),fill=(*aura,230),width=2)
            pop=Image.new("L",canvas.size,0)
            ImageDraw.Draw(pop).polygon([(x+28,y+48),(x+42,y+5),(x+82,y-13),(x+132,y-18),(x+190,y-8),(x+235,y+24),(x+251,y+68),(x+240,y+124),(x+216,y+163),(x+184,y+181),(x+145,y+164),(x+111,y+181),(x+75,y+159),(x+45,y+119)],fill=255)
            shadow=layer.filter(ImageFilter.GaussianBlur(5))
            shadow.putalpha(ImageChops.multiply(shadow.getchannel("A"),pop))
            canvas.alpha_composite(ImageChops.offset(shadow,4,7))
            canvas.alpha_composite(Image.composite(layer,transparent,pop))
            d=ImageDraw.Draw(canvas)
            d.line((x+3,y+5,x+42,y+5),fill=(*aura,240),width=3)
            d.line((x+w-42,y+5,x+w-3,y+5),fill=(*aura,240),width=3)
            d.rectangle((x,y+258,x+w,y+h),fill=(7,14,24,255))
            d.text((x+12,y+270),ch.get("display",ch["name"]).upper()[:18],font=FONT_NAME,fill=ICE)
            d.text((x+12,y+296),f'{ch["code"]}  ·  {ch["element"]}',font=FONT_META,fill=SKY)
            rarity="UL" if ch["rarity"]=="ULTRA" else "LR"
            d.rectangle((x+w-49,y+267,x+w-10,y+289),outline=(*aura,255),width=2)
            d.text((x+w-30,y+270),rarity,font=FONT_META,fill=(*aura,255),anchor="mm")
        ImageDraw.Draw(canvas).text((28,766),"UPPER-BODY PORTRAITS  ·  SELECTIVE 3D POP-OUT  ·  ORIGINAL ENERGY",font=FONT_SMALL,fill=(139,148,158,255))
        frames.append(canvas.convert("RGB"))
    return frames

def render_hero(hero):
    frames=[]
    source=Image.open(ROOT/hero["art"]).convert("RGBA")
    l,t,r,b=source.getchannel("A").getbbox()
    source=source.crop((l,t,r,min(b,t+int((b-t)*.60))))
    scale=min(460/source.width,470/source.height)
    source=source.resize((int(source.width*scale),int(source.height*scale)),Image.Resampling.LANCZOS)
    aura=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(8,11,18,255)); d=ImageDraw.Draw(canvas)
        for yy in range(8,560,22):
            for xx in range(8,1200,22): d.point((xx,yy),fill=(35,83,126,70))
        d.polygon([(44,86),(444,72),(454,372),(54,386)],fill=(13,20,36,255),outline=(88,166,255,255))
        d.text((76,150),"REY",font=font(92,True),fill=ICE)
        d.rectangle((76,232,296,237),fill=CYAN)
        d.text((76,266),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((76,312),"Still building.",font=font(20),fill=(159,183,216,255))
        d.text((76,348),"MRAIHAN-XXL  ·  PROFILE 2026",font=FONT_SMALL,fill=(139,148,158,255))
        canvas.alpha_composite(aura_layer((450,440),aura,phase,1.0,"electric"),(545,62))
        d=ImageDraw.Draw(canvas)
        # Portrait frame with a deliberate opening at the top for the pop-out.
        d.line((590,92,690,92),fill=CYAN,width=4); d.line((805,92,945,92),fill=CYAN,width=4)
        d.line((590,92,590,470),fill=CYAN,width=3); d.line((945,92,945,470),fill=CYAN,width=3)
        d.line((590,470,760,470),fill=CYAN,width=7); d.line((830,470,945,470),fill=CYAN,width=3)
        art=source.rotate(math.sin(phase*.8)*.12,resample=Image.Resampling.BICUBIC,expand=True)
        px=768-art.width//2; py=int(62+math.sin(phase)*1.0)
        layer=Image.new("RGBA",canvas.size,(0,0,0,0)); layer.alpha_composite(art,(px,py))
        transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
        rear=Image.new("L",canvas.size,0); ImageDraw.Draw(rear).rectangle((593,95,942,467),fill=255)
        canvas.alpha_composite(Image.composite(layer,transparent,rear))
        pop=Image.new("L",canvas.size,0)
        ImageDraw.Draw(pop).polygon([(650,112),(670,78),(720,55),(785,57),(845,83),(900,128),(920,194),(905,252),(878,295),(842,318),(800,301),(760,321),(718,294),(680,252),(655,196)],fill=255)
        shadow=layer.filter(ImageFilter.GaussianBlur(7))
        shadow.putalpha(ImageChops.multiply(shadow.getchannel("A"),pop))
        canvas.alpha_composite(ImageChops.offset(shadow,6,9))
        canvas.alpha_composite(Image.composite(layer,transparent,pop))
        d=ImageDraw.Draw(canvas)
        d.text((44,515),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((44,542),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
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
