#!/usr/bin/env python3
"""Render the main SSB Vegito hero concept using the verified repository cutout."""
import hashlib, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"assets/characters/cut_554.webp"
OUT=ROOT/"generated/ssb-hero"
W,H=1280,960
FRAMES,FRAME_MS=24,100
CHAR_X,CHAR_Y=760,45
CARD=(650,120,1200,880)
CYAN=(65,195,255)
PALE=(208,246,255)
def font(n,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,n) if Path(p).exists() else ImageFont.load_default()
def background():
 im=Image.new("RGBA",(W,H),(4,8,20,255))
 glow=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(glow)
 d.ellipse((530,40,1280,930),fill=(15,88,145,115))
 d.ellipse((670,140,1180,850),fill=(25,120,190,70))
 im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(135)))
 return im
def aura(im,phase):
 layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
 pulse=1+.04*math.sin(phase*math.tau)
 for i in range(3):
  rx=int((250+i*16)*pulse); ry=int((360+i*15)*pulse)
  col=CYAN if i%2==0 else PALE
  d.ellipse((930-rx,485-ry,930+rx,485+ry),fill=(*col,7+i*2))
 im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(22)))
 ribbons=Image.new("RGBA",(W,H),(0,0,0,0)); rd=ImageDraw.Draw(ribbons)
 for side,col in ((-1,CYAN),(1,PALE)):
  for band in range(2):
   pts=[]
   for step in range(37):
    t=step/36; angle=(math.pi if side<0 else 0)+(t*2-1)*1.18+phase*math.tau*.08+band*.14
    rx=260+band*18+15*math.sin(3*angle+phase*math.tau+band)
    ry=365+band*16+17*math.cos(2*angle-phase*math.tau+band*.7)
    pts.append((int(930+rx*math.cos(angle)),int(485+ry*math.sin(angle))))
   rd.line(pts,fill=(*col,150 if band==0 else 100),width=4 if band==0 else 3,joint="curve")
 im.alpha_composite(ribbons.filter(ImageFilter.GaussianBlur(1.5)))
 bolt=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bolt)
 for side in (-1,1):
  x0=930+side*(300+int(18*math.sin(phase*math.tau)))
  pts=[(x0+side*int(25*math.sin(phase*math.tau*1.5+k)),150+k*80) for k in range(9)]
  bd.line(pts,fill=(*CYAN,205),width=4,joint="curve")
 im.alpha_composite(bolt.filter(ImageFilter.GaussianBlur(3)))
def frame_plate(im):
 d=ImageDraw.Draw(im)
 d.rounded_rectangle(CARD,radius=32,fill=(7,18,31,150),outline=(90,205,255,120),width=3)
 d.rounded_rectangle((CARD[0]+13,CARD[1]+13,CARD[2]-13,CARD[3]-13),radius=24,outline=(205,238,255,48),width=2)
 d.line((CARD[0]+35,CARD[1]+42,CARD[0]+185,CARD[1]+42),fill=(*CYAN,220),width=4)
 d.line((CARD[2]-170,CARD[3]-42,CARD[2]-42,CARD[3]-42),fill=(*PALE,210),width=4)
def text_layer(im):
 d=ImageDraw.Draw(im)
 d.text((72,75),"PROJECT SANG PANGERAN  /  MAIN HERO",font=font(18,True),fill=(172,212,235,225))
 d.text((72,125),"SSB VEGITO",font=font(54,True),fill=(239,250,255,255),stroke_width=1,stroke_fill=(5,18,32,255))
 d.text((76,195),"THE BLUE FUSION",font=font(25,True),fill=(*CYAN,255))
 d.text((76,244),"DBL61-01U   •   ULTRA",font=font(17,True),fill=(210,234,247,235))
 d.text((76,285),"PRIMARY VISUAL IDENTITY",font=font(14,True),fill=(125,174,204,220))
 d.line((76,325,490,325),fill=(*CYAN,180),width=3)
 d.text((76,350),"AURA / ENERGY STUDY",font=font(15,True),fill=(210,234,247,235))
 d.text((76,380),"Cyan plasma · electric arcs · cold rim light",font=font(13),fill=(145,178,202,220))
 d.text((76,875),"SSB HERO CONCEPT  /  REFERENCE CUTOUT",font=font(13,True),fill=(130,165,190,195))
 d.text((1000,875),"ULTRA",font=font(15,True),fill=(*CYAN,230))
def render():
 if not SOURCE.exists(): raise SystemExit(f"Missing source: {SOURCE}")
 src=Image.open(SOURCE).convert("RGBA"); raw=SOURCE.read_bytes()
 sw,sh=src.size
 scale=min(560/sw,850/sh)
 cw,ch=round(sw*scale),round(sh*scale)
 char=src.resize((cw,ch),Image.Resampling.LANCZOS)
 # Broad upper-silhouette overlay is only a visual depth cue, not an anatomy mask.
 mask=Image.new("L",(sw,sh),0); md=ImageDraw.Draw(mask)
 md.polygon([(int(sw*.28),0),(int(sw*.70),0),(int(sw*.92),sh*.08),(sw,sh*.28),(int(sw*.99),sh*.55),(int(sw*.82),sh*.63),(int(sw*.68),sh*.56),(int(sw*.48),sh*.52),(int(sw*.30),sh*.38),(int(sw*.22),sh*.18)],fill=255)
 mask=mask.resize((cw,ch),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.35))
 frames=[]
 for i in range(FRAMES):
  phase=i/FRAMES; canvas=background(); aura(canvas,phase); frame_plate(canvas)
  dx=round(2*math.sin(phase*math.tau)); dy=round(2*math.cos(phase*math.tau))
  base=Image.new("RGBA",(W,H),(0,0,0,0)); base.alpha_composite(char,(CHAR_X+dx,CHAR_Y+dy)); canvas.alpha_composite(base)
  border=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(border)
  bd.rounded_rectangle(CARD,radius=32,outline=(185,231,255,220),width=5)
  bd.line((CARD[0]+8,CARD[1]+5,CARD[2]-8,CARD[1]+5),fill=(*CYAN,240),width=3)
  bd.line((CARD[2]-5,CARD[1]+20,CARD[2]-5,CARD[3]-20),fill=(*PALE,220),width=3)
  canvas.alpha_composite(border)
  pop=Image.new("RGBA",char.size,(0,0,0,0)); pop.paste(char,(0,0),mask)
  top=Image.new("RGBA",(W,H),(0,0,0,0)); top.alpha_composite(pop,(CHAR_X+dx,CHAR_Y+dy)); canvas.alpha_composite(top)
  d=ImageDraw.Draw(canvas)
  for k in range(20):
   a=k/20*math.tau+phase*math.tau
   x=int(930+math.cos(a)*(315+22*math.sin(phase*math.tau+k)))
   y=int(485+math.sin(a)*(390+18*math.cos(phase*math.tau+k)))
   r=2+(k%3); d.ellipse((x-r,y-r,x+r,y+r),fill=(*(CYAN if k%2==0 else PALE),175))
  text_layer(canvas)
  frames.append(canvas.convert("RGB").quantize(colors=256,method=Image.Quantize.MEDIANCUT))
 OUT.mkdir(parents=True,exist_ok=True)
 gif=OUT/"ssb-vegito-hero-concept.gif"
 frames[0].save(gif,save_all=True,append_images=frames[1:],duration=FRAME_MS,loop=0,optimize=True,disposal=2)
 poster=OUT/"ssb-vegito-hero-poster.png"; frames[0].convert("RGB").save(poster,optimize=True)
 report={"schema_version":1,"status":"CONCEPT_RENDERED_NOT_FINAL_APPROVED","character":"Super Saiyan God SS Vegito","character_id":554,"dbl_id":"DBL61-01U","rarity":"ULTRA","source":str(SOURCE.relative_to(ROOT)),"source_dimensions":[sw,sh],"source_sha256":hashlib.sha256(raw).hexdigest(),"render_dimensions":[W,H],"frame_count":FRAMES,"frame_duration_ms":FRAME_MS,"loop":True,"motion":["cyan aura pulse","perimeter lightning","moving particles","2px whole-cutout drift"],"popout":"broad upper silhouette overlay; not anatomical segmentation","outputs":[str(gif.relative_to(ROOT)),str(poster.relative_to(ROOT))],"limitations":["source art is a transparent repository cutout, not a high-resolution master","no skeletal body rig","not official in-game animation","concept requires visual review before profile integration"]}
 (OUT/"ssb-vegito-hero-report.json").write_text(json.dumps(report,indent=2)+"\\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__": render()
