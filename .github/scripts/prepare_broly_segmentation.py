#!/usr/bin/env python3
"""Prepare a measurable Broly review pack from a preflight-approved master.

This tool never selects the old 320x400 pose-proof cutout as a production
fallback. A source manifest must pass the local provenance and quality gate
before a coordinate grid or annotation template is emitted. It does not
approve rights, invent anatomical masks, or measure pivots.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from broly_source_gate import (
    MANIFEST_RELATIVE_PATH,
    discover_master,
    inspect_master,
)

ROOT = Path(__file__).resolve().parents[2]
SOURCE = discover_master(ROOT)
MANIFEST = ROOT / MANIFEST_RELATIVE_PATH
OUT = ROOT / "generated/broly-segmentation"
GRID_SPACING = 64
MIN_SOURCE_SHORT_EDGE = 900
MIN_SOURCE_LONG_EDGE = 1400
PREVIEW_MAX = (900, 1100)
PARTS = [
    ("hair_foreground", "hair/head silhouette crossing the upper frame", 60),
    ("head_face", "face and head; preserve the original expression", 50),
    ("forward_hand_fist", "foreshortened foreground hand/fist", 80),
    ("near_forearm", "arm segment connected to the foreground hand", 70),
    ("far_arm", "opposite/back arm", 35),
    ("torso", "chest, abdomen and upper body", 40),
    ("waist_fur", "green waist fur / belt region", 45),
    ("lower_body", "purple trousers / hips", 30),
    ("legs", "lower legs and boots", 20),
]

def fail(message: str) -> None:
    raise SystemExit(f"BROLY SEGMENTATION PREP: FAIL — {message}")

def font(size: int):
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def main() -> None:
    if SOURCE is None:
        fail(
            "no production master is installed. The 320x400 repository cutout is pose-proof only; "
            "it is not used to generate new segmentation or production artwork. Add a permitted "
            "high-resolution master and its provenance.json sidecar first."
        )
    source_gate = inspect_master(SOURCE, MANIFEST, ROOT)
    if not source_gate["production_approved"]:
        gate_errors = source_gate.get("errors", []) or source_gate.get("human_rights_review_errors", [])
        fail("production source is not approved: " + "; ".join(gate_errors))
    source = Image.open(SOURCE).convert("RGBA")
    width, height = source.size
    source_bytes = SOURCE.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    alpha = source.getchannel("A")
    alpha_min, alpha_max = alpha.getextrema()
    if alpha_max == 0 or alpha_min == 255:
        fail(f"source alpha is unusable: extrema={alpha_min, alpha_max}")
    bbox = alpha.getbbox()
    if bbox is None:
        fail("source alpha has no visible pixels")
    histogram = alpha.histogram()
    visible = sum(histogram[1:])
    semi = sum(histogram[1:255])
    occupancy = visible / (width * height)
    semi_fraction = semi / max(visible, 1)
    if not 0.08 <= occupancy <= 0.98:
        fail(f"visible-pixel occupancy looks suspicious: {occupancy:.3f}")

    scale = min(PREVIEW_MAX[0] / width, PREVIEW_MAX[1] / height, 1.0)
    preview_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    art = source.resize(preview_size, Image.Resampling.LANCZOS)
    checker = Image.new("RGBA", preview_size, (30, 36, 48, 255))
    d = ImageDraw.Draw(checker)
    tile = 16
    for y in range(0, preview_size[1], tile):
        for x in range(0, preview_size[0], tile):
            if (x // tile + y // tile) % 2:
                d.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(47, 54, 68, 255))
    checker.alpha_composite(art)

    overlay = Image.new("RGBA", preview_size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    sx, sy = preview_size[0] / width, preview_size[1] / height
    for x in range(0, width + 1, GRID_SPACING):
        px = round(x * sx)
        od.line((px, 0, px, preview_size[1]), fill=(90, 220, 255, 110), width=1)
        if x < width:
            od.text((px + 2, 3), str(x), fill=(220, 245, 255, 230), font=font(10))
    for y in range(0, height + 1, GRID_SPACING):
        py = round(y * sy)
        od.line((0, py, preview_size[0], py), fill=(90, 220, 255, 110), width=1)
        if y < height:
            od.text((3, py + 2), str(y), fill=(220, 245, 255, 230), font=font(10))
    checker.alpha_composite(overlay)

    OUT.mkdir(parents=True, exist_ok=True)
    preview_path = OUT / "broly-source-coordinate-grid.png"
    checker.convert("RGB").save(preview_path, optimize=True)

    short_edge, long_edge = sorted((width, height))
    resolution_pass = short_edge >= MIN_SOURCE_SHORT_EDGE and long_edge >= MIN_SOURCE_LONG_EDGE
    blocking_reasons = [] if resolution_pass else [
        f"source is {width}x{height}; minimum required is short edge {MIN_SOURCE_SHORT_EDGE}px and long edge {MIN_SOURCE_LONG_EDGE}px"
    ]
    template = {
        "schema_version": 1,
        "template_type": "broly-anatomy-annotations",
        "status": "annotation-required",
        "character": {"name": "Broly: Fury", "character_id": 730, "dbl_id": "DBL95-02L"},
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": source_sha256,
        "source_gate_status": source_gate["status"],
        "production_approved": source_gate["production_approved"],
        "human_rights_review_recorded": source_gate["human_rights_review_recorded"],
        "canvas": [width, height],
        "coordinate_system": "source-master-pixels; origin top-left",
        "alpha_bbox": list(bbox),
        "instructions": [
            "Trace visible anatomical boundaries; do not use rectangular crops through joints.",
            "All masks must use this exact registered canvas.",
            "Record pivots from visible joint centers; never copy another character's pivots.",
            "Reconstruct hidden pixels only where needed for motion and review against source.",
            "Export each part as a full-canvas transparent image to preserve registration.",
            "The assembled rest pose must match the untouched source with no seams or missing pixels."
        ],
        "parts": [
            {"name": name, "description": description, "polygon": [], "pivot": None,
             "z_index": z_index, "asset": None, "status": "not-annotated"}
            for name, description, z_index in PARTS
        ],
        "occlusion_groups": [
            {"name": "hair_crosses_front_frame", "front_parts": ["hair_foreground"], "status": "not-annotated"},
            {"name": "fist_crosses_front_frame", "front_parts": ["forward_hand_fist", "near_forearm"], "status": "not-annotated"}
        ],
        "review": {"mask_reviewed": False, "pivots_reviewed": False, "rest_pose_reconstruction_passed": False}
    }
    template_path = OUT / "segmentation-annotations.template.json"
    template_path.write_text(json.dumps(template, indent=2) + "\n", encoding="utf-8")
    report = {
        "source": str(SOURCE.relative_to(ROOT)),
        "source_role": "human-reviewed-production-master",
        "source_gate": source_gate,
        "dimensions": [width, height],
        "source_sha256": source_sha256,
        "resolution_gate": {
            "status": "PASS" if resolution_pass else "BLOCKED",
            "minimum_short_edge_px": MIN_SOURCE_SHORT_EDGE,
            "minimum_long_edge_px": MIN_SOURCE_LONG_EDGE,
            "actual_short_edge_px": short_edge,
            "actual_long_edge_px": long_edge,
            "blocking_reasons": blocking_reasons
        },
        "alpha_extrema": [alpha_min, alpha_max],
        "alpha_bbox": list(bbox),
        "visible_occupancy": round(occupancy, 6),
        "semi_transparent_fraction_of_visible": round(semi_fraction, 6),
        "grid_spacing_source_pixels": GRID_SPACING,
        "preview": str(preview_path.relative_to(ROOT)),
        "annotation_template": str(template_path.relative_to(ROOT)),
        "anatomical_masks_created": False,
        "pivots_measured": False,
        "source_preflight_passed": source_gate["source_preflight_passed"],
        "production_master_approved": source_gate["production_approved"],
        "human_source_rights_review_passed": source_gate["human_rights_review_recorded"],
        "reason": "The source passed the technical intake gate and contains a human reviewer attestation. This script still prepares review evidence only; it does not create anatomical masks, measure pivots, approve segmentation, or approve a rig."
    }
    (OUT / "source-inspection.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("BROLY SEGMENTATION PREP: PASS (review pack generated)")
    print("BROLY PRODUCTION SOURCE PREFLIGHT: " + report["source_gate"]["status"])
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
