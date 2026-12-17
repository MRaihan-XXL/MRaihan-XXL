#!/usr/bin/env python3
"""Fetch and isolate the DBL85-01U Super Saiyan Goku card-art figure.

The referenced card has no published animated art. This script therefore
creates only a static transparent character cutout; motion is added by the
showcase renderer. GrabCut quality gates fail closed instead of silently
committing a poor or empty mask.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "characters" / "cut_680.webp"
SOURCE = "https://pbs.twimg.com/media/GvaKF0CXsAAt2VK.jpg"

def fail(message: str) -> None:
    raise SystemExit(f"DBL85-01U ART FETCH: FAIL — {message}")

def main() -> None:
    request = urllib.request.Request(
        SOURCE,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; MRaihanXXL-ProfileAsset/1.0)",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read()
    except Exception as exc:
        fail(f"could not fetch the referenced DBL85-01U art: {exc}")

    if len(raw) < 20_000 or len(raw) > 15_000_000:
        fail(f"unexpected source size: {len(raw)} bytes")

    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        fail("source response is not a readable raster image")
    height, width = image.shape[:2]
    if width < 450 or height < 450:
        fail(f"source resolution is too small: {width}x{height}")

    # The source art places Goku centrally. GrabCut is constrained to a
    # conservative inner rectangle; no arbitrary limb slicing is performed.
    mask = np.zeros((height, width), np.uint8)
    x, y = int(width * 0.10), int(height * 0.025)
    rw, rh = int(width * 0.80), int(height * 0.95)
    bg_model = np.zeros((1, 65), np.float64)
    fg_model = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(
            image, mask, (x, y, rw, rh), bg_model, fg_model, 9,
            cv2.GC_INIT_WITH_RECT,
        )
    except cv2.error as exc:
        fail(f"foreground segmentation failed: {exc}")

    alpha = np.where(
        (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0
    ).astype(np.uint8)

    # Keep the main figure and meaningful attached fragments; discard tiny
    # isolated background specks before softening the matte.
    count, labels, stats, _ = cv2.connectedComponentsWithStats(
        (alpha > 0).astype(np.uint8), connectivity=8
    )
    if count <= 1:
        fail("segmentation produced no foreground")
    areas = stats[1:, cv2.CC_STAT_AREA]
    largest = int(areas.max())
    keep = np.zeros_like(alpha)
    for component in range(1, count):
        area = int(stats[component, cv2.CC_STAT_AREA])
        if area >= max(80, int(largest * 0.008)):
            keep[labels == component] = 255
    alpha = cv2.morphologyEx(
        keep, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8), iterations=1
    )
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.65)

    ys, xs = np.where(alpha > 12)
    if len(xs) == 0:
        fail("foreground mask is empty")
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    pad_x = max(8, int((x1 - x0) * 0.045))
    pad_y = max(8, int((y1 - y0) * 0.035))
    x0, x1 = max(0, x0 - pad_x), min(width, x1 + pad_x)
    y0, y1 = max(0, y0 - pad_y), min(height, y1 + pad_y)

    crop = image[y0:y1, x0:x1]
    matte = alpha[y0:y1, x0:x1]
    rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = matte

    ratio = float(np.count_nonzero(matte > 16)) / float(matte.size)
    if not 0.12 <= ratio <= 0.88:
        fail(f"foreground occupancy {ratio:.3f} is outside the safe range")
    if rgba.shape[1] < 220 or rgba.shape[0] < 300:
        fail(f"isolated figure is unexpectedly small: {rgba.shape[1]}x{rgba.shape[0]}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(
        ".webp", rgba, [cv2.IMWRITE_WEBP_QUALITY, 92]
    )
    if not ok:
        fail("WebP encoding failed")
    OUT.write_bytes(encoded.tobytes())

    # Re-open the saved asset and verify transparency survived encoding.
    check = cv2.imdecode(np.frombuffer(OUT.read_bytes(), np.uint8), cv2.IMREAD_UNCHANGED)
    if check is None or check.ndim != 3 or check.shape[2] != 4:
        fail("output WebP does not preserve alpha")
    if int(check[:, :, 3].min()) == 255:
        fail("output alpha is fully opaque; cutout generation did not work")

    print("DBL85-01U ART FETCH: PASS")
    print(f"  source: {width}x{height}")
    print(f"  cutout: {check.shape[1]}x{check.shape[0]}")
    print(f"  foreground occupancy: {ratio:.1%}")
    print(f"  output: {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.1f} KiB)")

if __name__ == "__main__":
    main()
