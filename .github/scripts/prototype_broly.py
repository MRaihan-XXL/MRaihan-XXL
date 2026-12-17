#!/usr/bin/env python3
"""Broly Fury prototype v2: reference-led flame aura + clean portrait pop-out."""
from __future__ import annotations
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/"assets/characters/cut_730.webp"
OUT=ROOT/"prototype/out"
OUT.mkdir(parents=True,exist_ok=True)
SIZE=(640,640)
S=2
FRAMES=18
DURATION=100
GREEN=(160,255,74)
LIME=(218,255,132)
PURPLE=(190,105,255)
WHITE=(242,255,224)

def cubic(p0,p1,p2,p3,t):
    u=1-t
    return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
            u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])

def flame_ribbon(draw, control, color, width, phase, opacity=220, samples=64):
    """Irregular filled energy tongue with needle tips and a moving turbulent edge."""
    pts=[]
    for i in range(samples):
        t=i/(samples-1)
        x,y=cubic(*control,t)
        envelope=math.sin(math.pi*t)**0.78
        wobble=(math.sin(t*math.pi*5+phase)*2.4+
                math.sin(t*math.pi*11-phase*.7)*.9)*envelope
        x+=wobble
        y+=math.cos(t*math.pi*4+phase*1.13)*1.7*envelope
        pts.append((x,y,envelope))
    left=[]; right=[]
    for i,(x,y,e) in enumerate(pts):
        p=pts[max(0,i-1)]; n=pts[min(samples-1,i+1)]
        dx=n[0]-p[0]; dy=n[1]-p[1]
        length=max(1e-5,math.hypot(dx,dy))
        nx,ny=-dy/length,dx/length
        irregular=.82+.18*math.sin(i*.73+phase)+.10*math.sin(i*1.91-phase)
        half=width*(.035+.965*e)*max(.55,irregular)
        left.append((x+nx*half,y+ny*half))
        right.append((x-nx*half,y-ny*half))
    draw.polygon(left+right[::-1],fill=(*color,opacity))
    # Fine, broken hot edge—not a continuous white neon tube.
    if samples>20:
        for k in (range(5,22),range(37,57)):
            line=[(pts[j][0],pts[j][1]) for j in k]
            if len(line)>2:
                draw.line(line,fill=(*WHITE,int(opacity*.30)),width=max(1,int(width*.10)))

def aura_layer(phase):
    w=h=SIZE[0]*S
    aura=Image.new("RGBA",(w,h),(0,0,0,0))
    # Very restrained colored bloom, kept behind the flame shapes.
    bloom=Image.new("RGBA",(w,h),(0,0,0,0))
    ImageDraw.Draw(bloom).ellipse((105*S,100*S,545*S,555*S),fill=(90,255,55,18))
    aura.alpha_composite(bloom.filter(ImageFilter.GaussianBlur(42*S)))
    # Broken, asymmetrical strokes positioned around the original pose.
    ribbons=[
      (GREEN,((105,390),(45,305),(65,170),(165,112)),11,0.0),
      (LIME,((205,120),(235,42),(300,38),(340,88)),8,1.3),
      (GREEN,((390,92),(490,42),(555,145),(520,260)),13,2.1),
      (PURPLE,((92,240),(22,320),(62,420),(145,470)),8,3.0),
      (PURPLE,((520,315),(580,380),(515,470),(430,525)),9,4.2),
      (GREEN,((155,495),(105,565),(190,590),(255,530)),7,5.1),
      (LIME,((385,520),(450,585),(535,535),(535,465)),7,5.9),
    ]
    for i,(color,base,width,offset) in enumerate(ribbons):
        control=[]
        for j,(x,y) in enumerate(base):
            a=phase*(1.45+(i%3)*.13)+offset+j*.82
            control.append((x+math.sin(a)*5.5,y+math.cos(a*1.17)*6.5))
        # Soft outer light is subtle; the solid flame body carries the shape.
        glow=Image.new("RGBA",(w,h),(0,0,0,0))
        flame_ribbon(ImageDraw.Draw(glow),[(x*S,y*S) for x,y in control],color,width*S*1.5,phase+offset,58)
        aura.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5*S)))
        flame_ribbon(ImageDraw.Draw(aura),[(x*S,y*S) for x,y in control],color,width*S,phase+offset,205)
    # Detached shards are sparse, directional, and phase-shifted.
    shards=[
      (72,170,-1,-1,GREEN),(500,115,1,-1,LIME),(52,365,-1,1,PURPLE),
      (565,390,1,1,GREEN),(180,555,-1,1,PURPLE),(430,60,1,-1,GREEN),
      (315,55,0,-1,LIME),(330,585,0,1,PURPLE),(550,245,1,0,LIME)
    ]
    d=ImageDraw.Draw(aura)
    for i,(x,y,dx,dy,color) in enumerate(shards):
        pulse=.70+.30*(.5+.5*math.sin(phase*2.0+i*1.61))
        drift=math.sin(phase*1.7+i)*5
        length=(17+13*pulse)*S
        x0=(x+drift)*S; y0=(y+math.cos(phase+i)*4)*S
        x1=x0+dx*length*.58; y1=y0+dy*length*.58
        x2=x0+dx*length; y2=y0+dy*length
        flame_ribbon(d,[(x0,y0),(x1,y1),(x1+dx*3*S,y1+dy*3*S),(x2,y2)],color,3.0*S,phase+i,185,22)
    return aura.resize(SIZE,Image.Resampling.LANCZOS)

def source_art():
    im=Image.open(ART).convert("RGBA")
    bbox=im.getchannel("A").getbbox()
    if not bbox: raise RuntimeError("Broly source cutout has no alpha")
    return im.crop(bbox)

def body_micro_motion(art,phase):
    # A controlled breathing/tension cue; no arbitrary rotation of the complete pose.
    sx=1.0+0.0018*math.sin(phase*2)
    sy=1.0-0.0035*(.5+.5*math.sin(phase*2))
    w=max(1,round(art.width*sx)); h=max(1,round(art.height*sy))
    return art.resize((w,h),Image.Resampling.BICUBIC)

def gif(frames,path):
    rgba=[f.convert("RGBA") for f in frames]
    base=Image.new("RGB",rgba[0].size,(0,0,0))
    base.paste(rgba[0].convert("RGB"),mask=rgba[0].getchannel("A"))
    pal=base.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    pdata=pal.getpalette()[:768]; pdata += [0]*max(0,768-len(pdata)); pdata[765:768]=[0,0,0]
    encoded=[]
    for frame in rgba:
        rgb=Image.new("RGB",frame.size,(0,0,0))
        rgb.paste(frame.convert("RGB"),mask=frame.getchannel("A"))
        q=rgb.quantize(palette=pal,dither=Image.Dither.FLOYDSTEINBERG); q.putpalette(pdata)
        q.paste(255,mask=frame.getchannel("A").point(lambda a:255 if a<96 else 0))
        encoded.append(q)
    encoded[0].save(path,save_all=True,append_images=encoded[1:],duration=DURATION,loop=0,
                    disposal=2,transparency=255,optimize=False)
    check=Image.open(path)
    assert check.format=="GIF" and check.n_frames==len(frames) and "transparency" in check.info

def render():
    original=source_art()
    # Transparent output keeps the complete source pose and original proportions.
    factor=min(480/original.width,520/original.height)
    full=original.resize((round(original.width*factor),round(original.height*factor)),Image.Resampling.LANCZOS)
    x=(640-full.width)//2; y=(640-full.height)//2+3
    # Card output intentionally presents the upper-body portrait, not a tiny full-body sticker.
    upper=original.crop((0,0,original.width,round(original.height*.78)))
    factor=min(475/upper.width,440/upper.height)
    upper=upper.resize((round(upper.width*factor),round(upper.height*factor)),Image.Resampling.LANCZOS)
    ux=(640-upper.width)//2+3; uy=115
    transparent=[]; cards=[]
    for i in range(FRAMES):
        phase=math.tau*i/FRAMES
        aura=aura_layer(phase)
        body=body_micro_motion(full,phase)
        frame=Image.new("RGBA",SIZE,(0,0,0,0))
        frame.alpha_composite(aura)
        frame.alpha_composite(body,(x+(full.width-body.width)//2,y+(full.height-body.height)//2))
        transparent.append(frame)
        card=Image.new("RGBA",SIZE,(6,10,17,255))
        wash=Image.new("RGBA",SIZE,(0,0,0,0))
        ImageDraw.Draw(wash).ellipse((75,45,570,600),fill=(16,47,72,110))
        card.alpha_composite(wash.filter(ImageFilter.GaussianBlur(65)))
        card.alpha_composite(aura)
        # Frame sits behind the art. Open top and right where the head and forward hand break out.
        d=ImageDraw.Draw(card)
        d.line((112,150,235,150),fill=(57,197,255,245),width=4)
        d.line((420,150,520,150),fill=(57,197,255,245),width=4)
        d.line((112,150,112,525),fill=(83,166,255,220),width=3)
        d.line((520,150,520,310),fill=(83,166,255,220),width=3)
        d.line((520,425,520,525),fill=(83,166,255,220),width=3)
        d.line((112,525,245,525),fill=(57,197,255,245),width=4)
        d.line((390,525,520,525),fill=(57,197,255,245),width=4)
        layer=Image.new("RGBA",SIZE,(0,0,0,0)); layer.alpha_composite(body_micro_motion(upper,phase),(ux,uy))
        blank=Image.new("RGBA",SIZE,(0,0,0,0))
        # Main portrait remains inside the card window.
        clip=Image.new("L",SIZE,0); ImageDraw.Draw(clip).rectangle((116,154,516,521),fill=255)
        card.alpha_composite(Image.composite(layer,blank,clip))
        # Selective foreground: head/hair and forward arm/hand only.
        pop=Image.new("L",SIZE,0); pd=ImageDraw.Draw(pop)
        pd.polygon([(ux+18,uy+58),(ux+58,uy+5),(ux+135,uy-10),(ux+220,uy+3),
                    (ux+300,uy+35),(ux+355,uy+92),(ux+360,uy+165),
                    (ux+325,uy+210),(ux+270,uy+195),(ux+220,uy+225),
                    (ux+155,uy+205),(ux+90,uy+170),(ux+38,uy+125)],fill=255)
        # Forward hand is a separate pop-out island connected to the arm.
        pd.polygon([(ux+285,uy+110),(ux+355,uy+105),(ux+420,uy+150),
                    (ux+445,uy+215),(ux+420,uy+265),(ux+365,uy+250),
                    (ux+330,uy+205)],fill=255)
        fg=Image.new("RGBA",SIZE,(0,0,0,0)); fg.alpha_composite(layer)
        shadow=Image.new("RGBA",SIZE,(0,0,0,0)); shadow.alpha_composite(layer,(5,7))
        shadow=shadow.filter(ImageFilter.GaussianBlur(8))
        shadow.putalpha(ImageChops.multiply(shadow.getchannel("A"),pop))
        card.alpha_composite(shadow)
        card.alpha_composite(Image.composite(fg,blank,pop.filter(ImageFilter.GaussianBlur(1.1))))
        cards.append(card)
    gif(transparent,OUT/"broly-transparent-prototype.gif")
    gif(cards,OUT/"broly-popout-prototype.gif")
    sheet=Image.new("RGB",(1200,620),(17,21,29))
    for j,idx in enumerate((0,4,8,12,16)):
        a=transparent[idx].copy(); a.thumbnail((220,220))
        bg=Image.new("RGBA",(220,220),(22,25,31,255)); bg.alpha_composite(a)
        sheet.paste(bg.convert("RGB"),(j*240+10,10))
        b=cards[idx].copy(); b.thumbnail((220,220))
        sheet.paste(b.convert("RGB"),(j*240+10,280))
    sheet.save(OUT/"broly-prototype-contact.png")
    Image.open(ART).convert("RGBA").save(OUT/"broly-source.png")
    (OUT/"prototype-report.json").write_text(json.dumps({
      "source":"assets/characters/cut_730.webp","source_dimensions":Image.open(ART).size,
      "frames":FRAMES,"duration_ms":DURATION,
      "motion":"hybrid phase 1: subtle body tension plus animated aura; independent joints require authored segmentation",
      "outputs":["broly-transparent-prototype.gif","broly-popout-prototype.gif"],
      "note":"Prototype v2. Review image quality, aura shape and frame occlusion before production."
    },indent=2),encoding="utf-8")

if __name__=="__main__": render()
