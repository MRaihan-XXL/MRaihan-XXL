#!/usr/bin/env python3
"""Fetch the original transparent DBL85-01U character cutout.

Do not run background segmentation on this asset: its transparent alpha is
already supplied by the upstream character-cutout repository. Preserving
the original alpha avoids black holes and damaged hair/clothing edges.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "characters" / "cut_680.webp"
SOURCE = "https://raw.githubusercontent.com/ZevZX/DBLegendsTier/99500018826fe1b3da4c3ff209f60e1a887c33d1/assets/renders/BChaCut_0680_GokuSS1_680.webp"

def fail(message: str) -> None:
    raise SystemExit(f"DBL85-01U ART FETCH: FAIL — {message}")

def main() -> None:
    request = urllib.request.Request(SOURCE, headers={
        "User-Agent": "Mozilla/5.0 (compatible; MRaihanXXL-ProfileAsset/1.0)",
        "Accept": "image/webp,image/*,*/*;q=0.8",
    })
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read()
    except Exception as exc:
        fail(f"could not fetch the pinned DBL85-01U transparent cutout: {exc}")

    if len(raw) < 5_000 or len(raw) > 5_000_000:
        fail(f"unexpected cutout size: {len(raw)} bytes")
    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if image is None or image.ndim != 3 or image.shape[2] != 4:
        fail("upstream asset is not a readable RGBA/WebP cutout")
    height, width = image.shape[:2]
    if width < 220 or height < 220:
        fail(f"source resolution is too small: {width}x{height}")

    alpha = image[:, :, 3]
    if int(alpha.min()) == 255 or int(alpha.max()) == 0:
        fail("source alpha channel is missing or empty")
    occupancy = float(np.count_nonzero(alpha > 16)) / float(alpha.size)
    if not 0.08 <= occupancy <= 0.92:
        fail(f"transparent cutout occupancy {occupancy:.3f} is outside safe limits")

    # Trim only fully transparent padding; do not alter or regenerate pixels.
    ys, xs = np.where(alpha > 8)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    pad_x = max(3, int((x1 - x0) * 0.025))
    pad_y = max(3, int((y1 - y0) * 0.025))
    x0, x1 = max(0, x0 - pad_x), min(width, x1 + pad_x)
    y0, y1 = max(0, y0 - pad_y), min(height, y1 + pad_y)
    cutout = image[y0:y1, x0:x1].copy()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(".webp", cutout, [cv2.IMWRITE_WEBP_QUALITY, 96])
    if not ok:
        fail("lossless-preserving WebP encoding failed")
    OUT.write_bytes(encoded.tobytes())

    check = cv2.imdecode(np.frombuffer(OUT.read_bytes(), np.uint8), cv2.IMREAD_UNCHANGED)
    if check is None or check.ndim != 3 or check.shape[2] != 4:
        fail("output cutout does not preserve RGBA")
    if int(check[:, :, 3].min()) == 255:
        fail("output alpha became fully opaque")

    print("DBL85-01U ART FETCH: PASS")
    print(f"  source: {width}x{height} (pinned transparent cutout)")
    print(f"  output: {check.shape[1]}x{check.shape[0]}")
    print(f"  alpha occupancy: {occupancy:.1%}")
    print(f"  file: {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.1f} KiB)")

if __name__ == "__main__":
    main()
