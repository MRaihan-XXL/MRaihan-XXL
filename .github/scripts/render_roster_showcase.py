#!/usr/bin/env python3
"""Render an eight-card ULTRA/LEGEND supporting roster as an editorial motion board."""
import hashlib, json, math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/"data/characters.json"
OUT=ROOT/"generated/roster-showcase"
IDS=[508,495,586,680,730,748,754,717]
W,H=1280,850
COLS,ROWS=4,2
CARD_W,CARD_H=282,302
GAP_X,GAP_Y=22,22
START_X,START_Y=36,150
FRAMES,FRAME_MS=20,100
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
def hx(value,default):
 try: return tuple(int(value.strip("#")[i:i+2],16) for i in (0,2,4))
 except: return default
def make_bg():
 im=Image.new("RGBA",(W,H),(5,9,20,255))
 g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
 d.ellipse((260,30,1040,830),fill=(10,55,95,75))
 im.alpha_composite(g.filter(ImageFilter.GaussianBlur(150)))
 return im
def load_roster():
 data=json.loads(DATA.read_text(encoding="utf-8"))
 rows=[]
 for cid in IDS:
  c=next(x for x in data["characters"] if int(x["id"])==cid)
  p=ROOT/c["art"]
  raw=p.read_bytes()
  art=Image.open(p).convert("RGBA")
  rows.append({"id":cid,"name":c["name"],"dbl_id":c["code"],"rarity":c["rarity"],"element":c["element"],"aura":hx(c.get("aura"),(65,195,255)),"aura_secondary":hx(c.get("aura_secondary"),(210,240,255)),"path":c["art"],"sha256":hashlib.sha256(raw).hexdigest(),"art":art,"dimensions":list(art.size)})
 return rows
def fit_name(draw,text,maxw):
 f=font(16,True)
 while draw.textbbox((0,0),text,font=f)[2]>maxw and f.size>11: f=font(f.size-1,True)
 return f
def render():
 roster=load_roster(); OUT.mkdir(parents=True,exist_ok=True)
 fitted=[]
 for c in roster:
  alpha_bbox=c["art"].getchannel("A").getbbox()
  trimmed=c["art"].crop(alpha_bbox) if alpha_bbox else c["art"]
  thumb=ImageOps.contain(trimmed,(236,198),method=Image.Resampling.LANCZOS)
  fitted.append((c,thumb))
 frames=[]
 for fi in range(FRAMES):
  phase=fi/FRAMES; canvas=make_bg(); d=ImageDraw.Draw(canvas)
  d.text((38,38),"DRAGON BALL LEGENDS  /  EDITORIAL ROSTER",font=font(17,True),fill=(158,190,216,225))
  d.text((38,67),"ULTRA  ×  LEGEND",font=font(39,True),fill=(240,248,255,255))
  d.text((40,116),"SUPPORTING CAST  ·  EIGHT SELECTED UNITS  ·  SSB VEGITO REMAINS THE MAIN HERO",font=font(12,True),fill=(120,166,197,220))
  for idx,(c,thumb) in enumerate(fitted):
   col,row=idx%COLS,idx//COLS
   x=START_X+col*(CARD_W+GAP_X); y=START_Y+row*(CARD_H+GAP_Y)
   accent=(62,201,255) if c["rarity"]=="ULTRA" else (181,143,255)
   d.rounded_rectangle((x,y,x+CARD_W,y+CARD_H),radius=20,fill=(9,17,31,235),outline=(*accent,125),width=2)
   d.rounded_rectangle((x+9,y+9,x+CARD_W-9,y+CARD_H-9),radius=15,outline=(210,235,250,25),width=1)
   # Soft per-character aura behind the actual transparent cutout.
   glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
   pulse=1+.035*math.sin(phase*math.tau+idx*.7)
   cx=x+CARD_W//2; cy=y+132
   gd.ellipse((cx-80*pulse,cy-78*pulse,cx+80*pulse,cy+78*pulse),fill=(*c["aura"],48))
   canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
   # Character-colored irregular aura ribbons animate behind each cutout.
   ribbons=Image.new("RGBA",(W,H),(0,0,0,0)); rd=ImageDraw.Draw(ribbons)
   for side in (-1,1):
    for band in range(2):
     pts=[]
     for step in range(25):
      t=step/24
      angle=(math.pi if side<0 else 0)+(t*2-1)*1.05+phase*math.tau*.18+idx*.09+band*.13
      rx=105+band*9+9*math.sin(3*angle+phase*math.tau+idx)
      ry=112+band*8+8*math.cos(2*angle-phase*math.tau+idx*.4)
      pts.append((int(cx+rx*math.cos(angle)),int(cy+ry*math.sin(angle))))
     ribbon_color=c["aura"] if side<0 else c["aura_secondary"]
     rd.line(pts,fill=(*ribbon_color,140 if band==0 else 95),width=3 if band==0 else 2,joint="curve")
   canvas.alpha_composite(ribbons.filter(ImageFilter.GaussianBlur(1.2)))
   # Render trimmed transparent cutout at or below native source scale.
   tw,th=thumb.size; tx=x+(CARD_W-tw)//2; ty=y+14+(200-th)//2
   canvas.alpha_composite(thumb,(tx,ty))
   # Foreground frame is redrawn over the character, then the upper 56% of
   # the real alpha silhouette is restored above it for a controlled pop-out.
   edge=Image.new("RGBA",(W,H),(0,0,0,0)); ed=ImageDraw.Draw(edge)
   ed.rounded_rectangle((x+8,y+28,x+CARD_W-8,y+CARD_H-8),radius=17,outline=(220,238,248,220),width=2)
   ed.line((x+18,y+29,x+CARD_W-18,y+29),fill=(*accent,225),width=3)
   canvas.alpha_composite(edge)
   alpha=thumb.getchannel("A")
   upper_region=Image.new("L",thumb.size,0); ImageDraw.Draw(upper_region).rectangle((0,0,tw,int(th*.56)),fill=255)
   upper_mask=ImageChops.multiply(alpha,upper_region)
   upper=Image.new("RGBA",thumb.size,(0,0,0,0)); upper.paste(thumb,(0,0),upper_mask)
   canvas.alpha_composite(upper,(tx,ty))
   d=ImageDraw.Draw(canvas)
   tag=c["rarity"]
   tag_color=(*accent,245)
   d.rounded_rectangle((x+17,y+15,x+17+(70 if tag=="ULTRA" else 78),y+39),radius=8,fill=(*accent,225),outline=tag_color,width=1)
   d.text((x+24,y+17),tag,font=font(13,True),fill=(5,12,24,255))
   f=fit_name(d,c["name"],CARD_W-32)
   d.text((x+16,y+222),c["name"],font=f,fill=(239,246,252,255))
   d.text((x+16,y+250),c["dbl_id"],font=font(12,True),fill=(*accent,245))
   d.text((x+CARD_W-64,y+250),c["element"],font=font(11,True),fill=(160,185,205,220))
   # Small animated particles are constrained to the card margins.
   for k in range(4):
    px=x+22+((k*67+fi*5+idx*13)%(CARD_W-44))
    py=y+54+((k*37+idx*23+fi*3)%145)
    rr=1+(k%2)
    d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=(*accent,155))
  d.text((38,817),"SOURCE-VERIFIED REPOSITORY ART  /  COMPACT EDITORIAL DISPLAY",font=font(11,True),fill=(112,145,170,180))
  frames.append(canvas.convert("RGB").quantize(colors=256,method=Image.Quantize.MEDIANCUT))
 gif=OUT/"roster-showcase.gif"
 frames[0].save(gif,save_all=True,append_images=frames[1:],duration=FRAME_MS,loop=0,optimize=True,disposal=2)
 poster=OUT/"roster-showcase-poster.png"; frames[0].convert("RGB").save(poster,optimize=True)
 report={"schema_version":1,"status":"EDITORIAL_ROSTER_CONCEPT","main_hero_separate":"DBL61-01U / character 554","supporting_units":len(roster),"canvas":[W,H],"frames":FRAMES,"frame_duration_ms":FRAME_MS,"loop":True,"source_art_scale":"native-or-downscaled; no upscaling","characters":[{k:v for k,v in c.items() if k not in ("art","aura","aura_secondary")} for c in roster],"outputs":[str(gif.relative_to(ROOT)),str(poster.relative_to(ROOT))],"limitations":["candidate roster is a repository-data selection, not a live PvP tier ranking","artwork rights remain subject to original source terms","compact cards are not large hero masters"]}
 (OUT/"roster-showcase-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__": render()
