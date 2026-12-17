#!/usr/bin/env python3
"""Single-source renderer for transparent character aura GIFs and live data animation."""
from __future__ import annotations
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"assets"
W,H=1200,780
FRAMES,DURATION=12,140
NAVY=(7,11,19)
ICE=(230,241,255)
SKY=(121,192,255)
CYAN=(57,197,255)

def font(size: int,bold: bool=False):
    candidates=[
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).is_file(): return ImageFont.truetype(path,size)
    return ImageFont.load_default()

FONT_TITLE=font(34,True)
FONT_NAME=font(18,True)
FONT_META=font(10)
FONT_SMALL=font(9)

def load_art(path: Path) -> Image.Image:
    im=Image.open(path).convert("RGBA")
    bbox=im.getchannel("A").getbbox()
    if not bbox: raise ValueError(f"Empty transparent character artwork: {path}")
    return im.crop(bbox)

def aura_ribbons(size,primary,secondary,phase,strength=1.0,style="swirl"):
    """Broly-reference aura: still character, moving irregular flame ribbons, transparent canvas."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    # Each entry is a broken arc around the silhouette, not a complete ring.
    specs=[
        (primary,-2.55,-.35,.43,.47,0.0),
        (secondary,-.25,1.45,.49,.43,1.8),
        (primary,1.55,3.45,.45,.50,3.2),
        (secondary,3.35,4.75,.50,.42,4.4),
        (primary,4.85,6.10,.46,.48,5.3),
    ]
    if style=="fire":
        specs=[(c,a,b,rx,ry,o) for c,a,b,rx,ry,o in specs]
    for idx,(color,start,end,rx,ry,offset) in enumerate(specs):
        shift=phase*(.62 if idx%2==0 else -.48)+offset
        pts=[]
        steps=76
        for k in range(steps):
            u=k/(steps-1)
            angle=start+(end-start)*u+shift*.10
            ripple=(.018*math.sin(phase*1.3+u*8+offset)
                    +.010*math.sin(phase*2.1+u*17+idx))
            radius=1+ripple
            x=w*(.5+math.cos(angle)*rx*radius)
            y=h*(.5+math.sin(angle)*ry*radius)
            # A slow traveling wave makes the ribbon itself flow rather than pulse in place.
            x+=math.sin(u*math.pi*2-phase*1.25+offset)*w*.012
            y+=math.cos(u*math.pi*2-phase*1.05+offset)*h*.010
            pts.append((int(x),int(y)))
        glow=Image.new("RGBA",size,(0,0,0,0))
        gd=ImageDraw.Draw(glow)
        gd.line(pts,fill=(*color,int(115*strength)),width=12,joint="curve")
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7)))
        d=ImageDraw.Draw(out)
        for k in range(len(pts)-1):
            u=k/(len(pts)-1)
            taper=max(.08,math.sin(math.pi*u)**.65)
            width=max(1,int((1.2+4.2*taper)*strength))
            alpha=int((80+150*taper)*strength)
            d.line((pts[k],pts[k+1]),fill=(*color,alpha),width=width)
        # One bright inner filament keeps the energy crisp at small GitHub display sizes.
        hot=tuple(min(255,c+48) for c in color)
        d.line(pts,fill=(*hot,int(90*strength)),width=1)
    # Detached flame tips are attached to the flow direction, not random debris.
    for i in range(6):
        angle=(i*math.tau/6)+phase*(.35 if i%2==0 else -.28)
        cx=w*.5+math.cos(angle)*w*.43
        cy=h*.5+math.sin(angle)*h*.43
        tangent=(-math.sin(angle),math.cos(angle))
        length=h*(.045+.018*(.5+.5*math.sin(phase*1.4+i)))
        p0=(int(cx-tangent[0]*length*.45),int(cy-tangent[1]*length*.45))
        p1=(int(cx+tangent[0]*length*.15),int(cy+tangent[1]*length*.15))
        p2=(int(cx+tangent[0]*length*.65+math.cos(angle)*7),
            int(cy+tangent[1]*length*.65+math.sin(angle)*7))
        d=ImageDraw.Draw(out)
        d.line((p0,p1,p2),fill=(*secondary,190),width=3)
    return out


def portrait_art(character,target=(254,252)):
    """Character-specific upper-body crop; preserves original art and transparent silhouette."""
    art=load_art(ROOT/character["art"])
    ratio=float(character.get("portrait_crop",.62))
    ratio=max(.42,min(.96,ratio))
    l,t,r,b=art.getchannel("A").getbbox()
    crop_bottom=min(b,t+max(1,int((b-t)*ratio)))
    # Preserve the original pose width; trim only below the authored portrait boundary.
    art=art.crop((l,t,r,crop_bottom))
    tw,th=target
    scale=min(tw/art.width,th/art.height)
    return art.resize((max(1,int(art.width*scale)),max(1,int(art.height*scale))),Image.Resampling.LANCZOS)


def add_popout_card(canvas,character,x,y,phase,index):
    """Minimal photo-card: aura behind, still upper-body art in front, open top pop-out."""
    card_w,card_h=276,314
    primary=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    # Soft card shadow and dark photo surface; all outside pixels remain transparent.
    shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
    ImageDraw.Draw(shadow).rounded_rectangle((x+7,y+9,x+card_w+7,y+card_h+9),radius=7,fill=(0,0,0,105))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x,y,x+card_w,y+card_h),radius=6,fill=(7,12,22,238),outline=(220,235,255,225),width=3)
    # The aura is isolated behind the character and animates independently.
    style=character.get("aura_motion","swirl")
    aura=aura_ribbons((card_w+34,card_h-48),primary,secondary,phase+index*.31,.92,style)
    canvas.alpha_composite(aura,(x-17,y+8))
    # A simple inner photo window and small header; no radar, grid or fake controls.
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x+7,y+7,x+card_w-7,y+card_h-47),radius=3,outline=(105,145,185,120),width=1)
    d.text((x+12,y+12),character.get("display",character["name"]).upper()[:18],font=FONT_META,fill=(180,207,235,225))
    d.line((x+12,y+29,x+card_w-12,y+29),fill=(110,150,195,90),width=1)
    # Pose-aware crop: the image itself does not bob, rotate, breathe or distort.
    art=portrait_art(character,(254,245))
    ax=x+(card_w-art.width)//2
    ay=y+42
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    # Crop only at the portrait window's lower edge; top silhouette is allowed to break out.
    visible=Image.new("L",canvas.size,0)
    ImageDraw.Draw(visible).rectangle((x-16,y-28,x+card_w+16,y+card_h-48),fill=255)
    transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
    # Depth shadow follows the same alpha silhouette and sits behind the foreground cutout.
    shadow_alpha=layer.getchannel("A").filter(ImageFilter.GaussianBlur(5))
    shadow_rgba=Image.new("RGBA",canvas.size,(0,0,0,0))
    shadow_rgba.paste((0,0,0,120),(0,0,canvas.width,canvas.height))
    shadow_rgba.putalpha(shadow_alpha)
    canvas.alpha_composite(ImageChops.offset(Image.composite(shadow_rgba,transparent,visible),4,6))
    canvas.alpha_composite(Image.composite(layer,transparent,visible))
    # Restore only the bottom footer after the portrait; no play button or fake UI.
    d=ImageDraw.Draw(canvas)
    d.rectangle((x+2,y+card_h-45,x+card_w-2,y+card_h-2),fill=(5,10,18,250))
    d.text((x+12,y+card_h-31),character.get("display",character["name"]).upper()[:18],font=FONT_NAME,fill=ICE)
    d.text((x+12,y+card_h-13),character.get("code",""),font=FONT_META,fill=SKY)
    # Selective out-of-bounds card edge: leave a visible break behind the head/shoulders.
    d.line((x,y+38,x,y+card_h-46),fill=(*primary,225),width=2)
    d.line((x+card_w,y+38,x+card_w,y+card_h-46),fill=(*primary,225),width=2)
    d.line((x,y+card_h-46,x+card_w,y+card_h-46),fill=(220,235,255,205),width=2)

def render_showcase(characters):
    frames=[]
    positions=[(20+col*292,28+row*370) for row in range(2) for col in range(4)]
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        for i,(character,(x,y)) in enumerate(zip(characters,positions)):
            add_popout_card(canvas,character,x,y,phase,i)
        frames.append(canvas)
    return frames

def render_hero(hero):
    """Minimal profile hero: original still character, animated aura and selective card pop-out."""
    frames=[]
    primary=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    art=portrait_art(hero,(470,438))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(0,0,0,0))
        d=ImageDraw.Draw(canvas)
        # Left identity panel is restrained and remains static across frames.
        d.rounded_rectangle((48,112,438,408),radius=5,fill=(9,17,31,232),outline=(94,160,225,210),width=2)
        d.text((78,162),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((78,250,294,256),radius=2,fill=CYAN)
        d.text((78,282),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((78,334),"Still building.",font=font(21),fill=(190,208,232,255))
        d.text((78,372),"MRAIHAN-XXL  ·  PROFILE 2026",font=FONT_SMALL,fill=(139,148,158,255))
        # Photo-card base and aura behind the cutout.
        x1,y1,x2,y2=625,72,1125,510
        d=ImageDraw.Draw(canvas)
        card_shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
        ImageDraw.Draw(card_shadow).rounded_rectangle((x1+9,y1+12,x2+9,y2+12),radius=8,fill=(0,0,0,125))
        canvas.alpha_composite(card_shadow.filter(ImageFilter.GaussianBlur(10)))
        d.rounded_rectangle((x1,y1,x2,y2),radius=6,fill=(6,12,22,238),outline=(225,239,255,235),width=4)
        aura=aura_ribbons((x2-x1+54,y2-y1+42),primary,secondary,phase,1.0,hero.get("aura_motion","swirl"))
        canvas.alpha_composite(aura,(x1-27,y1-16))
        # Open top rail creates a real out-of-bounds silhouette break.
        d=ImageDraw.Draw(canvas)
        d.line((x1,y1,x1+112,y1),fill=CYAN,width=5)
        d.line((x1+370,y1,x2,y1),fill=CYAN,width=5)
        d.line((x1,y1,x1,y2),fill=(135,190,245,230),width=3)
        d.line((x2,y1,x2,y2),fill=(135,190,245,230),width=3)
        d.line((x1,y2,x2,y2),fill=CYAN,width=3)
        # Character artwork remains pixel-static; only aura ribbons animate.
        ax=x1+(x2-x1-art.width)//2
        ay=y1+22
        layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(art,(ax,ay))
        clip=Image.new("L",canvas.size,0)
        ImageDraw.Draw(clip).rectangle((x1-20,y1-38,x2+20,y2-3),fill=255)
        transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
        sh=layer.getchannel("A").filter(ImageFilter.GaussianBlur(7))
        shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
        shadow.paste((0,0,0,135),(0,0,canvas.width,canvas.height))
        shadow.putalpha(sh)
        canvas.alpha_composite(ImageChops.offset(Image.composite(shadow,transparent,clip),6,8))
        canvas.alpha_composite(Image.composite(layer,transparent,clip))
        d=ImageDraw.Draw(canvas)
        d.text((48,474),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((48,500),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
        frames.append(canvas)
    return frames

def save_gif(frames: list[Image.Image],path: Path) -> None:
    """Write a looping GIF with a dedicated transparent palette index."""
    if not frames: raise ValueError(f"No frames supplied for {path}")
    rgba=[frame.convert("RGBA") for frame in frames]
    size=rgba[0].size
    if any(frame.size!=size for frame in rgba): raise ValueError("GIF frames have inconsistent sizes")
    first=Image.new("RGB",size,(0,0,0))
    first.paste(rgba[0].convert("RGB"),mask=rgba[0].getchannel("A"))
    palette=first.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    palette_data=palette.getpalette()[:768]
    palette_data += [0]*(768-len(palette_data))
    palette_data[765:768]=[0,0,0]
    encoded=[]
    for frame in rgba:
        rgb=Image.new("RGB",size,(0,0,0))
        rgb.paste(frame.convert("RGB"),mask=frame.getchannel("A"))
        q=rgb.quantize(palette=palette,dither=Image.Dither.FLOYDSTEINBERG)
        q.putpalette(palette_data)
        mask=frame.getchannel("A").point(lambda value:255 if value<96 else 0)
        q.paste(255,mask=mask)
        encoded.append(q)
    encoded[0].save(path,save_all=True,append_images=encoded[1:],
                    duration=DURATION,loop=0,disposal=2,
                    transparency=255,optimize=False)
    check=Image.open(path)
    if check.format!="GIF" or getattr(check,"n_frames",1)!=len(frames):
        raise RuntimeError(f"GIF frame validation failed: {path}")
    if "transparency" not in check.info:
        raise RuntimeError(f"GIF transparency validation failed: {path}")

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
    data=json.loads((ROOT/"data"/"characters.json").read_text(encoding="utf-8"))
    supports=[c for c in data["characters"] if c["role"]=="support"]
    hero=next(c for c in data["characters"] if c["role"]=="hero")
    if len(supports)!=8: raise SystemExit(f"Expected 8 showcase characters, got {len(supports)}")
    save_gif(render_showcase(supports),OUT/"character-showcase-animated.gif")
    save_gif(render_hero(hero),OUT/"cover-animated.gif")
    save_gif(render_dashboard(),OUT/"intel-dashboard-animated.gif")

if __name__=="__main__":
    main()
