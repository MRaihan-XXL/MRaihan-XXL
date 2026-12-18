#!/usr/bin/env python3
"""Single-source renderer for transparent character aura GIFs and live data animation."""
from __future__ import annotations
import json, math
from datetime import datetime, timezone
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
    """Animate separated, character-colored aura flames with a smooth one-cycle phase."""
    w,h=size
    out=Image.new("RGBA",size,(0,0,0,0))
    profiles={
      "fire":[
        (primary,(-.035,.72),(.015,.48),(.105,.25),(.315,.105),0.0,1.12),
        (primary,(.615,.015),(.755,.075),(.905,.205),(1.035,.435),1.7,.92),
        (secondary,(1.035,.715),(.905,.775),(.795,.895),(.655,.985),3.1,1.05),
        (secondary,(.035,.925),(.155,.805),(.245,.745),(.345,.695),4.5,.86),
      ],
      "electric":[
        (primary,(-.035,.76),(.035,.52),(.145,.30),(.325,.095),0.0,1.12),
        (secondary,(.635,.005),(.765,.105),(.905,.245),(1.035,.465),1.8,.96),
        (primary,(1.035,.72),(.935,.785),(.855,.885),(.745,.985),3.4,.92),
        (secondary,(.035,.925),(.145,.835),(.235,.745),(.315,.635),5.0,.78),
      ],
      "mist":[
        (primary,(-.025,.73),(.045,.52),(.145,.34),(.295,.19),0.0,.86),
        (secondary,(.685,.055),(.805,.155),(.905,.285),(1.025,.465),2.2,.78),
        (primary,(.985,.82),(.855,.885),(.755,.945),(.655,1.015),4.1,.72),
      ],
      "swirl":[
        (primary,(-.035,.77),(.015,.53),(.145,.31),(.345,.105),0.0,1.0),
        (secondary,(.665,.015),(.805,.105),(.925,.275),(1.035,.505),1.9,.9),
        (secondary,(1.035,.78),(.905,.855),(.775,.935),(.635,1.025),3.7,.9),
        (primary,(.035,.925),(.155,.825),(.255,.745),(.365,.685),5.2,.76),
      ],
    }
    paths=profiles.get(style,profiles["swirl"])
    for idx,(color,p0,p1,p2,p3,offset,weight) in enumerate(paths):
        points=[]
        steps=72
        drift_x=math.sin(phase+offset)*w*.045
        drift_y=math.cos(phase*.85+offset)*h*.040
        for k in range(steps):
            u=k/(steps-1); v=1-u
            x=(v**3*p0[0]+3*v*v*u*p1[0]+3*v*u*u*p2[0]+u**3*p3[0])*w
            y=(v**3*p0[1]+3*v*v*u*p1[1]+3*v*u*u*p2[1]+u**3*p3[1])*h
            envelope=math.sin(math.pi*u)**.62
            if style=="fire":
                wave=(math.sin(u*9.0-phase+offset)*.075
                      +math.sin(u*21.0+phase*.8+offset)*.030)
            elif style=="electric":
                wave=math.sin(u*16.0-phase+offset)*.062
                wave=round(wave*7)/7
            elif style=="mist":
                wave=math.sin(u*6.0-phase*.65+offset)*.030
            else:
                wave=(math.sin(u*7.5-phase+offset)*.058
                      +math.sin(u*16.0+phase*.55+offset)*.024)
            x+=wave*w*envelope+drift_x*envelope
            y+=math.cos(u*7.0-phase*.82+offset)*h*.026*envelope+drift_y*envelope
            points.append((int(x),int(y)))
        alpha_scale=.72 if style=="mist" else 1.0
        pulse=.62+.38*(.5+.5*math.sin(phase*1.35+offset+idx*.7))
        glow=Image.new("RGBA",size,(0,0,0,0))
        ImageDraw.Draw(glow).line(points,fill=(*color,int(142*strength*alpha_scale*pulse)),width=max(12,int(20*weight)))
        out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7.5)))
        draw=ImageDraw.Draw(out)
        hot=tuple(min(255,c+50) for c in color)
        for k in range(len(points)-1):
            u=k/(len(points)-1)
            taper=max(.02,math.sin(math.pi*u)**.56)
            traveling=.58+.42*(.5+.5*math.sin(phase*1.6-u*8.5+offset))
            width=max(1,int((1.5+10.2*taper)*weight*strength*(.82+.28*traveling)))
            alpha=int((108+142*taper)*strength*alpha_scale*traveling)
            draw.line((points[k],points[k+1]),fill=(*color,alpha),width=width)
        draw.line(points,fill=(*hot,int(142*strength*alpha_scale*pulse)),width=2)
    return out

def portrait_art(character,target=(270,280),fill=False):
    """Fit the transparent portrait inside a fixed card viewport without cutting the silhouette."""
    art=load_art(ROOT/character["art"])
    ratio=float(character.get("portrait_crop",.88))
    ratio=max(.48,min(.94,ratio))
    l,t,r,b=art.getchannel("A").getbbox()
    crop_bottom=min(b,t+max(1,int((b-t)*ratio)))
    art=art.crop((l,t,r,crop_bottom))
    tw,th=target
    scale=max(tw/art.width,th/art.height) if fill else min(tw/art.width,th/art.height)
    nw,nh=max(1,int(round(art.width*scale))),max(1,int(round(art.height*scale)))
    art=art.resize((nw,nh),Image.Resampling.LANCZOS)
    if fill:
        focus=max(0.0,min(1.0,float(character.get("portrait_focus_x",.5))))
        left=int(round(max(0,nw-tw)*focus))
        top=0
        if nh<th:
            top=max(0,(nh-th)//2)
        return art.crop((left,top,left+tw,top+th))
    # Fixed transparent viewport: center horizontally and align to the lower
    # edge so different source aspect ratios never crop heads, shoulders or fists.
    viewport=Image.new("RGBA",(tw,th),(0,0,0,0))
    viewport.alpha_composite(art,((tw-nw)//2,th-nh))
    return viewport


def add_popout_card(canvas,character,x,y,phase,index):
    """Transparent aura + still upper-body cutout crossing a genuinely open card frame."""
    card_w,card_h=276,314
    primary=tuple(bytes.fromhex(character["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(character.get("aura_secondary","#ffffff").lstrip("#")))
    shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
    ImageDraw.Draw(shadow).rounded_rectangle((x+7,y+9,x+card_w+7,y+card_h+9),radius=7,fill=(0,0,0,105))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    d=ImageDraw.Draw(canvas)
    # Photo surface has no complete outline: the top edge is physically interrupted.
    d.rounded_rectangle((x,y,x+card_w,y+card_h),radius=6,fill=(7,12,22,238))
    style=character.get("aura_motion","swirl")
    aura=aura_ribbons((card_w+64,card_h+42),primary,secondary,phase+index*.19,.98,style)
    canvas.alpha_composite(aura,(x-32,y-20))
    # Under-frame rails; the center top opening is reserved for the pop-out silhouette.
    d=ImageDraw.Draw(canvas)
    d.line((x+7,y+38,x+7,y+card_h-46),fill=(130,174,220,190),width=2)
    d.line((x+card_w-7,y+38,x+card_w-7,y+card_h-46),fill=(130,174,220,190),width=2)
    d.line((x+7,y+card_h-46,x+card_w-7,y+card_h-46),fill=(220,235,255,205),width=2)
    d.line((x+7,y+38,x+70,y+38),fill=(*primary,235),width=3)
    d.line((x+card_w-70,y+38,x+card_w-7,y+38),fill=(*primary,235),width=3)
    d.line((x+12,y+29,x+card_w-12,y+29),fill=(110,150,195,75),width=1)
    # The portrait is cover-fitted individually; its upper silhouette exits the frame.
    art=portrait_art(character,(270,280),fill=False)
    ax=x+(card_w-art.width)//2
    ay=y-22
    layer=Image.new("RGBA",canvas.size,(0,0,0,0))
    layer.alpha_composite(art,(ax,ay))
    visible=Image.new("L",canvas.size,0)
    ImageDraw.Draw(visible).rectangle((x-24,y-58,x+card_w+24,y+card_h-48),fill=255)
    transparent=Image.new("RGBA",canvas.size,(0,0,0,0))
    shadow_alpha=layer.getchannel("A").filter(ImageFilter.GaussianBlur(6))
    shadow_rgba=Image.new("RGBA",canvas.size,(0,0,0,0))
    shadow_rgba.paste((0,0,0,132),(0,0,canvas.width,canvas.height))
    shadow_rgba.putalpha(shadow_alpha)
    canvas.alpha_composite(ImageChops.offset(Image.composite(shadow_rgba,transparent,visible),5,7))
    canvas.alpha_composite(Image.composite(layer,transparent,visible))
    # Footer remains crisp and is never covered by the portrait.
    d=ImageDraw.Draw(canvas)
    d.rectangle((x+2,y+card_h-45,x+card_w-2,y+card_h-2),fill=(5,10,18,250))
    d.text((x+12,y+card_h-31),character.get("display",character["name"]).upper()[:18],font=FONT_NAME,fill=ICE)
    d.text((x+12,y+card_h-13),character.get("code",""),font=FONT_META,fill=SKY)
    d.line((x,y+card_h-46,x+card_w,y+card_h-46),fill=(220,235,255,210),width=2)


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

def load_registered_hero_layers():
    """Load the six explicitly registered Vegito cutout layers used by the SVG compositor."""
    parts_dir=ROOT/"assets"/"characters"/"parts"
    layout=json.loads((parts_dir/"parts_layout.json").read_text(encoding="utf-8"))
    names=("legs","lower_body","torso","arm_left","arm_hands","hair_head")
    scale=490/629
    origin=(625,20)  # matches the upper-body hero crop in the README cover
    layers={}
    for name in names:
        if name not in layout:
            raise ValueError(f"Missing registered hero layout entry: {name}")
        meta=layout[name]
        left,top,right,bottom=meta["bbox"]
        expected=(right-left,bottom-top)
        path=parts_dir/f"veg_{name}.webp"
        if not path.is_file():
            raise FileNotFoundError(f"Missing registered hero layer: {path}")
        source=Image.open(path).convert("RGBA")
        if source.size!=expected:
            raise ValueError(f"Hero layer {name} has size {source.size}; expected {expected}")
        size=(max(1,round(expected[0]*scale)),max(1,round(expected[1]*scale)))
        resized=source.resize(size,Image.Resampling.LANCZOS)
        layer=Image.new("RGBA",(W,H),(0,0,0,0))
        pos=(round(origin[0]+left*scale),round(origin[1]+top*scale))
        layer.alpha_composite(resized,pos)
        layers[name]=layer
    return layers,scale,origin


def render_hero(hero):
    """Render the Vegito hero with restrained motion on six registered source-alpha layers.

    This is a registered cutout-part animation, not a full skeletal reconstruction:
    all movement stays deliberately small and no hidden anatomy is fabricated.
    """
    frames=[]
    primary=tuple(bytes.fromhex(hero["aura"].lstrip("#")))
    secondary=tuple(bytes.fromhex(hero.get("aura_secondary","#b9eaff").lstrip("#")))
    registered,scale,origin=load_registered_hero_layers()
    x1,y1,x2,y2=625,72,1125,510
    clip=Image.new("L",(W,H),0)
    ImageDraw.Draw(clip).rectangle((x1-26,y1-62,x2+26,y2-3),fill=255)
    # Convert the authored SVG pivots back to source-image coordinates, then
    # into the current README hero placement.
    def pivot(svg_x,svg_y):
        source_x=(svg_x-535)/(430/629)
        source_y=(svg_y-42)/(430/629)
        return (origin[0]+source_x*scale,origin[1]+source_y*scale)
    pivots={
        "arm_left":pivot(725,131),
        "arm_hands":pivot(871,355),
        "hair_head":pivot(829,222),
    }
    for frame in range(FRAMES):
        phase=math.tau*frame/FRAMES
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        d=ImageDraw.Draw(canvas)
        # Left identity panel remains fixed.
        d.rounded_rectangle((48,112,438,408),radius=5,fill=(9,17,31,232),outline=(94,160,225,210),width=2)
        d.text((78,162),"REY",font=font(92,True),fill=ICE)
        d.rounded_rectangle((78,250,294,256),radius=2,fill=CYAN)
        d.text((78,282),"EMBEDDED / WEB / AI TOOLING",font=font(13),fill=SKY)
        d.text((78,334),"Still building.",font=font(21),fill=(190,208,232,255))
        d.text((78,372),"MRAIHAN-XXL  ·  PROFILE 2026",font=FONT_SMALL,fill=(139,148,158,255))
        # Card, atmospheric aura and open top frame.
        card_shadow=Image.new("RGBA",canvas.size,(0,0,0,0))
        ImageDraw.Draw(card_shadow).rounded_rectangle((x1+9,y1+12,x2+9,y2+12),radius=8,fill=(0,0,0,125))
        canvas.alpha_composite(card_shadow.filter(ImageFilter.GaussianBlur(10)))
        d=ImageDraw.Draw(canvas)
        d.rounded_rectangle((x1,y1,x2,y2),radius=6,fill=(6,12,22,238))
        aura=aura_ribbons((x2-x1+70,y2-y1+58),primary,secondary,phase,.98,hero.get("aura_motion","swirl"))
        canvas.alpha_composite(aura,(x1-35,y1-24))
        d=ImageDraw.Draw(canvas)
        d.line((x1,y1,x1+92,y1),fill=CYAN,width=5)
        d.line((x1+408,y1,x2,y1),fill=CYAN,width=5)
        d.line((x1,y1,x1,y2),fill=(135,190,245,230),width=3)
        d.line((x2,y1,x2,y2),fill=(135,190,245,230),width=3)
        d.line((x1,y2,x2,y2),fill=CYAN,width=3)
        # Independent, sub-pixel-to-1px motion on registered cutout parts.
        motion={
            "legs":(0.0,0.55*math.sin(phase)),
            "lower_body":(0.65*math.sin(phase+.35),0.0),
            "torso":(0.0,-1.0*math.sin(phase+.8)),
            "arm_left":(0.0,0.0),
            "arm_hands":(0.8*math.sin(phase+.5),-0.45*math.sin(phase+.5)),
            "hair_head":(0.0,0.0),
        }
        angles={
            "arm_left":0.28*math.sin(phase+.2),
            "arm_hands":0.24*math.sin(phase+1.1),
            "hair_head":0.18*math.sin(phase+.6),
        }
        body=Image.new("RGBA",(W,H),(0,0,0,0))
        for name in ("legs","lower_body","torso","arm_left","arm_hands","hair_head"):
            layer=registered[name].copy()
            if name in pivots and angles.get(name,0):
                layer=layer.rotate(angles[name],resample=Image.Resampling.BICUBIC,center=pivots[name])
            dx,dy=motion[name]
            if dx or dy:
                layer=layer.transform((W,H),Image.Transform.AFFINE,(1,0,-dx,0,1,-dy),resample=Image.Resampling.BICUBIC)
            body.alpha_composite(layer)
        # Keep all source-supported anatomy inside the designed viewport.
        body.putalpha(ImageChops.multiply(body.getchannel("A"),clip))
        # One restrained group breath ties the registered layers together.
        group_dy=-0.8*math.sin(phase+.4)
        if group_dy:
            body=body.transform((W,H),Image.Transform.AFFINE,(1,0,0,0,1,-group_dy),resample=Image.Resampling.BICUBIC)
        shadow_alpha=body.getchannel("A").filter(ImageFilter.GaussianBlur(7))
        shadow=Image.new("RGBA",(W,H),(0,0,0,0))
        shadow.paste((0,0,0,135),(0,0,W,H))
        shadow.putalpha(shadow_alpha)
        shadow=shadow.transform((W,H),Image.Transform.AFFINE,(1,0,-6,0,1,-8),resample=Image.Resampling.BICUBIC)
        canvas.alpha_composite(shadow)
        canvas.alpha_composite(body)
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
        titles = ["CONTRIBUTION TREND","LANGUAGE BYTES","PUSH ACTIVITY · 90 DAYS","REPOSITORY ACTIVITY · LAST PUSH"]
        for box, title in zip(panels, titles):
            d.rounded_rectangle(box, radius=4, fill=(11,20,35), outline=(41,73,109), width=2)
            d.text((box[0]+18,box[1]+14), title, font=FONT_NAME, fill=ICE)
            d.line((box[0]+18,box[1]+44,box[2]-18,box[1]+44), fill=CYAN, width=1)
        # Actual contribution counts, progressively revealed.
        vals = [max(0, int(x.get("count",0))) for x in daily]
        vmax = max(vals or [1]) or 1
        n = max(2, int(len(vals)*progress))
        # Square-root scaling keeps ordinary days visible when one or two
        # unusually large days dominate the 90-day maximum.
        for fraction in (0,.25,.5,.75,1):
            gy=308-int(130*fraction)
            d.line((54,gy,548,gy),fill=(28,48,72),width=1)
        pts = [(int(54+494*i/max(1,len(vals)-1)), int(308-130*math.sqrt(v/vmax))) for i,v in enumerate(vals[:n])]
        if len(pts)>1: d.line(pts, fill=CYAN, width=3)
        d.text((54,148), f"30D CONTRIBUTIONS  {light.get('contributions_30d','—')}", font=FONT_META, fill=SKY)
        d.text((54,164), f"90D DAILY · SQRT SCALE · PEAK {vmax}/DAY", font=FONT_META, fill=(139,148,158))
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
        # Rank by actual push recency; show stars as a separate factual count.
        # This avoids eight meaningless zero-width star bars when all repos have 0 stars.
        try:
            snapshot_time=datetime.fromisoformat(str(snap.get("generated_at","")).replace("Z","+00:00"))
            if snapshot_time.tzinfo is None: snapshot_time=snapshot_time.replace(tzinfo=timezone.utc)
        except ValueError:
            snapshot_time=datetime.now(timezone.utc)
        ranked=sorted(repos,key=lambda item:item.get("pushed_at") or "",reverse=True)
        for i,item in enumerate(ranked):
            yy=440+i*27; stars=int(item.get("stars",0))
            try:
                pushed=datetime.fromisoformat(str(item.get("pushed_at","")).replace("Z","+00:00"))
                age=max(0,(snapshot_time-pushed).days)
            except ValueError:
                age=None
            recency=0 if age is None else max(0,min(1,1-age/90))
            bw=int(285*recency*progress)
            d.text((622,yy),str(item.get("name",""))[:21],font=FONT_SMALL,fill=ICE)
            if bw:
                d.rounded_rectangle((825,yy+3,825+bw,yy+14),radius=3,fill=CYAN)
            d.text((1120,yy),f"★ {stars} · {age}d" if age is not None else f"★ {stars} · —",font=FONT_SMALL,fill=SKY)
        d.text((28,642),"SOURCE: GENERATED/SNAPSHOT.JSON  ·  METRICS ARE NOT SYNTHETIC",font=FONT_SMALL,fill=(139,148,158))
        frames.append(canvas)
    return frames

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Render character media and the real-data Developer Intelligence dashboard.")
    parser.add_argument(
        "--dashboard-only",
        action="store_true",
        help="render only the snapshot-backed dashboard; do not regenerate third-party character derivatives",
    )
    args = parser.parse_args()

    if not args.dashboard_only:
        data=json.loads((ROOT/"data"/"characters.json").read_text(encoding="utf-8"))
        supports=[c for c in data["characters"] if c["role"]=="support"]
        hero=next(c for c in data["characters"] if c["role"]=="hero")
        if len(supports)!=8: raise SystemExit(f"Expected 8 showcase characters, got {len(supports)}")
        save_gif(render_showcase(supports),OUT/"character-showcase-animated.gif")
        save_gif(render_hero(hero),OUT/"cover-animated.gif")

    save_gif(render_dashboard(),OUT/"intel-dashboard-animated.gif")

if __name__=="__main__":
    main()
