#!/usr/bin/env python3
"""Rebuild the three segmented Legends cutouts (726, 730, 751).

The owner-supplied dblegends.net page bundles are local working references and
are not committed. Point SOURCE at the folder that holds the raw HopeCard
posters (or pass --source), then run:

    python tools/build_legends_cutouts.py --source <bundle-root>

Method (verified in docs/visual/_audit):
- Segment a tight crop around the subject with rembg `isnet-anime`. Cropping
  first keeps the character large in the model input, which is what fixed the
  726 / 751 mattes.
- Tighten the soft alpha matte (drop translucent smoke), remove small islands.
- For 751, intersect with a silhouette lasso so the attack energy outside the
  two fighters is not kept.
- Crop to the alpha box and write 900px-max WEBP.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
CHAR_DIR = ROOT / "assets/legends/characters"

# crop box in source poster coordinates, alpha window, min island area
JOBS = [
    dict(id=726, name="726", crop=(36, 150, 500, 760), lo=0.50, hi=0.82, min_area=600, poly=None),
    dict(id=730, name="730", crop=(0, 130, 512, 790), lo=0.45, hi=0.78, min_area=500, poly=None),
    dict(id=751, name="751", crop=(90, 230, 430, 1000), lo=0.50, hi=0.82, min_area=800,
         poly=[
             (150, 3), (205, 15), (245, 70), (285, 130), (318, 195), (326, 250), (332, 300),
             (320, 345), (318, 390), (322, 430), (315, 480), (305, 520), (280, 560), (250, 585),
             (225, 605), (200, 625), (192, 648), (165, 662), (120, 662), (95, 650), (84, 620),
             (74, 585), (68, 548), (55, 500), (52, 440), (72, 400), (62, 360), (42, 315),
             (38, 260), (40, 200), (48, 150), (55, 105), (88, 92), (102, 80), (60, 92),
             (25, 88), (18, 62), (35, 48), (75, 45), (95, 52), (100, 70), (90, 35), (118, 12),
         ]),
]


def find_source(root: Path, ident: int) -> Path:
    patterns = {
        726: "*GokuBlackXV2_726_HopeCard*",
        730: "*BrolyB_730_HopeCard*",
        751: "*GokuSS4_751_HopeCard*",
    }[ident]
    hits = list(root.rglob(patterns))
    if not hits:
        raise FileNotFoundError(f"no HopeCard poster for {ident} under {root}")
    return hits[0]


def refine(im: Image.Image, job: dict) -> Image.Image:
    arr = np.asarray(im.convert("RGBA")).astype(np.float32) / 255.0
    alpha = arr[:, :, 3]
    lo, hi = job["lo"], job["hi"]
    t = np.clip((alpha - lo) / max(1e-6, hi - lo), 0, 1)
    t = t * t * (3 - 2 * t)
    if job["poly"]:
        pm = Image.new("L", im.size, 0)
        ImageDraw.Draw(pm).polygon(job["poly"], fill=255)
        pm = pm.filter(ImageFilter.GaussianBlur(2.5))
        t = t * (np.asarray(pm).astype(np.float32) / 255.0)
    lbl, n = ndimage.label(t > 0.3)
    if n > 1:
        sizes = ndimage.sum(t > 0.3, lbl, range(1, n + 1))
        keep = np.zeros_like(t, dtype=bool)
        for i, sz in enumerate(sizes):
            if sz >= job["min_area"]:
                keep |= lbl == i + 1
        keep = ndimage.binary_dilation(keep, iterations=2)
        t = np.where(keep, t, 0)
    arr[:, :, 3] = t
    out = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    bb = out.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
    out = out.crop(bb)
    if out.height > 900:
        s = 900 / out.height
        out = out.resize((int(round(out.width * s)), 900), Image.LANCZOS)
    if out.width > 760:
        s = 760 / out.width
        out = out.resize((760, int(round(out.height * s))), Image.LANCZOS)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=os.environ.get("LEGENDS_SOURCE_DIR", "."),
                    help="folder containing the owner-supplied HopeCard posters")
    args = ap.parse_args()
    try:
        from rembg import new_session, remove
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("rembg is required to rebuild cutouts: pip install rembg onnxruntime") from exc

    src_root = Path(args.source)
    session = new_session("isnet-anime")
    for job in JOBS:
        poster = find_source(src_root, job["id"])
        im = Image.open(poster).convert("RGB").crop(job["crop"])
        cut = remove(im, session=session)
        out = refine(cut, job)
        target = CHAR_DIR / f"{job['id']}.webp"
        out.save(target, "WEBP", quality=94, method=6)
        a = np.asarray(out.getchannel("A")) / 255.0
        print(job["id"], out.size, "transparent", round(float((a < 0.05).mean()), 3), "->", target)


if __name__ == "__main__":
    main()
