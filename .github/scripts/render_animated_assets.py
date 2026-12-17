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

def load_art(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if im.getchannel("A").getbbox() is None:
        raise ValueError(f"Character cutout is empty: {path}")
    return im

def fit_art(path: Path, max_size: tuple[int,int]) -> Image.Image:
    """Proportional fit only: never crop, rotate, or deform the character."""
    im = load_art(path)
    im.thumbnail(max_size, Image.Resampling.LANCZOS)
    return im

def crop_hero_portrait(path: Path) -> Image.Image:
    """Vegito banner uses a deliberate waist-up portrait; support cards keep full poses."""
    im = load_art(path)
    l,t,r,b = im.getchannel("A").getbbox()
    # This source pose is tall. A manually chosen 64% vertical crop lands around
    # the waist/upper-thigh area while preserving the raised hands and full head.
    cut = t + int((b-t)*0.52)
    im = im.crop((l,t,r,cut))
    im.thumbnail((410,410), Image.Resampling.LANCZOS)
    return im

def aura_ribbons(size: tuple[int,int], primary: tuple[int,int,int], secondary: tuple[int,int,int], phase: float, strength: float=1.0) -> Image.Image:
    """Open, flame-like DBL energy sweeps. Never draw closed rings or impact bursts."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    def cubic(p0,p1,p2,p3,u):
        v=1-u
        return (v**3*p0[0]+3*v*v*u*p1[0]+3*v*u*u*p2[0]+u**3*p3[0],
                v**3*p0[1]+3*v*v*u*p1[1]+3*v*u*u*p2[1]+u**3*p3[1])
    def sweep(color, anchors, shift, width):
        # Each sweep is an open cubic flame current with gently moving control points.
        p0,p1,p2,p3=anchors
        sway=math.sin(phase+shift)*.035
        p1=(p1[0]+sway,p1[1]-sway*.7)
        p2=(p2[0]-sway*.6,p2[1]+sway)
        pts=[]
        for k in range(70):
            u=k/69
            x,y=cubic(p0,p1,p2,p3,u)
            # A travelling wave changes the ribbon's contour, not the character.
            wave=math.sin(u*math.pi*3+phase*1.25+shift)*.012
            x+=wave*math.cos(u*math.pi*2)
            y+=wave*math.sin(u*math.pi*2)
            pts.append((int(x*w),int(y*h)))
        glow=Image.new("RGBA",size,(0,0,0,0))
        gd=ImageDraw.Draw(glow)
        gd.line(pts,fill=(*color,int(95*strength)),width=width+10,joint="curve")
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7)))
        d=ImageDraw.Draw(out)
        d.line(pts,fill=(*color,int(165*strength)),width=width,joint="curve")
        core=tuple(min(255,int(c*.72+255*.28)) for c in color)
        d.line(pts,fill=(*core,int(115*strength)),width=max(1,width//2),joint="curve")
        # Tapered tips at both ends make the line read as a flame, not a UI stroke.
        for u,sign in ((.03,-1),(.97,1)):
            x,y=pts[int(u*69)]
            prev=pts[max(0,min(69,int(u*69)-sign*2))]
            dx=x-prev[0]; dy=y-prev[1]
            length=max(1,math.hypot(dx,dy))
            tip=(int(x+dx/length*13),int(y+dy/length*13))
            d.line((pts[int(u*69)],tip),fill=(*core,int(175*strength)),width=max(1,width//2))
    # Left rising flame, right descending flame, and a low sweeping current.
    sweep(primary,((.22,.78),(.02,.48),(.16,.16),(.52,.07)),.2,5)
    sweep(secondary,((.55,.05),(.91,.14),(.98,.48),(.79,.77)),1.7,4)
    sweep(primary,((.12,.67),(.24,.98),(.62,1.02),(.88,.76)),3.1,4)
    sweep(secondary,((.84,.31),(.96,.50),(.91,.69),(.73,.88)),4.2,2)
    return out


def tilted_plate(size: tuple[int,int], fill=(10,18,31,248), outline=(74,135,190,220), angle=-2.2) -> Image.Image:
    w,h=size
    plate=Image.new("RGBA",(w,h),(0,0,0,0))
    d=ImageDraw.Draw(plate)
    d.rounded_rectangle((13,13,w-13,h-13),radius=9,fill=fill,outline=outline,width=3)
    d.rounded_rectangle((23,23,w-23,h-23),radius=5,outline=(255,255,255,24),width=1)
    return plate.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)

def add_popout_card(canvas: Image.Image, character: dict, x: int, y: int, phase: float, index: int):
    """A tilted card sits behind a perfectly static full-body cutout.
    The cutout crosses the frame edge, creating a real out-of-bounds silhouette."""
    card_w,card_h=270,314
    aura=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    plate=tilted_plate((card_w,card_h))
    px=x+(card_w-plate.width)//2; py=y+(card_h-plate.height)//2
    # Card shadow and plate are static. Only energy ribbons animate.
    shadow=Image.new("RGBA",plate.size,(0,0,0,0))
    shadow.putalpha(plate.getchannel("A").filter(ImageFilter.GaussianBlur(8)))
    canvas.alpha_composite(ImageChops.offset(shadow,5,8),(px,py))
    canvas.alpha_composite(plate,(px,py))
    aura_layer=aura_ribbons((card_w-12,card_h-18),aura,secondary,phase+index*.31,.9)
    canvas.alpha_composite(aura_layer,(x+6,y+6))
    # Original transparent character art remains completely static and uncropped.
    art=fit_art(ROOT/character["art"],(248,272))
    # Slightly oversize relative to the plate so hair, hands or shoulders break the edge.
    ax=x+(card_w-art.width)//2
    ay=y+17+(card_h-45-art.height)//2
    # Foreground shadow separates the cutout from the plate.
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    a=layer.getchannel("A")
    shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
    shadow.putalpha(a.filter(ImageFilter.GaussianBlur(5)))
    shadow=ImageChops.offset(shadow,4,6)
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(layer)
    # Minimal caption strip, kept below the character artwork.
    d=ImageDraw.Draw(canvas)
    label_y=y+card_h-23
    d.rounded_rectangle((x+5,label_y-4,x+card_w-5,y+card_h+12),radius=4,fill=(7,12,21,245),outline=(*aura,180),width=1)
    d.text((x+13,label_y),character.get("display",character["name"]).upper()[:17],font=FONT_NAME,fill=ICE)
    rarity="ULTRA" if character["rarity"]=="ULTRA" else "LEGEND"
    d.text((x+card_w-13,label_y+2),rarity,font=FONT_META,fill=(*aura,255),anchor="ra")

def render_showcase(characters):
    frames=[]
    positions=[(20+col*292,24+row*370) for row in range(2) for col in range(4)]
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        # Transparent outer canvas: no grid, radar, title, play button or decorative UI.
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        for i,(character,(x,y)) in enumerate(zip(characters,positions)):
            add_popout_card(canvas,character,x,y,phase,i)
        frames.append(canvas)
    return frames

def render_hero(hero):
    frames=[]
    art=crop_hero_portrait(ROOT/hero["art"])
    aura=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(0,0,0,0))
        # Compact editorial identity panel; the character/card own the right side.
        d=ImageDraw.Draw(canvas)
        d.rounded_rectangle((42,112,430,420),radius=10,fill=(8,15,27,245),outline=(65,135,205,220),width=3)
        d.text((78,165),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((80,255,292,261),radius=3,fill=CYAN)
        d.text((80,292),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((80,348),"Still building.",font=font(20),fill=(190,208,232,255))
        # Card plate is tilted behind the figure. No frame line is drawn over the body.
        plate=tilted_plate((490,470),fill=(7,17,31,248),outline=(57,197,255,230),angle=-2.0)
        px,py=625,38
        shadow=Image.new("RGBA",plate.size,(0,0,0,0))
        shadow.putalpha(plate.getchannel("A").filter(ImageFilter.GaussianBlur(11)))
        canvas.alpha_composite(ImageChops.offset(shadow,7,10),(px,py))
        canvas.alpha_composite(plate,(px,py))
        energy=aura_ribbons((500,470),aura,secondary,phase,1.0)
        canvas.alpha_composite(energy,(px-5,py-5))
        # Character pixels are identical in every frame; only the aura changes.
        ax=px+(490-art.width)//2
        ay=py+26+(410-art.height)//2
        layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(art,(ax,ay))
        shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
        shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(7)))
        canvas.alpha_composite(ImageChops.offset(shadow,6,8))
        canvas.alpha_composite(layer)
        d=ImageDraw.Draw(canvas)
        d.text((45,492),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((45,520),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
        frames.append(canvas)
    return frames

def save_gif(frames, path: Path):
    """Encode palette GIF with a reserved transparent index around the card artwork."""
    rgb_frames=[]
    alpha_masks=[]
    for frame in frames:
        rgba=frame.convert("RGBA")
        alpha_masks.append(rgba.getchannel("A").point(lambda a: 255 if a < 96 else 0))
        rgb=Image.new("RGB",rgba.size,(5,8,13))
        rgb.paste(rgba.convert("RGB"),mask=rgba.getchannel("A"))
        rgb_frames.append(rgb)
    palette=rgb_frames[0].quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    pframes=[]
    pal=palette.getpalette()
    pal=(pal or [])[:765]+[0,0,0]
    for rgb,mask in zip(rgb_frames,alpha_masks):
        p=rgb.quantize(palette=palette)
        p.putpalette(pal)
        p.paste(255,mask=mask)
        p.info["transparency"]=255
        p.info["disposal"]=2
        pframes.append(p)
    pframes[0].save(path,save_all=True,append_images=pframes[1:],duration=DURATION,loop=0,
                    optimize=True,transparency=255,disposal=2)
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
