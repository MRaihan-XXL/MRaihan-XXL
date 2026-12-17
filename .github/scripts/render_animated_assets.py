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

def aura_ribbons(size,primary,secondary,phase,strength=1.0):
    """Smooth broken flame currents; no radar circles, zigzag lightning or random debris."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    paths=[
        (primary,((.10,.78),(.00,.53),(.08,.20),(.39,.06)),0.0),
        (secondary,((.60,.04),(.86,.00),(.98,.18),(.92,.43)),1.2),
        (primary,((.13,.88),(.20,1.00),(.43,.97),(.56,.83)),2.4),
        (secondary,((.93,.27),(1.00,.48),(.88,.72),(.72,.88)),3.6),
        (primary,((.31,.04),(.20,.16),(.12,.31),(.08,.48)),4.7),
    ]
    def bezier(p0,p1,p2,p3,u):
        v=1-u
        return (v**3*p0[0]+3*v*v*u*p1[0]+3*v*u*u*p2[0]+u**3*p3[0],
                v**3*p0[1]+3*v*v*u*p1[1]+3*v*u*u*p2[1]+u**3*p3[1])
    for color,coords,offset in paths:
        p=[(x*w,y*h) for x,y in coords]
        pts=[]
        for k in range(72):
            u=k/71
            x,y=bezier(*p,u)
            wobble=math.sin(u*math.pi*3+phase*1.7+offset)*h*.012
            x+=wobble*math.cos(u*math.pi*2+offset)
            y+=wobble*math.sin(u*math.pi*2+offset)
            pts.append((int(x),int(y)))
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).line(pts,fill=(*color,int(135*strength)),width=13,joint="curve")
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8)))
        d=ImageDraw.Draw(out)
        for k in range(len(pts)-1):
            u=k/(len(pts)-1)
            width=max(1,int((2+5*math.sin(math.pi*u))*strength))
            alpha=int((105+105*math.sin(math.pi*u))*strength)
            d.line((pts[k],pts[k+1]),fill=(*color,alpha),width=width)
        hot=tuple(min(255,c+60) for c in color)
        d.line(pts,fill=(*hot,int(95*strength)),width=1)
    # A few short, tapered detached aura tongues at the outside edge.
    for i in range(5):
        side=-1 if i%2==0 else 1
        x=w*(.07 if side<0 else .93)+math.sin(phase+i)*w*.015
        y=h*(.20+i*.14)+math.sin(phase*1.2+i*2)*h*.025
        length=h*(.055+.025*(.5+.5*math.sin(phase*1.5+i)))
        p0=(int(x),int(y+length*.5))
        p1=(int(x+side*w*.02),int(y+length*.12))
        p2=(int(x-side*w*.01),int(y-length*.28))
        p3=(int(x+side*w*.03),int(y-length*.58))
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).line((p0,p1,p2,p3),fill=(*secondary,int(125*strength)),width=7)
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
        ImageDraw.Draw(out).line((p0,p1,p2,p3),fill=(*secondary,int(205*strength)),width=2)
    return out

def add_popout_card(canvas,character,x,y,phase,index):
    """Broly-reference portrait: still artwork, flowing aura, foreground cutout."""
    card_w,card_h=276,314
    primary=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    window_bottom=y+card_h-42
    # Card shadow and matte sit behind every foreground character pixel.
    shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
    sd=ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x+7,y+9,x+card_w+7,y+card_h+9),radius=5,fill=(0,0,0,145))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((x,y,x+card_w,y+card_h),radius=4,fill=(7,12,22,238),outline=(222,236,255,210),width=3)
    # Aura is a separate transparent layer and never covers the character.
    aura=aura_ribbons((card_w+28,card_h-38),primary,secondary,phase+index*.29,.78)
    canvas.alpha_composite(aura,(x-14,y+13))
    # Original full cutout is preserved. Oversize slightly; crop only at the
    # bottom of the portrait window, never through the head, hand or shoulders.
    art=load_art(ROOT/character["art"])
    target_w=card_w+24
    scale=target_w/art.width
    art=art.resize((target_w,max(1,int(art.height*scale))),Image.Resampling.LANCZOS)
    ax=x+(card_w-art.width)//2
    ay=y-20
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    # A subtle offset shadow creates real depth without adding a fake outline.
    alpha=layer.getchannel("A")
    char_shadow=Image.new("RGBA, canvas.size, (0,0,0,0)")
    char_shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(6)))
    shadow_rgb=Image.new("RGBA",canvas.size,(0,0,0,0))
    shadow_rgb.paste((0,0,0,125),(0,0,canvas.width,canvas.height))
    shadow_rgb.putalpha(char_shadow.getchannel("A"))
    shadow_rgb=ImageChops.offset(shadow_rgb,5,7)
    # Keep only the silhouette that is actually above the card or inside its window.
    clip=Image.new("L",canvas.size,0)
    ImageDraw.Draw(clip).rectangle((x-16,y-42,x+card_w+16,window_bottom),fill=255)
    transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
    canvas.alpha_composite(Image.composite(shadow_rgb,transparent,clip))
    canvas.alpha_composite(Image.composite(layer,transparent,clip))
    # Draw the frame rails after the matte but before the character would be ideal;
    # here they are redrawn only in the empty edge gutters, never over the silhouette.
    d=ImageDraw.Draw(canvas)
    d.line((x,y+18,x+62,y+18),fill=(*primary,235),width=3)
    d.line((x+card_w-62,y+18,x+card_w,y+18),fill=(*primary,235),width=3)
    d.line((x,y+18,x,window_bottom),fill=(*primary,210),width=2)
    d.line((x+card_w,y+18,x+card_w,window_bottom),fill=(*primary,210),width=2)
    d.line((x,window_bottom,x+card_w,window_bottom),fill=(*primary,225),width=2)
    # Metadata footer remains behind the portrait and is intentionally minimal.
    d.rectangle((x,y+card_h-40,x+card_w,y+card_h),fill=(5,10,18,248))
    d.text((x+10,y+card_h-29),character.get("display",character["name"]).upper()[:18],font=FONT_NAME,fill=ICE)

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
    frames=[]
    art=load_art(ROOT/hero["art"])
    target_w=490
    scale=target_w/art.width
    art=art.resize((target_w,max(1,int(art.height*scale))),Image.Resampling.LANCZOS)
    primary=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(1200,560),(0,0,0,0))
        d=ImageDraw.Draw(canvas)
        d.text((48,150),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((52,262,270,268),radius=3,fill=CYAN)
        d.text((52,286),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((52,344),"Still building.",font=font(20),fill=(190,208,232,255))
        d.text((52,492),"SUPER SAIYAN GOD SS VEGITO",font=FONT_NAME,fill=ICE)
        d.text((52,520),"ULTRA  ·  DBL61-01U  ·  MAIN IDENTITY",font=FONT_META,fill=SKY)
        x1,y1,x2,y2=650,80,1145,510
        d=ImageDraw.Draw(canvas)
        # Photo-card shadow, matte and aura are placed first.
        d.rounded_rectangle((x1+8,y1+9,x2+8,y2+9),radius=5,fill=(0,0,0,145))
        d.rectangle((x1,y1,x2,y2),fill=(5,9,15,220),outline=(222,236,255,220),width=3)
        aura=aura_ribbons((x2-x1+24,y2-y1+24),primary,secondary,phase,.82)
        canvas.alpha_composite(aura,(x1-12,y1-12))
        # Open frame: the top rail has a deliberate gap for Vegito's hair.
        d=ImageDraw.Draw(canvas)
        d.line((x1,y1,x1+118,y1),fill=CYAN,width=4)
        d.line((x1+365,y1,x2,y1),fill=CYAN,width=4)
        d.line((x1,y1,x1,y2),fill=(105,180,255,220),width=3)
        d.line((x2,y1,x2,y2),fill=(105,180,255,220),width=3)
        d.line((x1,y2,x2,y2),fill=CYAN,width=3)
        # Character is the foreground plane, drawn AFTER the frame.
        ax=x1+(x2-x1-art.width)//2
        ay=y1-50
        layer=Image.new("RGBA",canvas.size,(0,0,0,0))
        layer.alpha_composite(art,(ax,ay))
        clip=Image.new("L",canvas.size,0)
        ImageDraw.Draw(clip).rectangle((x1-18,y1-58,x2+18,y2),fill=255)
        transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
        alpha=layer.getchannel("A")
        sh=Image.new("RGBA",canvas.size,(0,0,0,0))
        sh.paste((0,0,0,125),(0,0,canvas.width,canvas.height))
        sh.putalpha(alpha.filter(ImageFilter.GaussianBlur(7)))
        sh=ImageChops.offset(sh,6,8)
        canvas.alpha_composite(Image.composite(sh,transparent,clip))
        canvas.alpha_composite(Image.composite(layer,transparent,clip))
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
