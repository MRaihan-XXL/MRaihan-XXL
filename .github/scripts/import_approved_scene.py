#!/usr/bin/env python3
"""Offline-only importer for a rights-cleared local animation frame sequence.

This tool never opens a browser, fetches a URL, scrapes a game site, or calls an
AI service. It validates local frame files plus a human-reviewed permission
sidecar before writing the standalone player's scene.json and frame assets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[2]
MAX_FRAMES = 600
MAX_FRAME_BYTES = 32 * 1024 * 1024
MAX_TOTAL_BYTES = 256 * 1024 * 1024
MAX_SCENE_BYTES = 64 * 1024
MAX_EDGE = 4096
MAX_PIXELS = 16_000_000
ALLOWED_SUFFIXES = {".png", ".webp", ".jpg", ".jpeg"}
REQUIRED_OPERATIONS = {
    "local_processing",
    "modification",
    "public_display",
    "public_repository_distribution",
}
ALLOWED_ORIGINS = {"user_owned", "commissioned", "licensed", "rights_holder_supplied"}
SCENE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,47}$")
FRAME_RE = re.compile(r"^frame_(\d{4})\.(png|webp|jpg|jpeg)$", re.IGNORECASE)


class IntakeError(ValueError):
    pass


def fail(message: str) -> None:
    print(f"SCENE INTAKE: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _required_text(data: dict[str, Any], key: str, maximum: int = 2048) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > maximum:
        raise IntakeError(f"{key} must be a non-empty string of at most {maximum} characters")
    return value.strip()


def validate_provenance(path: Path) -> dict[str, Any]:
    if not path.is_file() or path.stat().st_size > MAX_SCENE_BYTES:
        raise IntakeError("provenance.json is missing or exceeds 64 KB")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise IntakeError(f"provenance.json is invalid: {exc}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise IntakeError("provenance schema_version must be 1")
    if data.get("rights_status") != "approved":
        raise IntakeError('rights_status must be exactly "approved"')
    if data.get("origin_type") not in ALLOWED_ORIGINS:
        raise IntakeError(f"origin_type must be one of {sorted(ALLOWED_ORIGINS)}")
    for key in ("rights_holder", "permission_basis", "permission_evidence",
                "rights_holder_permission_evidence", "source_origin"):
        _required_text(data, key)
    if data.get("rights_holder_permission_status") != "approved":
        raise IntakeError('rights_holder_permission_status must be exactly "approved"')
    if data.get("underlying_ip_permission_status") != "approved":
        raise IntakeError('underlying_ip_permission_status must be exactly "approved"; fan art alone is not clearance')
    operations = data.get("permitted_operations")
    if not isinstance(operations, list) or not REQUIRED_OPERATIONS.issubset(set(operations)):
        raise IntakeError("permitted_operations must include local_processing, modification, public_display and public_repository_distribution")
    review = data.get("human_rights_review")
    if not isinstance(review, dict) or review.get("status") != "approved":
        raise IntakeError("human_rights_review.status must be approved")
    for key in ("reviewer", "evidence_reference", "reviewed_on"):
        _required_text(review, key)
    return data


def validate_source(input_dir: Path, root: Path = ROOT) -> dict[str, Any]:
    try:
        if input_dir.is_symlink():
            raise IntakeError("input directory must not be a symlink")
        source_dir = input_dir.resolve(strict=True)
        approved_root = (root / "assets" / "approved-scenes").resolve()
        source_dir.relative_to(approved_root)
    except (OSError, ValueError) as exc:
        raise IntakeError("input must be inside assets/approved-scenes/<scene-id>/source") from exc
    if not source_dir.is_dir():
        raise IntakeError("input directory must be a real local directory, not a symlink")
    if source_dir.name != "source":
        raise IntakeError("input directory must be named source")
    sidecar = source_dir.parent / "provenance.json"
    if sidecar.is_symlink():
        raise IntakeError("provenance.json must not be a symlink")
    provenance = validate_provenance(sidecar)

    candidates = sorted(source_dir.iterdir(), key=lambda p: p.name)
    if any(p.is_symlink() for p in candidates):
        raise IntakeError("symlinks are not accepted in the source frame directory")
    files = [p for p in candidates if p.is_file()]
    if len(files) < 2 or len(files) > MAX_FRAMES:
        raise IntakeError(f"source must contain 2–{MAX_FRAMES} frame files")
    if len(files) != len(candidates):
        raise IntakeError("source directory may contain only frame files; remove subdirectories")
    frame_records: list[dict[str, Any]] = []
    total_bytes = 0
    dimensions: tuple[int, int] | None = None
    for expected_index, path in enumerate(files):
        match = FRAME_RE.fullmatch(path.name)
        if not match or int(match.group(1)) != expected_index:
            raise IntakeError("frames must be consecutively named frame_0000, frame_0001, ... with no gaps")
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            raise IntakeError(f"unsupported frame extension: {path.name}")
        size = path.stat().st_size
        if size <= 0 or size > MAX_FRAME_BYTES:
            raise IntakeError(f"{path.name} must be 1 byte–32 MB")
        total_bytes += size
        if total_bytes > MAX_TOTAL_BYTES:
            raise IntakeError("combined source frames exceed the 256 MB intake limit")
        try:
            with Image.open(path) as image:
                image.load()
                width, height = image.size
                if image.format not in {"PNG", "WEBP", "JPEG"}:
                    raise IntakeError(f"{path.name} has unsupported decoded format {image.format}")
                if width <= 0 or height <= 0 or width > MAX_EDGE or height > MAX_EDGE:
                    raise IntakeError(f"{path.name} dimensions must be within 1–{MAX_EDGE}px per edge")
                if width * height > MAX_PIXELS:
                    raise IntakeError(f"{path.name} exceeds the 16 MP limit")
                current_dimensions = (width, height)
                if dimensions is None:
                    dimensions = current_dimensions
                elif current_dimensions != dimensions:
                    raise IntakeError("all frames must use the same registered canvas dimensions")
        except (OSError, UnidentifiedImageError) as exc:
            raise IntakeError(f"{path.name} is not a valid decodable image: {exc}") from exc
        frame_records.append({"path": path, "sha256": sha256_file(path), "dimensions": [width, height]})
    declared = provenance.get("frame_sha256")
    actual = {record["path"].name: record["sha256"] for record in frame_records}
    if not isinstance(declared, dict) or declared != actual:
        raise IntakeError("provenance.frame_sha256 must contain the exact SHA-256 for every source frame")
    return {"source_dir": source_dir, "provenance": provenance, "frames": frame_records,
            "dimensions": list(dimensions or (0, 0))}


def import_scene(input_dir: Path, scene_id: str, title: str, fps: int, root: Path = ROOT) -> dict[str, Any]:
    if not SCENE_ID_RE.fullmatch(scene_id):
        raise IntakeError("scene-id must be 2–48 lowercase letters, digits or hyphens")
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
        raise IntakeError("title must contain 1–120 characters")
    if not isinstance(fps, int) or isinstance(fps, bool) or not 1 <= fps <= 60:
        raise IntakeError("fps must be an integer between 1 and 60")
    report = validate_source(input_dir, root)
    if report["source_dir"].parent.name != scene_id:
        raise IntakeError("scene-id must match the approved source directory name")
    player_dir = root / "player"
    frames_dir = player_dir / "frames" / scene_id
    manifest_path = player_dir / "scene.json"
    if manifest_path.exists():
        raise IntakeError("player/scene.json already exists; review it before replacing an installed scene")
    if frames_dir.exists() and any(frames_dir.iterdir()):
        raise IntakeError(f"player/frames/{scene_id} already contains files; review it before replacing")
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths: list[str] = []
    try:
        for index, record in enumerate(report["frames"]):
            suffix = record["path"].suffix.lower()
            output_name = f"frame-{index:04d}{suffix}"
            destination = frames_dir / output_name
            shutil.copyfile(record["path"], destination)
            frame_paths.append(f"frames/{scene_id}/{output_name}")
        scene = {"title": title.strip(), "fps": fps, "frames": frame_paths}
        manifest_path.write_text(json.dumps(scene, indent=2) + "\n", encoding="utf-8")
    except OSError:
        shutil.rmtree(frames_dir, ignore_errors=True)
        raise
    return {"scene": scene, "manifest": manifest_path, "frame_count": len(frame_paths),
            "dimensions": report["dimensions"], "rights_holder": report["provenance"]["rights_holder"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path,
                        help="assets/approved-scenes/<scene-id>/source")
    parser.add_argument("--scene-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--fps", required=True, type=int)
    args = parser.parse_args()
    try:
        result = import_scene(args.input_dir, args.scene_id, args.title, args.fps)
    except (IntakeError, OSError) as exc:
        fail(str(exc))
    print("SCENE INTAKE: PASS")
    print(f"  scene: {result['scene']['title']}")
    print(f"  frames: {result['frame_count']} @ {args.fps} fps")
    print(f"  canvas: {result['dimensions'][0]}x{result['dimensions'][1]}")
    print(f"  rights holder: {result['rights_holder']}")
    print(f"  manifest: {result['manifest'].relative_to(ROOT)}")


if __name__ == "__main__":
    main()
