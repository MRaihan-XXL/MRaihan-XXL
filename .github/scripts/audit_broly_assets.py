#!/usr/bin/env python3
"""Audit Broly Fury source artwork and manually prepared rig layers."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
SPEC=ROOT/"assets/prototypes/broly/broly_rig_spec.json"
def main():
    spec=json.loads(SPEC.read_text(encoding="utf-8"))
    source=ROOT/spec["character"]["source_art"]
    if not source.is_file(): raise SystemExit(f"Missing source artwork: {source}")
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    im=Image.open(source).convert("RGBA")
    alpha=im.getchannel("A")
    bbox=alpha.getbbox()
    if not bbox: raise SystemExit("Source artwork has empty alpha")
    print(f"SOURCE: PASS {im.width}x{im.height}; alpha={alpha.getextrema()}; bbox={bbox}; sha256={digest}")
    if digest != spec["character"]["source_sha256"]:
        raise SystemExit("Source checksum changed; re-audit before rigging")
    parts_dir=ROOT/"assets/prototypes/broly/parts"
    missing=[]
    for part in spec["parts"]:
        path=parts_dir/(part["name"]+".png")
        if not path.is_file():
            missing.append(part["name"])
            continue
        layer=Image.open(path).convert("RGBA")
        if layer.size != im.size:
            raise SystemExit(f"{path.name}: canvas {layer.size} differs from source {im.size}")
        if layer.getchannel("A").getextrema()[0] == 255:
            raise SystemExit(f"{path.name}: expected transparent pixels")
    if missing:
        print("RIG STATUS: NOT READY — manually segmented layers still missing:")
        for name in missing: print(" -",name)
        print("This is an intentional gate; do not animate a flattened image as if it were a body rig.")
    else:
        print("RIG STATUS: all registered transparent layers present; proceed to Blender rig QA.")
if __name__=="__main__": main()
