#!/usr/bin/env python3
"""Validate that the six registered Vegito layers reconstruct the source cutout."""
from __future__ import annotations
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
PARTS = ROOT / "assets" / "characters" / "parts"
LAYOUT = json.loads((PARTS / "parts_layout.json").read_text(encoding="utf-8"))
SOURCE = ROOT / "assets" / "characters" / "cut_554.webp"
Z_ORDER = ("legs", "lower_body", "torso", "arm_left", "arm_hands", "hair_head")

def main() -> None:
    original = Image.open(SOURCE).convert("RGBA")
    reconstructed = Image.new("RGBA", original.size, (0, 0, 0, 0))
    if original.size != (629, 1353):
        raise SystemExit(f"Unexpected source geometry: {original.size}; expected 629x1353")
    for name in Z_ORDER:
        left, top, right, bottom = LAYOUT[name]["bbox"]
        layer = Image.open(PARTS / f"veg_{name}.webp").convert("RGBA")
        expected_size = (right - left, bottom - top)
        if layer.size != expected_size:
            raise SystemExit(f"{name}: part geometry {layer.size} != declared {expected_size}")
        if layer.getchannel("A").getextrema()[0] == 255:
            raise SystemExit(f"{name}: layer lost transparent alpha")
        reconstructed.alpha_composite(layer, (left, top))
    visible = ImageChops.lighter(original.getchannel("A"), reconstructed.getchannel("A"))
    visible_fraction = ImageStat.Stat(visible).mean[0] / 255.0
    rgb_diff = ImageChops.difference(original.convert("RGB"), reconstructed.convert("RGB"))
    weighted_rgb_diff = ImageChops.multiply(rgb_diff, visible.convert("RGB"))
    rgb_mean = (sum(ImageStat.Stat(weighted_rgb_diff).mean) / 3 / max(visible_fraction, 1e-6))
    alpha_mean = ImageStat.Stat(ImageChops.difference(
        original.getchannel("A"), reconstructed.getchannel("A")
    )).mean[0]
    cover_path = ROOT / "assets" / "cover-editorial.svg"
    cover_raw = cover_path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(cover_raw)
    except ET.ParseError as exc:
        raise SystemExit(f"Hero SVG is not valid XML: {exc}")
    if 'id="heroPopout"' not in cover_raw:
        raise SystemExit("Hero SVG is missing the foreground pop-out clip")
    popout_match = __import__("re").search(r'<clipPath id="heroPopout"><path d="([^"]+)"', cover_raw)
    if not popout_match:
        raise SystemExit("Hero foreground mask path is missing")
    popout_path = popout_match.group(1)
    if "L930,450" in popout_path or "H650" in popout_path:
        raise SystemExit("Hero pop-out mask still uses the oversized polygon that exposes lower-body/leg pixels")
    if "hero-body-idle" not in cover_raw or "@keyframes heroBodyIdle" not in cover_raw:
        raise SystemExit("Hero SVG is missing coordinated full-body idle motion")
    if "hero-popout-shadow" not in cover_raw:
        raise SystemExit("Hero SVG is missing the separated foreground depth shadow")
    if 'data-original-energy="VEGITO"' not in cover_raw:
        raise SystemExit("Hero SVG is missing original procedural energy choreography")
    if "veg_aura.webp" in cover_raw or "scene5_oura_01" in cover_raw:
        raise SystemExit("Hero SVG must not embed extracted third-party aura animation assets")
    if 'class="hero-static"' not in cover_raw or 'class="hero-motion"' not in cover_raw:
        raise SystemExit("Hero SVG must include reduced-motion static fallback and animated layers")
    part_nodes = root.findall('.//svg:image[@data-part]', {"svg": "http://www.w3.org/2000/svg"})
    if len(part_nodes) < 18:
        raise SystemExit(f"Hero SVG must render direct registered part images in all depth passes; found {len(part_nodes)}")
    if "hardshadow" in cover_raw:
        raise SystemExit("Hero SVG must not use the blur-inducing hardshadow filter")
    if cover_raw.count("<animateTransform") < 18:
        raise SystemExit("Hero SVG does not contain enough independently animated body-part layers")

    print("VEGITO RIG RECONSTRUCTION")
    print(f"  source size: {original.width}x{original.height}")
    print(f"  layers: {len(Z_ORDER)}")
    print(f"  mean RGB reconstruction error: {rgb_mean:.2f}/255")
    print(f"  mean alpha reconstruction error: {alpha_mean:.2f}/255")
    if rgb_mean > 14 or alpha_mean > 8:
        raise SystemExit("Vegito layers do not reconstruct the source cleanly; repair seams before animation.")
    print("  hero pop-out: present")
    print("  original SVG energy: present; no extracted aura sprite embedded")
    print("  foreground depth shadow: present")
    print("  SMIL part animations: verified")
    print("  reduced-motion fallback: verified")
    print("VEGITO RIG QA: PASS")

if __name__ == "__main__":
    main()
