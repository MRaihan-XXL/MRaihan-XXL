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
 data_path=ROOT/"data/characters.json"
 roster=json.loads(roster_path.read_text(encoding="utf-8")) if roster_path.exists() else {}
 dataset=json.loads(data_path.read_text(encoding="utf-8")) if data_path.exists() else {}
 chars=roster.get("characters",[])
 metadata=dataset.get("characters",[])
 metadata_heroes=[c for c in metadata if c.get("role")=="hero"]
 metadata_support=[c for c in metadata if c.get("role")=="support"]
 counts={}
 for c in chars: counts[c.get("rarity","UNKNOWN")]=counts.get(c.get("rarity","UNKNOWN"),0)+1
 report_signature=[(c.get("id"),c.get("dbl_id"),c.get("rarity")) for c in chars]
 metadata_signature=[(c.get("id"),c.get("code"),c.get("rarity")) for c in metadata_support]
 invariants={
  "eight_supporting_units":len(chars)==8,
  "all_rarities_allowed":all(c.get("rarity") in ("ULTRA","LEGEND") for c in chars),
  "unique_dbl_ids":len({c.get("dbl_id") for c in chars})==len(chars),
  "main_hero_not_in_supporting_roster":roster.get("main_hero_separate")=="DBL61-01U / character 554",
  "canonical_dataset_has_one_separate_hero":len(metadata_heroes)==1 and metadata_heroes[0].get("code")=="DBL61-01U" and metadata_heroes[0].get("id")==554,
  "canonical_dataset_has_eight_supporters":len(metadata_support)==8,
  "canonical_support_rarities_allowed":all(c.get("rarity") in ("ULTRA","LEGEND") for c in metadata_support),
  "showcase_report_matches_canonical_dataset":report_signature==metadata_signature,
  "support_art_paths_exist":all((ROOT/c.get("art","")).is_file() for c in metadata_support),
  "legacy_showcase_retired":"generated/character-showcase.svg" not in text,
  "staged_roster_manifest_exists":(ROOT/"data/legends-roster-v2.json").is_file(),
  "roster_report_and_canonical_dataset_exist":roster_path.is_file() and data_path.is_file()
 }
 passed=not missing and not oversized and not escaped and not unreadable and all(invariants.values())
 report={"schema_version":2,"status":"PASS" if passed else "FAIL","readme_local_images_checked":len(checked),"checked_images":checked,"missing_paths":missing,"oversized_paths":oversized,"escaped_paths":escaped,"unreadable_paths":unreadable,"roster_counts":counts,"canonical_support_count":len(metadata_support),"invariants":invariants}
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/"profile-asset-validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
 if not passed: raise SystemExit("PROFILE ASSET VALIDATION FAILED")
if __name__=="__main__": main()
