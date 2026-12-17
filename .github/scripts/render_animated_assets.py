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
PORTRAIT_KEEP = {508:.52, 495:.54, 586:.53, 680:.52, 730:.74, 748:.54, 754:.55, 717:.52}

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

def save_gif(frames: list[Image.Image], path: Path) -> None:
    """Write an endlessly looping GIF while preserving alpha as a real transparent palette index."""
    if not frames:
        raise ValueError(f"No frames supplied for {path}")
    rgba=[frame.convert("RGBA") for frame in frames]
    size=rgba[0].size
    if any(frame.size != size for frame in rgba):
        raise ValueError("All GIF frames must share one canvas size")
    # Reserve palette index 255 for transparency; quantize visible pixels to 255 colors.
    first=Image.new("RGB",size,(0,0,0))
    first.paste(rgba[0].convert("RGB"),mask=rgba[0].getchannel("A"))
    palette=first.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    palette_data=palette.getpalette()[:768]
    palette_data += [0] * (768-len(palette_data))
    palette_data[255*3:255*3+3]=[0,0,0]
    encoded=[]
    for frame in rgba:
        rgb=Image.new("RGB",size,(0,0,0))
        rgb.paste(frame.convert("RGB"),mask=frame.getchannel("A"))
        q=rgb.quantize(palette=palette,dither=Image.Dither.FLOYDSTEINBERG)
        q.putpalette(palette_data)
        alpha=frame.getchannel("A")
        q_pixels=q.load(); a_pixels=alpha.load()
        for yy in range(size[1]):
            for xx in range(size[0]):
                if a_pixels[xx,yy] < 96:
                    q_pixels[xx,yy]=255
        q.info["transparency"]=255
        encoded.append(q)
    encoded[0].save(path,save_all=True,append_images=encoded[1:],
                    duration=DURATION,loop=0,disposal=2,
                    transparency=255,optimize=False)
    check=Image.open(path)
    if check.format!="GIF" or getattr(check,"n_frames",1)!=len(frames):
        raise RuntimeError(f"GIF validation failed after writing {path}")
    if "transparency" not in check.info:
        raise RuntimeError(f"GIF lost transparency metadata: {path}")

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
    """Transparent, irregular flame aura inspired by the supplied Broly motion reference."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    # Side-biased flame tongues: tapered, broken, asymmetric, never concentric.
    flames=[
        (.10,.82,.18,.30,0),(.18,.70,.14,.44,1),(.27,.87,.11,.26,0),
        (.82,.84,.16,.36,1),(.91,.67,.13,.48,0),(.75,.92,.10,.24,1),
        (.42,.08,.10,.22,0),(.62,.05,.12,.25,1)
    ]
    for i,(bx,by,bend,reach,alt) in enumerate(flames):
        sway=math.sin(phase*1.8+i*1.7)*w*.025
        lift=math.sin(phase*1.25+i*2.1)*h*.025
        x=w*bx+sway; y=h*by+lift
        tipx=x+(1 if i%2 else -1)*w*bend*.55+sway*.35
        tipy=y-h*reach*(.78+.22*math.sin(phase*1.4+i))
        midx=(x+tipx)/2+(1 if i%2 else -1)*w*.025
        midy=(y+tipy)/2
        width=w*(.018+.008*(.5+.5*math.sin(phase+i)))
        poly=[(int(x-width*.35),int(y)),(int(x+width*.35),int(y)),
              (int(midx+width*.55),int(midy)),(int(tipx),int(tipy)),
              (int(midx-width*.25),int(midy+5))]
        color=secondary if alt else primary
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).polygon(poly,fill=(*color,int(100*strength)))
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(out).polygon(poly,fill=(*color,int(145*strength)))
        # A narrow hot core gives the aura a layered flame edge.
        ImageDraw.Draw(out).line((int(x),int(y),int(midx),int(midy),int(tipx),int(tipy)),
                                 fill=(min(255,color[0]+70),min(255,color[1]+70),min(255,color[2]+70),int(190*strength)),width=2)
    # Separate curved energy slashes, intentionally not connected into rings.
    for i in range(6):
        side=-1 if i%2==0 else 1
        base_x=w*(.07 if side<0 else .93)+math.sin(phase+i)*w*.018
        base_y=h*(.22+(i//2)*.27)+math.sin(phase*1.4+i*1.9)*h*.035
        length=h*(.08+.035*(.5+.5*math.sin(phase*1.7+i)))
        points=[(int(base_x),int(base_y+length*.45)),
                (int(base_x+side*w*.025),int(base_y+length*.10)),
                (int(base_x+side*w*.012),int(base_y-length*.28)),
                (int(base_x+side*w*.045),int(base_y-length*.55))]
        color=secondary if i%3==0 else primary
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).line(points,fill=(*color,int(130*strength)),width=7)
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
        ImageDraw.Draw(out).line(points,fill=(*color,int(210*strength)),width=2)
    # A few detached sparks orbit the outside silhouette; no debris burst underneath.
    for i in range(7):
        ang=math.tau*i/7+phase*.55
        cx=w*.5+math.cos(ang)*w*.46
        cy=h*.5+math.sin(ang)*h*.46
        length=3+int(3*(.5+.5*math.sin(phase*2+i)))
        dx=math.cos(ang+.8)*length; dy=math.sin(ang+.8)*length
        color=secondary if i%3==0 else primary
        ImageDraw.Draw(out).line((int(cx-dx),int(cy-dy),int(cx+dx),int(cy+dy)),
                                 fill=(*color,int(170*strength)),width=2)
    return out

def add_popout_card(canvas: Image.Image, character: dict, x: int, y: int, phase: float, index: int):
    """Minimal transparent aura portrait: still cutout, upper silhouette breaks a clean photo frame."""
    card_w,card_h=276,314
    aura=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    cid=int(character["id"])
    # Clean photo window; no tilted card, fake social controls, radar, or decorative UI.
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x,y+16,x+card_w,y+card_h-42),radius=3,
                        fill=(7,12,20,225),outline=(*aura,210),width=2)
    energy=aura_ribbons((card_w-12,card_h-62),aura,secondary,phase+index*.31,.95)
    canvas.alpha_composite(energy,(x+6,y+18))
    # Per-pose upper crop; retain enough chest/arm to keep each pose recognizable.
    keep=PORTRAIT_KEEP.get(cid,.58)
    art=crop_portrait(ROOT/character["art"],keep)
    art.thumbnail((card_w-12,card_h-58),Image.Resampling.LANCZOS)
    ax=x+(card_w-art.width)//2
    ay=y-6
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
    rear=Image.new("L",canvas.size,0)
    ImageDraw.Draw(rear).rectangle((x+3,y+18,x+card_w-3,y+card_h-44),fill=255)
    canvas.alpha_composite(Image.composite(layer,transparent,rear))
    # Select the upper silhouette as the foreground plane. The frame is interrupted
    # only where hair/head/shoulders/forward arm emerge, preserving the original pose.
    fw,fh=art.size
    pop=Image.new("L",canvas.size,0)
    # Character-specific front silhouette window, tuned to each source pose.
    shapes={
      730:[(.02,.42),(.10,.12),(.32,.00),(.65,.02),(.98,.30),(.96,.67),(.78,.76),(.57,.68),(.36,.78),(.14,.70)],
      508:[(.12,.30),(.18,.02),(.55,.00),(.86,.12),(.98,.54),(.78,.70),(.50,.62),(.25,.72),(.08,.55)],
      495:[(.08,.26),(.18,.00),(.72,.00),(.94,.22),(.92,.62),(.72,.72),(.42,.66),(.16,.68)],
      586:[(.18,.18),(.25,.00),(.72,.00),(.92,.25),(.85,.72),(.56,.70),(.28,.70),(.10,.48)],
      680:[(.05,.22),(.15,.00),(.72,.00),(.96,.18),(.99,.68),(.72,.75),(.40,.70),(.10,.65)],
      748:[(.08,.18),(.22,.00),(.78,.00),(.96,.20),(.88,.70),(.60,.72),(.32,.66),(.08,.52)],
      754:[(.12,.20),(.24,.00),(.76,.00),(.94,.18),(.90,.68),(.62,.74),(.30,.66),(.08,.48)],
      717:[(.22,.15),(.30,.00),(.72,.00),(.86,.18),(.82,.68),(.58,.76),(.34,.70),(.16,.48)]
    }
    coords=shapes.get(cid,shapes[730])
    pts=[(ax+int(px*fw),ay+int(py*fh)) for px,py in coords]
    ImageDraw.Draw(pop).polygon(pts,fill=255)
    front_shadow=layer.filter(ImageFilter.GaussianBlur(4))
    front_shadow.putalpha(ImageChops.multiply(front_shadow.getchannel("A"),pop))
    canvas.alpha_composite(ImageChops.offset(front_shadow,3,5))
    canvas.alpha_composite(Image.composite(layer,transparent,pop))
    # Open frame only across the protruding top silhouette.
    d=ImageDraw.Draw(canvas)
    d.line((x+3,y+18,x+72,y+18),fill=(*aura,230),width=2)
    d.line((x+card_w-72,y+18,x+card_w-3,y+18),fill=(*aura,230),width=2)
    d.line((x+3,y+18,x+3,y+card_h-44),fill=(*aura,185),width=2)
    d.line((x+card_w-3,y+18,x+card_w-3,y+card_h-44),fill=(*aura,185),width=2)
    d.line((x+3,y+card_h-44,x+card_w-3,y+card_h-44),fill=(*aura,200),width=2)
    # Compact caption strip, no badges that imitate app controls.
    d.rectangle((x,y+card_h-40,x+card_w,y+card_h),fill=(5,10,18,245))
    d.text((x+10,y+card_h-29),character.get("display",character["name"]).upper()[:18],font=FONT_NAME,fill=ICE)

def render_showcase(characters):
    frames=[]
    positions=[(20+col*292,28+row*370) for row in range(2) for col in range(4)]
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        # Transparent canvas: no grid, background texture, circular radar, or play controls.
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        for i,(character,(x,y)) in enumerate(zip(characters,positions)):
            add_popout_card(canvas,character,x,y,phase,i)
        frames.append(canvas)
    return frames

def render_hero(hero):
    frames=[]
    art=crop_hero_portrait(ROOT/hero["art"])
    art.thumbnail((410,410),Image.Resampling.LANCZOS)
    aura=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(0,0,0,0))
        d=ImageDraw.Draw(canvas)
        # Identity typography is quiet and separate from the character.
        d.text((48,158),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((52,222,270,228),radius=3,fill=CYAN)
        d.text((52,260),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((52,318),"Still building.",font=font(20),fill=(190,208,232,255))
        d.text((52,492),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((52,520),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
        card=(650,80,1145,510)
        x1,y1,x2,y2=card
        # A single clean photo frame, not a tilted UI panel.
        d.rectangle(card,fill=(6,12,21,210),outline=CYAN,width=3)
        energy=aura_ribbons((x2-x1-12,y2-y1-12),aura,secondary,phase,1.0)
        canvas.alpha_composite(energy,(x1+6,y1+6))
        ax=x1+(x2-x1-art.width)//2
        ay=y1-38
        layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(art,(ax,ay))
        transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
        rear=Image.new("L",canvas.size,(0))
        ImageDraw.Draw(rear).rectangle((x1+4,y1+4,x2-4,y2-4),fill=255)
        canvas.alpha_composite(Image.composite(layer,transparent,rear))
        fw,fh=art.size
        pop=Image.new("L",canvas.size,0)
        pts=[(ax+int(fw*.06),ay+int(fh*.38)),(ax+int(fw*.14),ay+int(fh*.08)),
             (ax+int(fw*.38),ay-int(fh*.025)),(ax+int(fw*.70),ay-int(fh*.02)),
             (ax+int(fw*.96),ay+int(fh*.22)),(ax+int(fw*.94),ay+int(fh*.62)),
             (ax+int(fw*.72),ay+int(fh*.68)),(ax+int(fw*.46),ay+int(fh*.62)),
             (ax+int(fw*.22),ay+int(fh*.67))]
        ImageDraw.Draw(pop).polygon(pts,fill=255)
        sh=layer.filter(ImageFilter.GaussianBlur(6))
        sh.putalpha(ImageChops.multiply(sh.getchannel("A"),pop))
        canvas.alpha_composite(ImageChops.offset(sh,5,7))
        canvas.alpha_composite(Image.composite(layer,transparent,pop))
        # Frame segments stop around the protruding head/shoulder silhouette.
        d=ImageDraw.Draw(canvas)
        d.line((x1,y1,x1+118,y1),fill=CYAN,width=4)
        d.line((x1+350,y1,x2,y1),fill=CYAN,width=4)
        d.line((x1,y1,x1,y2),fill=CYAN,width=3)
        d.line((x2,y1,x2,y2),fill=CYAN,width=3)
        d.line((x1,y2,x2,y2),fill=CYAN,width=3)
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

if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
