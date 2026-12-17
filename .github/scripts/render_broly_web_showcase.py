#!/usr/bin/env python3
"""Native-scale Broly web card. Never enlarges the 320x400 source."""
import hashlib,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/"assets/characters/cut_730.webp"
OUT=ROOT/"generated/broly-web-showcase"
W,H=960,720
N,MS=24,100
X,Y=360,145
FRAME=(374,205,665,560)
GREEN=(119,255,115); PURPLE=(183,126,255); ICE=(222,250,255)
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
def bg():
 im=Image.new("RGBA",(W,H),(5,8,17,255)); g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
 d.ellipse((270,70,840,680),fill=(18,94,54,75)); d.ellipse((390,130,850,650),fill=(75,35,118,50))
 im.alpha_composite(g.filter(ImageFilter.GaussianBlur(85))); return im
def plate(im):
 p=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(p)
 d.rounded_rectangle(FRAME,radius=25,fill=(7,16,28,160),outline=(133,235,220,120),width=3)
 d.rounded_rectangle((384,215,655,550),radius=18,outline=(220,244,255,38),width=1)
 d.line((399,209,494,209),fill=(*GREEN,230),width=4); im.alpha_composite(p)
def aura(im,phase):
 a=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(a); pulse=1+.025*math.sin(phase*math.tau)
 for i in range(3):
  rx=int((168+i*9)*pulse); ry=int((210+i*10)*pulse); c=GREEN if i%2==0 else PURPLE
  d.ellipse((535-rx,365-ry,535+rx,365+ry),fill=(*c,7+i*2))
 im.alpha_composite(a.filter(ImageFilter.GaussianBlur(22)))
 # Bright, irregular green/purple plasma ribbons orbit the cutout without repainting it.
 ribbons=Image.new("RGBA",(W,H),(0,0,0,0)); rd=ImageDraw.Draw(ribbons)
 for side,c in ((-1,GREEN),(1,PURPLE)):
  for band in range(2):
   pts=[]
   for step in range(33):
    t=step/32
    angle=(math.pi if side<0 else 0)+(t*2-1)*1.12+phase*math.tau*.08+band*.12
    rx=176+band*15+12*math.sin(3*angle+phase*math.tau+band)
    ry=222+band*13+14*math.cos(2*angle-phase*math.tau+band*.7)
    pts.append((int(535+rx*math.cos(angle)),int(365+ry*math.sin(angle))))
   rd.line(pts,fill=(*c,155 if band==0 else 105),width=4 if band==0 else 3,joint="curve")
 im.alpha_composite(ribbons.filter(ImageFilter.GaussianBlur(1.2)))
 b=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(b)
 for side,c in [(-1,GREEN),(1,PURPLE)]:
  x0=535+side*(180+int(8*math.sin(phase*math.tau)))
  pts=[(x0+side*int(16*math.sin(phase*math.tau*1.5+k*1.17)),175+k*66) for k in range(8)]
  d.line(pts,fill=(*c,170),width=3,joint="curve")
 im.alpha_composite(b.filter(ImageFilter.GaussianBlur(2)))
def popmask():
 m=Image.new("L",(320,400),0); d=ImageDraw.Draw(m)
 d.polygon([(5,212),(10,142),(24,92),(49,65),(82,52),(122,56),(160,75),(193,103),(215,77),(240,56),(276,64),(303,92),(318,130),(319,197),(306,229),(286,241),(267,218),(244,196),(224,182),(206,191),(190,224),(168,245),(135,255),(97,251),(61,239),(29,226)],fill=255)
 return m.filter(ImageFilter.GaussianBlur(.25))
def labels(im):
 d=ImageDraw.Draw(im)
 d.text((52,52),"PROJECT SANG PANGERAN / CHARACTER FILE 730",font=font(13,True),fill=(157,191,210,225))
 d.text((52,95),"BROLY:",font=font(38,True),fill=(240,249,255,255)); d.text((52,137),"FURY",font=font(38,True),fill=(*GREEN,255))
 d.text((54,196),"DBL95-02L  ·  LEGEND",font=font(13,True),fill=(205,228,238,235))
 d.line((54,226,270,226),fill=(*GREEN,190),width=3)
 d.text((54,254),"UNLEASHED",font=font(17,True),fill=(234,245,250,245))
 d.text((54,282),"GREEN / PURPLE",font=font(11,True),fill=(*PURPLE,240))
 d.text((54,307),"AURA STUDY",font=font(11,True),fill=(146,173,191,230))
 d.text((52,630),"2.5D OUT-OF-BOUNDS PORTRAIT",font=font(12,True),fill=(194,218,230,220))
 d.text((52,654),"NATIVE ARTWORK SCALE · ORIGINAL MOTION DESIGN",font=font(10,True),fill=(117,148,169,205))
def main():
 if not SRC.is_file(): raise SystemExit("Missing Broly source")
 raw=SRC.read_bytes(); art=Image.open(SRC).convert("RGBA")
 if art.size!=(320,400) or art.getchannel("A").getextrema()!=(0,255): raise SystemExit("Broly source validation failed")
 OUT.mkdir(parents=True,exist_ok=True); mask=popmask(); frames=[]
 for i in range(N):
  phase=i/N; im=bg(); aura(im,phase); plate(im)
  dx=round(math.sin(phase*math.tau)); dy=round(math.cos(phase*math.tau))
  base=Image.new("RGBA",(W,H),(0,0,0,0)); base.alpha_composite(art,(X+dx,Y+dy)); im.alpha_composite(base)
  edge=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(edge)
  d.rounded_rectangle(FRAME,radius=25,outline=(204,234,244,210),width=4)
  d.line((FRAME[0]+7,FRAME[1]+3,FRAME[2]-7,FRAME[1]+3),fill=(*GREEN,230),width=3)
  d.line((FRAME[2]-3,FRAME[1]+24,FRAME[2]-3,FRAME[3]-24),fill=(*PURPLE,210),width=3); im.alpha_composite(edge)
  topart=Image.new("RGBA",art.size,(0,0,0,0)); topart.paste(art,(0,0),mask)
  top=Image.new("RGBA",(W,H),(0,0,0,0)); top.alpha_composite(topart,(X+dx,Y+dy)); im.alpha_composite(top)
  d=ImageDraw.Draw(im)
  for k in range(14):
   a=k/14*math.tau+phase*math.tau; px=int(535+math.cos(a)*(205+9*math.sin(phase*math.tau+k)))
   py=int(365+math.sin(a)*(245+8*math.cos(phase*math.tau+k))); r=1+k%2; c=GREEN if k%2==0 else PURPLE
   d.ellipse((px-r,py-r,px+r,py+r),fill=(*c,175))
  labels(im); frames.append(im.convert("RGB").quantize(colors=256,method=Image.Quantize.MEDIANCUT))
 gif=OUT/"broly-web-showcase.gif"; frames[0].save(gif,save_all=True,append_images=frames[1:],duration=MS,loop=0,optimize=True,disposal=2)
 poster=OUT/"broly-web-showcase-poster.png"; frames[0].convert("RGB").save(poster,optimize=True)
 report={"schema_version":1,"status":"WEB_SHOWCASE_CONCEPT_READY_FOR_VISUAL_QA","character":"Broly: Fury","character_id":730,"dbl_id":"DBL95-02L","source":str(SRC.relative_to(ROOT)),"source_dimensions":[320,400],"source_sha256":hashlib.sha256(raw).hexdigest(),"source_scale":1.0,"render_dimensions":[W,H],"frame_count":N,"frame_duration_ms":MS,"loop":True,"web_display_gate":"PASS","large_hero_master_gate":"BLOCKED","body_motion":"none; 1px whole-cutout idle drift","effects":["green/purple aura","perimeter lightning","particles","layered frame occlusion"],"popout_mask":"upper-silhouette display cue, not anatomical segmentation","official_game_animation_claim":False,"limitations":["320x400 source is not suitable for a large hero or print master","no hidden anatomy or independent body rig was fabricated","original reference-guided motion, not official game animation"],"outputs":[str(gif.relative_to(ROOT)),str(poster.relative_to(ROOT))]}
 (OUT/"broly-web-showcase-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); print(json.dumps(report,indent=2))
if __name__=="__main__": main()
