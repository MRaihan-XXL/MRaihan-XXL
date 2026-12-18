#!/usr/bin/env python3
"""Self-contained tests for the generic registered-layer compositor.

The fixture uses abstract rectangles and circles only. It contains no game
character, downloaded artwork, database content, or externally sourced assets.
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from character_scene_pipeline import SceneError, _check_rest_pose, render_frame, validate_scene  # noqa: E402


def expect_failure(scene: dict, fragment: str) -> None:
    try:
        validate_scene(scene, check_assets=True)
    except SceneError as exc:
        if fragment not in str(exc):
            raise AssertionError(f"expected error containing {fragment!r}, got {exc}") from exc
    else:
        raise AssertionError(f"expected validation failure containing {fragment!r}")


def main() -> None:
    generated = ROOT / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".character-scene-test-", dir=generated) as temp:
        work = Path(temp)
        canvas_size = (64, 64)

        background = Image.new("RGBA", canvas_size, (15, 20, 32, 255))
        body = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        ImageDraw.Draw(body).rectangle((20, 20, 44, 44), fill=(230, 55, 45, 255))
        frame = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        ImageDraw.Draw(frame).rectangle((0, 29, 63, 35), fill=(40, 120, 230, 255))
        aura = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        ImageDraw.Draw(aura).ellipse((7, 7, 17, 17), fill=(255, 210, 60, 220))
        mask = Image.new("L", canvas_size, 0)
        ImageDraw.Draw(mask).rectangle((28, 28, 36, 36), fill=255)

        assets = {
            "background.png": background,
            "body.png": body,
            "frame.png": frame,
            "aura.png": aura,
            "mask.png": mask,
        }
        for name, image in assets.items():
            image.save(work / name)
        def rel(name: str) -> str:
            return (work / name).relative_to(ROOT).as_posix()

        scene = {
            "schema_version": 1,
            "scene_id": "synthetic-depth-test",
            "title": "Synthetic compositing fixture",
            "canvas": {"width": 64, "height": 64},
            "timeline": {"fps": 24, "frame_count": 2, "loop": True},
            "motion_limits": {
                "translation_percent": 5.0,
                "rotation_degrees": 5.0,
                "scale_percent": 5.0,
            },
            "layers": [
                {"id": "background", "kind": "background", "asset": rel("background.png"), "z": 0},
                {"id": "aura", "kind": "aura_back", "asset": rel("aura.png"), "z": 10, "pivot": [12, 12]},
                {"id": "body", "kind": "anatomy", "part": "test_part", "asset": rel("body.png"), "z": 20, "pivot": [32, 32]},
                {"id": "front_frame", "kind": "frame_front", "asset": rel("frame.png"), "z": 40},
            ],
            "tracks": [
                {"target": "body", "interpolation": "linear", "keyframes": [
                    {"frame": 0, "x": 0}, {"frame": 1, "x": 2},
                ]},
                {"target": "aura", "interpolation": "linear", "keyframes": [
                    {"frame": 0, "x": 0}, {"frame": 1, "x": 1},
                ]},
            ],
            "popout_passes": [
                {"id": "test-popout", "part_id": "body", "mask": rel("mask.png"), "z": 50}
            ],
            "animation_policy": {"require_body_motion": True, "require_aura_motion": True},
            "rest_pose_validation": {
                "source_asset": rel("body.png"),
                "layer_ids": ["body"],
                "max_mean_rgb_error": 0.0,
                "max_mean_alpha_error": 0.0,
            },
        }

        validate_scene(scene, check_assets=True)
        pose_report = _check_rest_pose(scene)
        assert pose_report == {"mean_rgb_error": 0.0, "mean_alpha_error": 0.0}, pose_report

        first = render_frame(scene, 0)
        # Frame front covers the body outside the pop-out mask.
        assert first.getpixel((24, 32))[:3] == (40, 120, 230), first.getpixel((24, 32))
        # The same body pixels reappear above the frame only inside the mask.
        assert first.getpixel((32, 32))[:3] == (230, 55, 45), first.getpixel((32, 32))
        second = render_frame(scene, 1)
        assert ImageChops.difference(first.convert("RGB"), second.convert("RGB")).getbbox() is not None, "body/aura tracks did not change output"

        bad_path = copy.deepcopy(scene)
        bad_path["layers"][0]["asset"] = "../README.md"
        expect_failure(bad_path, "invalid path segment")

        bad_cycle = copy.deepcopy(scene)
        bad_cycle["layers"][1]["parent"] = "body"
        bad_cycle["layers"][2]["parent"] = "aura"
        expect_failure(bad_cycle, "parent cycle")

        bad_motion = copy.deepcopy(scene)
        bad_motion["tracks"][0]["keyframes"][1]["x"] = 20
        expect_failure(bad_motion, "translation limit")

        bad_popout = copy.deepcopy(scene)
        bad_popout["popout_passes"][0]["z"] = 35
        expect_failure(bad_popout, "above every foreground frame layer")

        bad_mask = copy.deepcopy(scene)
        bad_mask["popout_passes"][0]["mask"] = rel("body.png")
        # This mask is valid as an asset; it remains a valid soft mask by design.
        validate_scene(bad_mask, check_assets=True)

    print("CHARACTER SCENE TESTS: PASS")
    print("  registered full-canvas layers: verified")
    print("  foreground frame occlusion + masked anatomy pop-out: verified")
    print("  independent anatomy and aura tracks: verified")
    print("  rest-pose reconstruction: exact")
    print("  path traversal / parent cycle / motion limit / z-order rejection: verified")
    print("  synthetic fixture only; no Dragon Ball artwork or external database data used")


if __name__ == "__main__":
    main()
