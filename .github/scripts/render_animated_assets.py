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
FRAMES, DURATION = 12, 140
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

# Each pose receives its own portrait crop; fractions are tuned per original cutout.
PORTRAIT_KEEP = {508:.64, 495:.66, 586:.67, 680:.62, 730:.74, 748:.68, 754:.65, 717:.62}

def crop_portrait(path: Path, keep: float) -> Image.Image:
    im=load_art(path)
    l,t,r,b=im.getchannel("A").getbbox()
    # Keep the complete head, shoulders, arms and enough torso to preserve the pose.
    # Character-specific keep values avoid one-size-fits-all anatomical cuts.
    cut=min(b,t+int((b-t)*keep))
    im=im.crop((l,t,r,cut))
    return im

def crop_hero_portrait(path: Path) -> Image.Image:
    return crop_portrait(path,.55)

def tilted_plate(size: tuple[int,int], fill=(10,18,31,248), outline=(74,135,190,220), angle=-2.2) -> Image.Image:
    w,h=size
    plate=Image.new("RGBA",(w,h),(0,0,0,0))
    d=ImageDraw.Draw(plate)
    d.rounded_rectangle((13,13,w-13,h-13),radius=9,fill=fill,outline=outline,width=3)
    d.rounded_rectangle((23,23,w-23,h-23),radius=5,outline=(255,255,255,24),width=1)
    return plate.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)

def add_popout_card(canvas: Image.Image, character: dict, x: int, y: int, phase: float, index: int):
    """Still character portrait inside a tilted photo card; selected upper silhouette pops out."""
    card_w,card_h=276,314
    aura=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    cid=int(character["id"])
    plate=tilted_plate((card_w,card_h),fill=(8,14,25,250),outline=(*aura,235),angle=-1.7 if index%2==0 else 1.5)
    px=x+(card_w-plate.width)//2; py=y+(card_h-plate.height)//2
    shadow=Image.new("RGBA",plate.size,(0,0,0,0))
    shadow.putalpha(plate.getchannel("A").filter(ImageFilter.GaussianBlur(9)))
    canvas.alpha_composite(ImageChops.offset(shadow,5,8),(px,py))
    canvas.alpha_composite(plate,(px,py))
    # Quiet inner photo surface and animated energy behind the character.
    inner=Image.new("RGBA",canvas.size,(0,0,0,0)); idraw=ImageDraw.Draw(inner)
    idraw.rounded_rectangle((x+8,y+9,x+card_w-8,y+card_h-49),radius=5,fill=(5,10,18,210))
    canvas.alpha_composite(inner)
    aura_layer=aura_ribbons((card_w-12,card_h-58),aura,secondary,phase+index*.23,.92)
    canvas.alpha_composite(aura_layer,(x+6,y+5))
    # Pose-specific portrait crop: keep the face, shoulders, arms and upper torso large.
    keep=PORTRAIT_KEEP.get(cid,.65)
    art=crop_portrait(ROOT/character["art"],keep)
    art.thumbnail((card_w-18,card_h-55),Image.Resampling.LANCZOS)
    ax=x+(card_w-art.width)//2
    ay=y+8+(card_h-64-art.height)//2
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
    # Rear image is clipped to the photo viewport.
    rear_mask=Image.new("L",canvas.size,0)
    ImageDraw.Draw(rear_mask).rounded_rectangle((x+9,y+10,x+card_w-9,y+card_h-49),radius=4,fill=255)
    canvas.alpha_composite(Image.composite(layer,transparent,rear_mask))
    # The upper silhouette crosses the top edge; Broly Fury's forward fist gets extra reach.
    ratio={730:.66,508:.48,495:.50,586:.44,680:.48,748:.50,754:.48,717:.46}.get(cid,.48)
    fw,fh=art.size
    pop=Image.new("L",canvas.size,0)
    points=[(ax+int(fw*.04),ay+int(fh*.38)),
            (ax+int(fw*.08),ay+int(fh*.12)),
            (ax+int(fw*.28),ay-int(fh*.035)),
            (ax+int(fw*.60),ay-int(fh*.045)),
            (ax+int(fw*.91),ay+int(fh*.08)),
            (ax+int(fw*.99),ay+int(fh*ratio)),
            (ax+int(fw*.82),ay+int(fh*ratio)),
            (ax+int(fw*.62),ay+int(fh*ratio*.94)),
            (ax+int(fw*.38),ay+int(fh*ratio)),
            (ax+int(fw*.16),ay+int(fh*ratio*.88))]
    ImageDraw.Draw(pop).polygon(points,fill=255)
    front_shadow=layer.filter(ImageFilter.GaussianBlur(5))
    front_shadow.putalpha(ImageChops.multiply(front_shadow.getchannel("A"),pop))
    canvas.alpha_composite(ImageChops.offset(front_shadow,4,6))
    canvas.alpha_composite(Image.composite(layer,transparent,pop))
    # Minimal caption, outside the art viewport.
    d=ImageDraw.Draw(canvas)
    d.line((x+8,y+card_h-46,x+card_w-8,y+card_h-46),fill=(*aura,175),width=1)
    d.text((x+13,y+card_h-34),character.get("display",character["name"]).upper()[:17],font=FONT_NAME,fill=ICE)
    rarity="ULTRA" if character["rarity"]=="ULTRA" else "LEGEND"
    d.text((x+card_w-13,y+card_h-32),rarity,font=FONT_META,fill=(*aura,255),anchor="ra")

def render_showcase(characters):
    frames=[]
    positions=[(20+col*292,24+row*370) for row in range(2) for col in range(4)]
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        # Transparent canvas; no grid, circles, random lightning, play controls or extra UI.
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        for i,(character,(x,y)) in enumerate(zip(characters,positions)):
            add_popout_card(canvas,character,x,y,phase,i)
        frames.append(canvas)
    return frames

def render_hero(hero):
    frames=[]
    art=crop_hero_portrait(ROOT/hero["art"])
    art.thumbnail((430,435),Image.Resampling.LANCZOS)
    aura=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(0,0,0,0))
        d=ImageDraw.Draw(canvas)
        # Simple identity typography; the character/card remain the dominant element.
        d.text((48,158),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((52,222,270,228),radius=3,fill=CYAN)
        d.text((52,260),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((52,318),"Still building.",font=font(20),fill=(190,208,232,255))
        d.text((52,492),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((52,520),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
        card_w,card_h=500,470
        plate=tilted_plate((card_w,card_h),fill=(7,14,25,246),outline=(57,197,255,240),angle=-1.5)
        px,py=640,40
        shadow=Image.new("RGBA",plate.size,(0,0,0,0))
        shadow.putalpha(plate.getchannel("A").filter(ImageFilter.GaussianBlur(12)))
        canvas.alpha_composite(ImageChops.offset(shadow,7,10),(px,py))
        canvas.alpha_composite(plate,(px,py))
        energy=aura_ribbons((card_w-14,card_h-18),aura,secondary,phase,1.0)
        canvas.alpha_composite(energy,(px+7,py+7))
        ax=px+(card_w-art.width)//2; ay=py+20+(card_h-52-art.height)//2
        layer=Image.new("RGBA",canvas.size,(0,0,0,0)); layer.alpha_composite(art,(ax,ay))
        transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
        rear=Image.new("L",canvas.size,0)
        ImageDraw.Draw(rear).rounded_rectangle((px+12,py+12,px+card_w-12,py+card_h-48),radius=5,fill=255)
        canvas.alpha_composite(Image.composite(layer,transparent,rear))
        pop=Image.new("L",canvas.size,0)
        fw,fh=art.size
        ImageDraw.Draw(pop).polygon([(ax+int(fw*.04),ay+int(fh*.40)),(ax+int(fw*.08),ay+int(fh*.12)),(ax+int(fw*.27),ay-int(fh*.04)),(ax+int(fw*.65),ay-int(fh*.04)),(ax+int(fw*.94),ay+int(fh*.12)),(ax+int(fw*.99),ay+int(fh*.53)),(ax+int(fw*.82),ay+int(fh*.57)),(ax+int(fw*.62),ay+int(fh*.52)),(ax+int(fw*.38),ay+int(fh*.57)),(ax+int(fw*.16),ay+int(fh*.51))],fill=255)
        shadow=layer.filter(ImageFilter.GaussianBlur(7))
        shadow.putalpha(ImageChops.multiply(shadow.getchannel("A"),pop))
        canvas.alpha_composite(ImageChops.offset(shadow,6,8))
        canvas.alpha_composite(Image.composite(layer,transparent,pop))
        # Broken top edge exposes the 3D silhouette without drawing over the body.
        d=ImageDraw.Draw(canvas)
        d.line((px+12,py+12,px+150,py+12),fill=CYAN,width=4)
        d.line((px+345,py+12,px+card_w-12,py+12),fill=CYAN,width=4)
        d.line((px+12,py+12,px+12,py+card_h-48),fill=(105,180,255,220),width=2)
        d.line((px+card_w-12,py+12,px+card_w-12,py+card_h-48),fill=(105,180,255,220),width=2)
        d.line((px+12,py+card_h-48,px+card_w-12,py+card_h-48),fill=CYAN,width=2)
        frames.append(canvas)
    return frames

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

def aura_ribbons(size: tuple[int,int], primary: tuple[int,int,int], secondary: tuple[int,int,int], phase: float, strength: float=1.0) -> Image.Image:
    """Broly-reference energy: irregular flame tongues and moving broken arcs, never UI rings."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    def curve(points, color, width, shift, alpha=190):
        p0,p1,p2,p3=points
        samples=[]
        for k in range(84):
            u=k/83; v=1-u
            x=v**3*p0[0]+3*v*v*u*p1[0]+3*v*u*u*p2[0]+u**3*p3[0]
            y=v**3*p0[1]+3*v*v*u*p1[1]+3*v*u*u*p2[1]+u**3*p3[1]
            wobble=math.sin(u*math.pi*4+phase*1.7+shift)*.012 + math.sin(u*math.pi*9-phase+shift)*.004
            x+=wobble*math.cos(u*math.pi*2)*w
            y+=wobble*math.sin(u*math.pi*2)*h
            samples.append((int(x),int(y)))
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).line(samples,fill=(*color,int(alpha*.42*strength)),width=width+9,joint="curve")
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
        d=ImageDraw.Draw(out)
        d.line(samples,fill=(*color,int(alpha*strength)),width=width,joint="curve")
        d.line(samples,fill=(min(255,color[0]+65),min(255,color[1]+65),min(255,color[2]+65),int(alpha*.52*strength)),width=max(1,width//2),joint="curve")
    # Asymmetric sweeping currents around the silhouette.
    paths=[
      (primary,((.17,.78),(.01,.56),(.08,.20),(.38,.07)),4,.2),
      (secondary,((.57,.04),(.92,.13),(.99,.40),(.82,.68)),3,1.4),
      (primary,((.12,.66),(.20,.92),(.48,1.02),(.78,.86)),4,2.7),
      (secondary,((.88,.30),(.99,.47),(.91,.72),(.72,.91)),2,3.8),
      (primary,((.32,.02),(.22,.16),(.12,.28),(.08,.43)),2,4.6),
    ]
    for color,pts,width,shift in paths:
        curve(tuple((int(x*w),int(y*h)) for x,y in pts),color,width,shift,172)
    # Tapered, broken flame tongues. Their lengths and bends change each frame.
    d=ImageDraw.Draw(out)
    for i in range(17):
        side=-1 if i%2==0 else 1
        t=(i+.5)/17
        x=int(w*(.045+.91*t))
        base_y=int(h*(.20+.67*((i*7)%17)/16))
        length=int(h*(.035+.085*(.5+.5*math.sin(phase*1.6+i*2.1))))
        bend=int(math.sin(phase*1.3+i*1.9)*w*.025)
        pts=[(x,base_y),(x+side*3+bend//3,base_y-length//3),
             (x+bend,base_y-length),(x+bend+side*4,base_y-length-int(length*.18))]
        color=primary if i%3 else secondary
        d.line(pts,fill=(*color,int(145*strength)),width=2)
    # Small energy fragments orbit the aura perimeter, not the character's face.
    for i in range(13):
        ang=(i/13)*math.tau+phase*.72
        rx=w*(.43+.025*math.sin(i*2.2)); ry=h*(.43+.035*math.cos(i*1.7))
        cx=w*.5+math.cos(ang)*rx; cy=h*.5+math.sin(ang)*ry
        length=5+int(5*(.5+.5*math.sin(phase*2+i)))
        dx=math.cos(ang+.7)*length; dy=math.sin(ang+.7)*length
        color=secondary if i%3==0 else primary
        d.line((int(cx-dx),int(cy-dy),int(cx+dx),int(cy+dy)),fill=(*color,int(170*strength)),width=2)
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
        alpha_masks.append(rgba.getchannel("A").point(lambda a: 255 if a < 12 else 0))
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


if __name__ == "__main__":
    main()
