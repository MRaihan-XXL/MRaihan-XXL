#!/usr/bin/env python3
"""Deterministic layered 2.5D character-scene compositor.

The pipeline is asset-agnostic. It accepts only local, full-canvas image layers
that the project owner is authorized to use. It does not scrape, download, or
infer character art or animation from external databases.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
ALLOWED_KINDS = {
    "background", "aura_back", "particle_back", "anatomy",
    "frame_rear", "frame_front", "aura_front", "particle_front", "impact",
}
IMAGE_SUFFIXES = {".png", ".webp", ".jpg", ".jpeg"}
MAX_CANVAS = 4096
MAX_PIXELS = 16_000_000
MAX_FRAMES = 600
MAX_SCENE_BYTES = 128 * 1024
MAX_GIF_PIXELS = 24_000_000


class SceneError(ValueError):
    """Raised when a scene manifest or one of its assets is invalid."""


def _fail(message: str) -> None:
    raise SceneError(message)


def _number(value: Any, name: str, minimum: float, maximum: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        _fail(f"{name} must be numeric")
    result = float(value)
    if not math.isfinite(result) or not minimum <= result <= maximum:
        _fail(f"{name} must be between {minimum} and {maximum}")
    return result


def _integer(value: Any, name: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        _fail(f"{name} must be an integer between {minimum} and {maximum}")
    return value


def _asset_path(value: Any, name: str) -> Path:
    if not isinstance(value, str) or not value or len(value) > 240:
        _fail(f"{name} must be a non-empty repository-relative path")
    if "\\" in value or value.startswith("/") or "://" in value or "?" in value or "#" in value:
        _fail(f"{name} must be a local repository-relative path")
    raw_parts = value.split("/")
    if any(part in ("", ".", "..") for part in raw_parts):
        _fail(f"{name} contains an invalid path segment")
    parts = PurePosixPath(value).parts
    if not parts or any(part in ("", ".", "..") for part in parts):
        _fail(f"{name} contains an invalid path segment")
    path = (ROOT / Path(*parts)).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError:
        _fail(f"{name} escapes the repository root")
    if path.suffix.lower() not in IMAGE_SUFFIXES:
        _fail(f"{name} must reference a PNG, WebP, JPG, or JPEG asset")
    if not path.is_file():
        _fail(f"{name} does not exist: {value}")
    return path


def _load_rgba(path: Path, expected_size: tuple[int, int], name: str) -> Image.Image:
    try:
        with Image.open(path) as opened:
            opened.load()
            image = opened.convert("RGBA")
    except (OSError, ValueError) as exc:
        _fail(f"{name} is not a readable raster image: {exc}")
    if image.size != expected_size:
        _fail(f"{name} dimensions {image.size} do not match registered canvas {expected_size}")
    if image.getchannel("A").getbbox() is None:
        _fail(f"{name} is fully transparent")
    return image


def load_scene(scene_path: str | Path) -> tuple[dict[str, Any], Path]:
    manifest_path = Path(scene_path)
    if not manifest_path.is_absolute():
        manifest_path = ROOT / manifest_path
    try:
        manifest_path = manifest_path.resolve()
        manifest_path.relative_to(ROOT.resolve())
    except ValueError:
        _fail("scene manifest must be inside the repository")
    if not manifest_path.is_file() or manifest_path.stat().st_size > MAX_SCENE_BYTES:
        _fail("scene manifest is missing or exceeds 128 KB")
    try:
        scene = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        _fail(f"scene manifest cannot be read: {exc}")
    if not isinstance(scene, dict):
        _fail("scene manifest must be a JSON object")
    validate_scene(scene)
    return scene, manifest_path


def validate_scene(scene: dict[str, Any], check_assets: bool = True) -> None:
    if scene.get("schema_version") != 1:
        _fail("schema_version must be 1")
    scene_id = scene.get("scene_id")
    if not isinstance(scene_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", scene_id):
        _fail("scene_id must be a lowercase slug (3–64 characters)")
    title = scene.get("title")
    if not isinstance(title, str) or not title.strip() or len(title) > 120:
        _fail("title must contain 1–120 characters")

    canvas = scene.get("canvas")
    if not isinstance(canvas, dict):
        _fail("canvas must be an object")
    width = _integer(canvas.get("width"), "canvas.width", 64, MAX_CANVAS)
    height = _integer(canvas.get("height"), "canvas.height", 64, MAX_CANVAS)
    if width * height > MAX_PIXELS:
        _fail("canvas pixel count exceeds the 16 MP safety limit")
    size = (width, height)

    timeline = scene.get("timeline")
    if not isinstance(timeline, dict):
        _fail("timeline must be an object")
    fps = _integer(timeline.get("fps"), "timeline.fps", 1, 60)
    frame_count = _integer(timeline.get("frame_count"), "timeline.frame_count", 2, MAX_FRAMES)
    if not isinstance(timeline.get("loop"), bool):
        _fail("timeline.loop must be a boolean")

    limits = scene.get("motion_limits", {})
    if not isinstance(limits, dict):
        _fail("motion_limits must be an object")
    max_translation = _number(limits.get("translation_percent", 3.0), "motion_limits.translation_percent", 0.0, 25.0)
    max_rotation = _number(limits.get("rotation_degrees", 5.0), "motion_limits.rotation_degrees", 0.0, 45.0)
    max_scale = _number(limits.get("scale_percent", 3.0), "motion_limits.scale_percent", 0.0, 25.0)

    layers = scene.get("layers")
    if not isinstance(layers, list) or not layers or len(layers) > 80:
        _fail("layers must contain 1–80 entries")
    layer_map: dict[str, dict[str, Any]] = {}
    z_values: dict[str, int] = {}
    for index, layer in enumerate(layers):
        prefix = f"layers[{index}]"
        if not isinstance(layer, dict):
            _fail(f"{prefix} must be an object")
        layer_id = layer.get("id")
        if not isinstance(layer_id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,47}", layer_id):
            _fail(f"{prefix}.id must be a lowercase layer identifier")
        if layer_id in layer_map:
            _fail(f"duplicate layer id: {layer_id}")
        kind = layer.get("kind")
        if kind not in ALLOWED_KINDS:
            _fail(f"{layer_id}.kind is unsupported")
        z = _integer(layer.get("z"), f"{layer_id}.z", -10000, 10000)
        opacity = _number(layer.get("opacity", 1.0), f"{layer_id}.opacity", 0.0, 1.0)
        pivot = layer.get("pivot", [width / 2, height / 2])
        if not isinstance(pivot, list) or len(pivot) != 2:
            _fail(f"{layer_id}.pivot must be [x, y]")
        pivot_x = _number(pivot[0], f"{layer_id}.pivot.x", 0.0, float(width))
        pivot_y = _number(pivot[1], f"{layer_id}.pivot.y", 0.0, float(height))
        asset = _asset_path(layer.get("asset"), f"{layer_id}.asset") if check_assets else None
        if check_assets:
            _load_rgba(asset, size, f"{layer_id}.asset")
        if kind == "anatomy":
            part = layer.get("part")
            if not isinstance(part, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,47}", part):
                _fail(f"{layer_id}.part must name a semantic anatomy part")
        layer_map[layer_id] = {
            **layer, "_asset_path": asset, "_pivot": (pivot_x, pivot_y),
            "_opacity": opacity, "_kind": kind, "_z": z,
        }
        z_values[layer_id] = z

    front_frames = [layer for layer in layer_map.values() if layer["_kind"] == "frame_front"]
    if len(front_frames) > 4:
        _fail("at most four foreground frame layers are supported")

    # Parent relationships are optional, but if supplied they must form a valid DAG.
    for layer_id, layer in layer_map.items():
        parent = layer.get("parent")
        if parent is not None and (not isinstance(parent, str) or parent not in layer_map or parent == layer_id):
            _fail(f"{layer_id}.parent must reference another layer")
    for layer_id in layer_map:
        seen: set[str] = set()
        current = layer_id
        while layer_map[current].get("parent") is not None:
            current = layer_map[current]["parent"]
            if current in seen or current == layer_id:
                _fail(f"parent cycle detected at layer {layer_id}")
            seen.add(current)

    tracks = scene.get("tracks", [])
    if not isinstance(tracks, list) or len(tracks) > 80:
        _fail("tracks must be an array with at most 80 entries")
    tracked: set[str] = set()
    for index, track in enumerate(tracks):
        prefix = f"tracks[{index}]"
        if not isinstance(track, dict):
            _fail(f"{prefix} must be an object")
        target = track.get("target")
        if target not in layer_map:
            _fail(f"{prefix}.target references an unknown layer")
        if target in tracked:
            _fail(f"only one track per layer is allowed: {target}")
        tracked.add(target)
        if track.get("interpolation", "smoothstep") not in ("linear", "smoothstep"):
            _fail(f"{prefix}.interpolation must be linear or smoothstep")
        keyframes = track.get("keyframes")
        if not isinstance(keyframes, list) or not 1 <= len(keyframes) <= 120:
            _fail(f"{prefix}.keyframes must contain 1–120 entries")
        previous = -1
        for key_index, key in enumerate(keyframes):
            if not isinstance(key, dict):
                _fail(f"{prefix}.keyframes[{key_index}] must be an object")
            unknown = set(key) - {"frame", "x", "y", "rotation", "scale_x", "scale_y"}
            if unknown:
                _fail(f"{prefix}.keyframes[{key_index}] has unsupported fields: {sorted(unknown)}")
            frame = _integer(key.get("frame"), f"{prefix}.keyframes[{key_index}].frame", 0, frame_count - 1)
            if frame <= previous:
                _fail(f"{prefix}.keyframes must be strictly increasing")
            previous = frame
            x = _number(key.get("x", 0.0), "keyframe.x", -width, width)
            y = _number(key.get("y", 0.0), "keyframe.y", -height, height)
            rotation = _number(key.get("rotation", 0.0), "keyframe.rotation", -45.0, 45.0)
            scale_x = _number(key.get("scale_x", 1.0), "keyframe.scale_x", 0.5, 1.5)
            scale_y = _number(key.get("scale_y", 1.0), "keyframe.scale_y", 0.5, 1.5)
            if abs(x) > width * max_translation / 100 or abs(y) > height * max_translation / 100:
                _fail(f"{target} exceeds motion translation limit")
            if abs(rotation) > max_rotation:
                _fail(f"{target} exceeds motion rotation limit")
            if abs(scale_x - 1.0) * 100 > max_scale or abs(scale_y - 1.0) * 100 > max_scale:
                _fail(f"{target} exceeds motion scale limit")

    popout_passes = scene.get("popout_passes", [])
    if not isinstance(popout_passes, list) or len(popout_passes) > 24:
        _fail("popout_passes must be an array with at most 24 entries")
    popout_ids: set[str] = set()
    max_front_frame_z = max((layer["_z"] for layer in front_frames), default=None)
    for index, popout in enumerate(popout_passes):
        prefix = f"popout_passes[{index}]"
        if not isinstance(popout, dict):
            _fail(f"{prefix} must be an object")
        popout_id = popout.get("id")
        part_id = popout.get("part_id")
        if not isinstance(popout_id, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{1,47}", popout_id):
            _fail(f"{prefix}.id is invalid")
        if popout_id in popout_ids:
            _fail(f"duplicate pop-out pass id: {popout_id}")
        popout_ids.add(popout_id)
        if part_id not in layer_map or layer_map[part_id]["_kind"] != "anatomy":
            _fail(f"{popout_id}.part_id must reference an anatomy layer")
        z = _integer(popout.get("z"), f"{popout_id}.z", -10000, 10000)
        if max_front_frame_z is None or z <= max_front_frame_z:
            _fail(f"{popout_id}.z must be above every foreground frame layer")
        if z <= z_values[part_id]:
            _fail(f"{popout_id}.z must be above its source anatomy layer")
        mask_path = _asset_path(popout.get("mask"), f"{popout_id}.mask") if check_assets else None
        if check_assets:
            mask = _load_mask(mask_path, size)
            if mask.getbbox() is None:
                _fail(f"{popout_id}.mask has no visible pixels")
            if z_values[part_id] >= max_front_frame_z:
                _fail(f"{popout_id}.part_id must be behind the foreground frame before its pop-out pass")

    policy = scene.get("animation_policy", {})
    if not isinstance(policy, dict):
        _fail("animation_policy must be an object")
    if policy.get("require_body_motion", False):
        if not any(layer_map[track["target"]]["_kind"] == "anatomy" and len(track["keyframes"]) > 1 for track in tracks):
            _fail("animation_policy requires at least one animated anatomy layer")
    if policy.get("require_aura_motion", False):
        aura_kinds = {"aura_back", "aura_front"}
        if not any(layer_map[track["target"]]["_kind"] in aura_kinds and len(track["keyframes"]) > 1 for track in tracks):
            _fail("animation_policy requires at least one independently animated aura layer")

    reconstruction = scene.get("rest_pose_validation")
    if reconstruction is not None:
        if not isinstance(reconstruction, dict):
            _fail("rest_pose_validation must be an object")
        source_path = _asset_path(reconstruction.get("source_asset"), "rest_pose_validation.source_asset") if check_assets else None
        ids = reconstruction.get("layer_ids")
        if not isinstance(ids, list) or not ids or len(ids) > 40:
            _fail("rest_pose_validation.layer_ids must contain 1–40 anatomy layer ids")
        if any(layer_id not in layer_map or layer_map[layer_id]["_kind"] != "anatomy" for layer_id in ids):
            _fail("rest_pose_validation may reference only anatomy layers")
        if check_assets:
            _load_rgba(source_path, size, "rest_pose_validation.source_asset")
        _number(reconstruction.get("max_mean_rgb_error", 8.0), "rest_pose_validation.max_mean_rgb_error", 0.0, 255.0)
        _number(reconstruction.get("max_mean_alpha_error", 3.0), "rest_pose_validation.max_mean_alpha_error", 0.0, 255.0)


def _interpolate(track: dict[str, Any] | None, frame: int) -> dict[str, float]:
    defaults = {"x": 0.0, "y": 0.0, "rotation": 0.0, "scale_x": 1.0, "scale_y": 1.0}
    if not track:
        return defaults
    keys = track["keyframes"]
    if len(keys) == 1 or frame <= keys[0]["frame"]:
        return {**defaults, **{key: float(value) for key, value in keys[0].items() if key != "frame"}}
    if frame >= keys[-1]["frame"]:
        return {**defaults, **{key: float(value) for key, value in keys[-1].items() if key != "frame"}}
    left, right = keys[0], keys[-1]
    for a, b in zip(keys, keys[1:]):
        if a["frame"] <= frame <= b["frame"]:
            left, right = a, b
            break
    t = (frame - left["frame"]) / (right["frame"] - left["frame"])
    if track.get("interpolation", "smoothstep") == "smoothstep":
        t = t * t * (3.0 - 2.0 * t)
    output = dict(defaults)
    for key in defaults:
        a = float(left.get(key, defaults[key]))
        b = float(right.get(key, defaults[key]))
        output[key] = a + (b - a) * t
    return output


def _affine_coefficients(pivot: tuple[float, float], state: dict[str, float]) -> tuple[float, float, float, float, float, float]:
    px, py = pivot
    radians = math.radians(state["rotation"])
    cosine, sine = math.cos(radians), math.sin(radians)
    sx, sy = state["scale_x"], state["scale_y"]
    tx, ty = state["x"], state["y"]
    a, b = cosine / sx, sine / sx
    d, e = -sine / sy, cosine / sy
    c = px - a * (px + tx) - b * (py + ty)
    f = py - d * (px + tx) - e * (py + ty)
    return a, b, c, d, e, f


def _transform(image: Image.Image, pivot: tuple[float, float], state: dict[str, float]) -> Image.Image:
    coefficients = _affine_coefficients(pivot, state)
    return image.transform(
        image.size, Image.Transform.AFFINE, coefficients,
        resample=Image.Resampling.BICUBIC, fillcolor=(0, 0, 0, 0),
    )


def _apply_opacity(image: Image.Image, opacity: float) -> Image.Image:
    if opacity >= 0.999:
        return image
    result = image.copy()
    alpha = result.getchannel("A").point(lambda value: round(value * opacity))
    result.putalpha(alpha)
    return result


def _load_mask(path: Path, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as opened:
        opened.load()
        if opened.size != size:
            _fail(f"pop-out mask dimensions {opened.size} do not match {size}")
        if "A" in opened.getbands():
            alpha = opened.getchannel("A")
            # Accept either alpha masks or opaque black/white RGB(A) masks.
            if alpha.getextrema() != (255, 255):
                return alpha
        return opened.convert("L")


def render_frame(scene: dict[str, Any], frame_index: int) -> Image.Image:
    validate_scene(scene, check_assets=True)
    frame_count = scene["timeline"]["frame_count"]
    if not 0 <= frame_index < frame_count:
        _fail(f"frame index must be in 0..{frame_count - 1}")
    width, height = scene["canvas"]["width"], scene["canvas"]["height"]
    size = (width, height)
    track_map = {track["target"]: track for track in scene.get("tracks", [])}
    layer_map = {layer["id"]: layer for layer in scene["layers"]}
    items: list[tuple[int, str, str, dict[str, Any]]] = []
    for layer in scene["layers"]:
        items.append((layer["z"], "layer", layer["id"], layer))
    for popout in scene.get("popout_passes", []):
        items.append((popout["z"], "popout", popout["id"], popout))
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    for _, item_type, item_id, item in sorted(items, key=lambda entry: (entry[0], entry[1], entry[2])):
        if item_type == "layer":
            path = _asset_path(item["asset"], f"{item_id}.asset")
            image = _load_rgba(path, size, f"{item_id}.asset")
            state = _interpolate(track_map.get(item_id), frame_index)
            image = _transform(image, (float(item.get("pivot", [width / 2, height / 2])[0]),
                                       float(item.get("pivot", [width / 2, height / 2])[1])), state)
            image = _apply_opacity(image, float(item.get("opacity", 1.0)))
        else:
            source_part = layer_map[item["part_id"]]
            path = _asset_path(source_part["asset"], f"{item['part_id']}.asset")
            image = _load_rgba(path, size, f"{item['part_id']}.asset")
            state = _interpolate(track_map.get(item["part_id"]), frame_index)
            pivot = source_part.get("pivot", [width / 2, height / 2])
            image = _transform(image, (float(pivot[0]), float(pivot[1])), state)
            mask_path = _asset_path(item["mask"], f"{item_id}.mask")
            mask = _load_mask(mask_path, size)
            transformed_mask = mask.transform(
                size, Image.Transform.AFFINE,
                _affine_coefficients((float(pivot[0]), float(pivot[1])), state),
                resample=Image.Resampling.BICUBIC, fillcolor=0,
            )
            image.putalpha(ImageChops.multiply(image.getchannel("A"), transformed_mask))
            image = _apply_opacity(image, float(source_part.get("opacity", 1.0)))
        canvas.alpha_composite(image)
    return canvas


def _check_rest_pose(scene: dict[str, Any]) -> dict[str, float] | None:
    validation = scene.get("rest_pose_validation")
    if validation is None:
        return None
    width, height = scene["canvas"]["width"], scene["canvas"]["height"]
    reconstructed = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    selected = set(validation["layer_ids"])
    for layer in sorted(scene["layers"], key=lambda item: item["z"]):
        if layer["id"] not in selected:
            continue
        image = _load_rgba(_asset_path(layer["asset"], f"{layer['id']}.asset"), (width, height), layer["id"])
        reconstructed.alpha_composite(image)
    source = _load_rgba(_asset_path(validation["source_asset"], "rest_pose_validation.source_asset"),
                        (width, height), "rest_pose_validation.source_asset")
    difference = ImageChops.difference(source, reconstructed)
    visible = ImageChops.lighter(source.getchannel("A"), reconstructed.getchannel("A"))
    rgb_difference = ImageChops.multiply(difference.convert("RGB"), Image.merge("RGB", (visible, visible, visible)))
    rgb_error = sum(ImageStat.Stat(rgb_difference).mean) / 3.0
    alpha_error = ImageStat.Stat(difference.getchannel("A")).mean[0]
    if rgb_error > float(validation.get("max_mean_rgb_error", 8.0)):
        _fail(f"rest-pose RGB reconstruction error {rgb_error:.2f} exceeds limit")
    if alpha_error > float(validation.get("max_mean_alpha_error", 3.0)):
        _fail(f"rest-pose alpha reconstruction error {alpha_error:.2f} exceeds limit")
    return {"mean_rgb_error": round(rgb_error, 4), "mean_alpha_error": round(alpha_error, 4)}


def render_sequence(scene: dict[str, Any], output_dir: str | Path, make_gif: bool = True) -> dict[str, Any]:
    validate_scene(scene, check_assets=True)
    output = Path(output_dir)
    if not output.is_absolute():
        output = ROOT / output
    output = output.resolve()
    try:
        output.relative_to(ROOT.resolve())
    except ValueError:
        _fail("output directory must remain inside the repository")
    output.mkdir(parents=True, exist_ok=True)

    rest_pose = _check_rest_pose(scene)
    count = scene["timeline"]["frame_count"]
    fps = scene["timeline"]["fps"]
    width, height = scene["canvas"]["width"], scene["canvas"]["height"]
    if make_gif and count * width * height > MAX_GIF_PIXELS:
        _fail(f"GIF would exceed the {MAX_GIF_PIXELS:,}-pixel memory budget; use --no-gif or reduce the scene size/frame count")
    frames: list[Image.Image] = []
    for index in range(count):
        image = render_frame(scene, index)
        image.save(output / f"frame-{index:04d}.png", optimize=True)
        if make_gif:
            frames.append(image)
        if index == 0:
            image.save(output / "poster.png", optimize=True)
    gif_path = None
    if make_gif:
        gif_path = output / "preview.gif"
        gif_frames = [frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=256) for frame in frames]
        gif_frames[0].save(
            gif_path, save_all=True, append_images=gif_frames[1:],
            duration=round(1000 / fps), loop=0 if scene["timeline"]["loop"] else 1,
            disposal=2, optimize=True,
        )
    report = {
        "scene_id": scene["scene_id"],
        "canvas": [scene["canvas"]["width"], scene["canvas"]["height"]],
        "fps": fps,
        "frame_count": count,
        "loop": scene["timeline"]["loop"],
        "rest_pose_validation": rest_pose,
        "output_frames": [f"frame-{index:04d}.png" for index in range(count)],
        "poster": "poster.png",
        "preview": "preview.gif" if gif_path else None,
        "status": "rendered",
    }
    (output / "render-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", required=True, help="repository-relative scene manifest JSON")
    parser.add_argument("--output", required=True, help="repository-relative output directory")
    parser.add_argument("--no-gif", action="store_true", help="export PNG frames and poster only")
    args = parser.parse_args()
    try:
        scene, _ = load_scene(args.scene)
        report = render_sequence(scene, args.output, make_gif=not args.no_gif)
    except SceneError as exc:
        print(f"CHARACTER SCENE: FAIL — {exc}", file=sys.stderr)
        return 1
    print("CHARACTER SCENE: PASS")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
