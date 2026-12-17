#!/usr/bin/env python3
"""Create a clean full-body DBL85-01U cutout with anime-aware segmentation.

The source card art is full-body but includes a large golden energy backdrop.
ISNet-Anime is used to isolate the character; output alpha is quality-gated.
"""
from __future__ import annotations

import io
import sys
import urllib.request
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "characters" / "cut_680.webp"
SOURCE = "https://pbs.twimg.com/media/GvaKF0CXsAAt2VK.jpg"

def fail(message: str) -> None:
    raise SystemExit(f"DBL85-01U ART FETCH: FAIL — {message}")

def main() -> None:
    request = urllib.request.Request(SOURCE, headers={
        "User-Agent": "Mozilla/5.0 (compatible; MRaihanXXL-ProfileAsset/1.0)",
        "Accept": "image/jpeg,image/*,*/*;q=0.8",
    })
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read()
    except Exception as exc:
        fail(f"could not fetch the DBL85-01U full-body art reference: {exc}")

    if len(raw) < 20_000 or len(raw) > 15_000_000:
        fail(f"unexpected source size: {len(raw)} bytes")
    try:
        source = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception as exc:
        fail(f"source image cannot be decoded: {exc}")
    if source.width < 450 or source.height < 450:
        fail(f"source resolution is too small: {source.width}x{source.height}")

    # isnet-anime is specifically trained for anime/cartoon character masks.
    try:
        session = new_session("isnet-anime")
        cutout = remove(source, session=session, post_process_mask=True).convert("RGBA")
    except Exception as exc:
        fail(f"anime-aware foreground extraction failed: {exc}")

    alpha = cutout.getchannel("A")
    bounds = alpha.getbbox()
    if bounds is None:
        fail("segmentation produced an empty alpha mask")
    alpha_min, alpha_max = alpha.getextrema()
    if alpha_min == 255 or alpha_max == 0:
        fail("segmentation did not produce a usable transparent alpha channel")
    occupancy = sum(1 for value in alpha.getdata() if value > 16) / float(alpha.width * alpha.height)
    if not 0.10 <= occupancy <= 0.88:
        fail(f"foreground occupancy {occupancy:.3f} is outside safe limits")

    x0, y0, x1, y1 = bounds
    pad_x = max(8, int((x1 - x0) * 0.035))
    pad_y = max(8, int((y1 - y0) * 0.025))
    crop = cutout.crop((
        max(0, x0 - pad_x), max(0, y0 - pad_y),
        min(cutout.width, x1 + pad_x), min(cutout.height, y1 + pad_y),
    ))
    if crop.width < 220 or crop.height < 300:
        fail(f"isolated figure is unexpectedly small: {crop.width}x{crop.height}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    crop.save(OUT, "WEBP", quality=96, method=6)
    check = Image.open(OUT).convert("RGBA")
    check_alpha = check.getchannel("A")
    if check_alpha.getextrema()[0] == 255:
        fail("output WebP became fully opaque")

    print("DBL85-01U ART FETCH: PASS")
    print(f"  source: {source.width}x{source.height}")
    print(f"  cutout: {check.width}x{check.height}")
    print(f"  foreground occupancy: {occupancy:.1%}")
    print(f"  output: {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.1f} KiB)")

if __name__ == "__main__":
    main()
