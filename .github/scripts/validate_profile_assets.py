#!/usr/bin/env python3
"""Validate README-local images and the editorial roster's structural invariants."""
import json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
README=ROOT/"README.md"
OUT=ROOT/"generated/profile-qa"
def main():
 text=README.read_text(encoding="utf-8")
 refs=[]
 refs += re.findall(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']',text,re.I)
 refs += re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
 checked=[]; missing=[]; oversized=[]; escaped=[]; unreadable=[]
 for raw in refs:
  url=raw.strip().split()[0].strip("<>")
  if url.startswith(("https://","http://","data:","#")): continue
  path=url.split("?",1)[0].split("#",1)[0]
  if not path: continue
  target=(ROOT/path).resolve()
  try:
   target.relative_to(ROOT.resolve())
  except ValueError:
   escaped.append(path)
   continue
  if not target.is_file():
   missing.append(path); continue
  size=target.stat().st_size
  row={"path":path,"size_bytes":size,"status":"PASS"}
  if size>12*1024*1024:
   row["status"]="OVERSIZED"; oversized.append(path)
  try:
   if target.suffix.lower()==".svg":
    ET.parse(target)
    row["format"]="SVG"
   else:
    with Image.open(target) as im:
     im.verify()
    with Image.open(target) as im:
     row["dimensions"]=list(im.size)
     row["format"]=im.format
     if im.format=="GIF": row["frames"]=getattr(im,"n_frames",1)
  except Exception as exc:
   row["status"]="UNREADABLE"
   row["error"]=str(exc)
   unreadable.append(path)
  checked.append(row)
 roster_path=ROOT/"assets/prototypes/roster/preview/roster-showcase-report.json"
 roster=json.loads(roster_path.read_text(encoding="utf-8")) if roster_path.exists() else {}
 chars=roster.get("characters",[])
 counts={}
 for c in chars: counts[c.get("rarity","UNKNOWN")]=counts.get(c.get("rarity","UNKNOWN"),0)+1
 invariants={
  "eight_supporting_units":len(chars)==8,
  "all_rarities_allowed":all(c.get("rarity") in ("ULTRA","LEGEND") for c in chars),
  "unique_dbl_ids":len({c.get("dbl_id") for c in chars})==len(chars),
  "main_hero_not_in_supporting_roster":roster.get("main_hero_separate")=="DBL61-01U / character 554",
  "roster_gif_referenced_in_readme":text.count("assets/prototypes/roster/preview/roster-showcase.gif")==1,
  "legacy_duplicate_showcase_removed":"assets/character-showcase-animated.gif" not in text
 }
 passed=not missing and not oversized and not escaped and not unreadable and all(invariants.values())
 report={"schema_version":1,"status":"PASS" if passed else "FAIL","readme_local_images_checked":len(checked),"checked_images":checked,"missing_paths":missing,"oversized_paths":oversized,"escaped_paths":escaped,"unreadable_paths":unreadable,"roster_counts":counts,"invariants":invariants}
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/"profile-asset-validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
 if not passed: raise SystemExit("PROFILE ASSET VALIDATION FAILED")
if __name__=="__main__": main()
