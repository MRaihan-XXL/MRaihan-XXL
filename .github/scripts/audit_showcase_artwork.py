#!/usr/bin/env python3
"""Audit the eight supporting-card art sources for dimensions, alpha and provenance."""
import hashlib, json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/"data/characters.json"
OUT=ROOT/"generated/broly-segmentation"
IDS=[554,508,495,586,680,730,748,754,717]
MIN_SHORT,MIN_LONG=900,1400
def main():
 data=json.loads(DATA.read_text(encoding="utf-8")); rows=[]
 for cid in IDS:
  item=next((x for x in data["characters"] if int(x.get("id",-1))==cid),None)
  if not item: rows.append({"id":cid,"status":"MISSING_METADATA"}); continue
  rel=item.get("art"); path=ROOT/rel if rel else None
  if not path or not path.is_file(): rows.append({"id":cid,"name":item.get("name"),"art":rel,"status":"MISSING_ART"}); continue
  raw=path.read_bytes()
  with Image.open(path) as im:
   w,h=im.size; alpha=im.convert("RGBA").getchannel("A")
   ext=list(alpha.getextrema()); bbox=list(alpha.getbbox()) if alpha.getbbox() else None
   occ=round(sum(alpha.histogram()[1:])/(w*h),6)
  short,long=sorted((w,h))
  rows.append({"id":cid,"name":item.get("name"),"dbl_id":item.get("code"),"rarity":item.get("rarity"),"element":item.get("element"),"role":"MAIN_HERO" if cid==554 else "SUPPORTING_CARD","art":rel,"dimensions":[w,h],"alpha_extrema":ext,"alpha_bbox":bbox,"visible_occupancy":occ,"sha256":hashlib.sha256(raw).hexdigest(),"resolution_gate":"PASS" if short>=MIN_SHORT and long>=MIN_LONG else "BLOCKED","web_display_gate":"PASS" if ext[0]==0 and ext[1]==255 and w>=320 and h>=400 else "BLOCKED","web_display_scale_limit":1.0,"alpha_gate":"PASS" if ext[0]==0 and ext[1]==255 and bbox else "REVIEW","status":"POSE_OR_CARD_ART_ONLY"})
 report={"schema_version":1,"artwork_count":len(IDS),"supporting_card_count":8,"main_hero_id":554,"minimum_resolution_px":{"short_edge":MIN_SHORT,"long_edge":MIN_LONG},"production_note":"Resolution alone does not approve rights, pose, crop, or final visual quality.","characters":rows}
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/"showcase-artwork-audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 lines=["# Showcase artwork source audit","",f"Candidates inspected: {len(rows)}","","| Character | DBL ID | Dimensions | Resolution | Alpha | Source |","|---|---|---:|---|---|---|"]
 for x in rows: lines.append("| {} | {} | {} | {} | {} | {} | {} |".format(x.get("name","MISSING"),x.get("dbl_id",x["id"]),x.get("dimensions","—"),x.get("web_display_gate","—"),x.get("resolution_gate","—"),x.get("alpha_gate","—"),x.get("art","—")))
 (OUT/"showcase-artwork-audit.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__": main()
