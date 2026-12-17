#!/usr/bin/env python3
"""Broly Fury motion prototype — original layered aura reconstruction.

This is a preview-only renderer. It does not alter production profile assets.
The supplied Dragon Ball Legends animation is used as a visual motion reference;
all generated aura shapes are original procedural artwork.
"""
from __future__ import annotations
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/"assets/characters/cut_730.webp"
OUT=ROOT/"prototype/out"
OUT.mkdir(parents=True,exist_ok=True)
S=2
SIZE=(600,600)
FRAMES=18
DURATION=100
GREEN=(154,255,75)
LIME=(207,255,115)
PURPLE=(190,105,255)
WHITE=(238,255,220)

def bezier(p0,p1,p2,p3,t):
    u=1-t
    return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
            u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])

def tapered_ribbon(draw, points, color, width, phase, opacity=220, samples=72):
    """Draw a filled tapered, slightly turbulent energy ribbon."""
    curve=[]
    for i in range(samples):
        t=i/(samples-1)
        x,y=bezier(*points,t)
        envelope=math.sin(math.pi*t)**.72
        wobble=math.sin(t*math.pi*5+phase)*3.2*envelope
        x+=wobble
        y+=math.cos(t*math.pi*4+phase*.83)*2.4*envelope
        curve.append((x,y,envelope))
    left=[]; right=[]
    for i,(x,y,e) in enumerate(curve):
        prev=curve[max(0,i-1)]; nxt=curve[min(samples-1,i+1)]
        dx=nxt[0]-prev[0]; dy=nxt[1]-prev[1]
        length=max(1e-4,math.hypot(dx,dy))
        nx,ny=-dy/length,dx/length
        local=width*(.10+.90*(e**.7))*(.90+.10*math.sin(i*.31+phase))
        left.append((x+nx*local,y+ny*local))
        right.append((x-nx*local,y-ny*local))
    poly=left+right[::-1]
    draw.polygon(poly,fill=(*color,opacity))
    # hot inner filament, deliberately thinner than the broad colored body
    inner=[(x,y) for x,y,_ in curve[4:-4]]
    if len(inner)>2:
        draw.line(inner,fill=(*WHITE,int(opacity*.52)),width=max(1,int(width*.18)),joint="curve")

def aura_frame(phase, scale=1):
    w=h=SIZE[0]*S
    aura=Image.new("RGBA",(w,h),(0,0,0,0))
    # Broad soft bloom, localized around the silhouette rather than a radial ring.
    bloom=Image.new("RGBA",(w,h),(0,0,0,0))
    bd=ImageDraw.Draw(bloom)
    bd.ellipse((90*S,95*S,515*S,520*S),fill=(80,255,60,27))
    aura.alpha_composite(bloom.filter(ImageFilter.GaussianBlur(38*S)))
    # Irregular, broken flame ribbons, each with its own phase and trajectory.
    ribbons=[
      (GREEN,((92,350),(42,275),(67,155),(170,105)),13,0.0),
      (LIME,((205,115),(235,28),(300,36),(332,76)),10,1.4),
      (GREEN,((385,95),(485,50),(540,155),(510,250)),15,2.3),
      (PURPLE,((88,240),(18,305),(54,410),(130,455)),9,3.1),
      (PURPLE,((505,300),(560,360),(505,445),(430,490)),11,4.2),
      (GREEN,((165,485),(110,545),(185,560),(245,515)),8,5.0),
      (LIME,((370,500),(430,560),(500,520),(510,465)),8,5.8),
    ]
    for idx,(color,coords,width,offset) in enumerate(ribbons):
        moved=[]
        for j,(x,y) in enumerate(coords):
            angle=phase*2+offset+j*.9
            moved.append((x+math.sin(angle)*5,y+math.cos(angle*1.13)*6))
        glow=Image.new("RGBA",(w,h),(0,0,0,0))
        tapered_ribbon(ImageDraw.Draw(glow),[(x*S,y*S) for x,y in moved],color,width*S*1.9,phase+offset,90)
        aura.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9*S)))
        tapered_ribbon(ImageDraw.Draw(aura),[(x*S,y*S) for x,y in moved],color,width*S,phase+offset,205)
    # Short flame tongues point outward and vary in length over time.
    tongues=[
      (120,175,-1,-1,GREEN),(475,155,1,-1,LIME),(75,375,-1,1,PURPLE),
      (515,385,1,1,GREEN),(210,520,-1,1,PURPLE),(410,70,1,-1,GREEN),
      (300,55,0,-1,LIME),(305,545,0,1,PURPLE)
    ]
    for i,(x,y,dx,dy,color) in enumerate(tongues):
        pulse=.72+.28*(.5+.5*math.sin(phase*2.1+i*1.7))
        length=(28+18*pulse)*S
        start=(x*S,y*S)
        mid=((x+dx*length*.36/S+math.sin(phase+i)*5)*S,(y+dy*length*.36/S+math.cos(phase+i)*4)*S)
        end=((x+dx*length/S)*S,(y+dy*length/S)*S)
        tip=((x+dx*length*1.18/S)*S,(y+dy*length*1.18/S)*S)
        tapered_ribbon(ImageDraw.Draw(aura),[start,mid,((mid[0]+end[0])/2-4*S,(mid[1]+end[1])/2),tip],color,5*S,phase+i,175)
    # Sparse detached fragments drift along curved paths; no random explosion cloud.
    d=ImageDraw.Draw(aura)
    for i in range(14):
        angle=phase*1.2+i*2.399
        radius=185+18*math.sin(phase*1.7+i)
        cx=300+math.cos(angle)*radius
        cy=300+math.sin(angle)*radius*.86
        length=(8+7*(.5+.5*math.sin(phase*2+i*1.3)))*S
        dx=math.cos(angle+.8)*length; dy=math.sin(angle+.8)*length
        col=PURPLE if i%4==0 else (LIME if i%3==0 else GREEN)
        d.line((cx*S,cy*S,(cx*S)+dx,(cy*S)+dy),fill=(*col,185),width=2*S)
    return aura.resize(SIZE,Image.Resampling.LANCZOS)

def prepare_art():
    im=Image.open(ART).convert("RGBA")
    bbox=im.getchannel("A").getbbox()
    if not bbox: raise RuntimeError("Broly cutout is empty")
    im=im.crop(bbox)
    # Preserve source proportions and avoid shrinking below native resolution.
    maxw,maxh=430,490
    factor=min(maxw/im.width,maxh/im.height)
    target=(round(im.width*factor),round(im.height*factor))
    im=im.resize(target,Image.Resampling.LANCZOS)
    return im

def composite_character(art,phase):
    # Hybrid phase-1 body tension: extremely small vertical compression/return.
    # No free-floating whole-character bob and no arbitrary joint rotations.
    sy=1.0-0.004*(.5+.5*math.sin(phase*2))
    sw=art.width
    sh=max(1,round(art.height*sy))
    moved=art.resize((sw,sh),Image.Resampling.BICUBIC)
    return moved

def save_gif(frames,path):
    # Reserve a palette index for binary transparency and keep one shared palette.
    rgba=[f.convert("RGBA") for f in frames]
    base=Image.new("RGB",rgba[0].size,(0,0,0))
    base.paste(rgba[0].convert("RGB"),mask=rgba[0].getchannel("A"))
    pal=base.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    palette=pal.getpalette()[:768]
    palette += [0]*max(0,768-len(palette))
    palette[765:768]=[0,0,0]
    indexed=[]
    for fr in rgba:
        rgb=Image.new("RGB",fr.size,(0,0,0))
        rgb.paste(fr.convert("RGB"),mask=fr.getchannel("A"))
        q=rgb.quantize(palette=pal,dither=Image.Dither.FLOYDSTEINBERG)
        q.putpalette(palette)
        mask=fr.getchannel("A").point(lambda a:255 if a<96 else 0)
        q.paste(255,mask=mask)
        indexed.append(q)
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=DURATION,loop=0,
                     disposal=2,transparency=255,optimize=False)
    check=Image.open(path)
    if check.n_frames!=len(frames) or "transparency" not in check.info:
        raise RuntimeError("GIF validation failed")

def main():
    art=prepare_art()
    # Center the artwork with breathing room for the energy strokes.
    x=(600-art.width)//2
    y=(600-art.height)//2+4
    transparent_frames=[]
    card_frames=[]
    for i in range(FRAMES):
        phase=math.tau*i/FRAMES
        aura=aura_frame(phase)
        body=composite_character(art,phase)
        # Transparent output: energy behind the character, no decorative background.
        frame=Image.new("RGBA",SIZE,(0,0,0,0))
        frame.alpha_composite(aura)
        frame.alpha_composite(body,(x,y))
        transparent_frames.append(frame)
        # Card output: only frame and depth are added; no labels or UI.
        card=Image.new("RGBA",SIZE,(7,12,20,255))
        # faint vignette is confined to the card background, not the transparent output
        bg=Image.new("RGBA",SIZE,(0,0,0,0))
        ImageDraw.Draw(bg).ellipse((80,55,530,555),fill=(15,42,67,150))
        card.alpha_composite(bg.filter(ImageFilter.GaussianBlur(52)))
        card.alpha_composite(aura)
        # Frame behind art, intentionally broken at the top and bottom.
        fd=ImageDraw.Draw(card)
        fd.line((82,92,220,92),fill=(57,197,255,255),width=5)
        fd.line((380,92,518,92),fill=(57,197,255,255),width=5)
        fd.line((82,92,82,515),fill=(75,163,255,235),width=4)
        fd.line((518,92,518,515),fill=(75,163,255,235),width=4)
        fd.line((82,515,220,515),fill=(57,197,255,255),width=5)
        fd.line((380,515,518,515),fill=(57,197,255,255),width=5)
        # Body is rendered in full; upper silhouette is layered forward with its own shadow.
        card.alpha_composite(body,(x,y))
        # Conservative top silhouette mask is a preview-only depth test; refined after review.
        mask=Image.new("L",SIZE,0)
        md=ImageDraw.Draw(mask)
        md.polygon([(x+20,y+5),(x+55,y-8),(x+art.width*.50,y-10),
                    (x+art.width-24,y+28),(x+art.width-8,y+art.height*.43),
                    (x+art.width*.70,y+art.height*.50),(x+art.width*.32,y+art.height*.47),
                    (x+14,y+art.height*.35)],fill=255)
        shadow=Image.new("RGBA",SIZE,(0,0,0,0))
        shadow.alpha_composite(body,(x+5,y+7))
        shadow=shadow.filter(ImageFilter.GaussianBlur(8))
        shadow.putalpha(ImageChops.multiply(shadow.getchannel("A"),mask))
        card.alpha_composite(shadow)
        # Reapply foreground pixels with a feathered mask to create a shallow pop-out plane.
        fg=Image.new("RGBA",SIZE,(0,0,0,0))
        fg.alpha_composite(body,(x,y))
        soft=mask.filter(ImageFilter.GaussianBlur(1.2))
        card.alpha_composite(Image.composite(fg,Image.new("RGBA",SIZE,(0,0,0,0)),soft))
        card_frames.append(card)
    save_gif(transparent_frames,OUT/"broly-transparent-prototype.gif")
    save_gif(card_frames,OUT/"broly-popout-prototype.gif")
    # Contact sheet of representative frames for fast visual inspection.
    sheet=Image.new("RGBA",(1200,620),(15,20,30,255))
    for j,idx in enumerate((0,4,8,12,16)):
        f=transparent_frames[idx].copy(); f.thumbnail((220,220))
        sheet.alpha_composite(f,(j*240+10,15))
        f2=card_frames[idx].copy(); f2.thumbnail((220,220))
        sheet.alpha_composite(f2,(j*240+10,285))
    sheet.convert("RGB").save(OUT/"broly-prototype-contact.png")
    # Include source art and metadata in the private QA artifact, not in the repo.
    Image.open(ART).convert("RGBA").save(OUT/"broly-source.png")
    (OUT/"prototype-report.json").write_text(json.dumps({
        "source":str(ART.relative_to(ROOT)),"source_dimensions":Image.open(ART).size,
        "frames":FRAMES,"duration_ms":DURATION,
        "motion":"phase-1 body tension only; articulated joints require hand-authored segmentation",
        "outputs":["broly-transparent-prototype.gif","broly-popout-prototype.gif"],
        "notes":"Preview only. Pop-out mask is intentionally provisional and must be visually reviewed."
    },indent=2),encoding="utf-8")

if __name__=="__main__": main()
