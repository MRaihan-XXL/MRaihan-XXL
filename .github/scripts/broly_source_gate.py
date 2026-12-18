#!/usr/bin/env python3
"""Fail-closed intake gate for a production Broly source master.

This script does not fetch, scrape, upscale, segment or infer artwork. It
validates a locally supplied source file and a sidecar permission manifest.
The low-resolution repository cutout is deliberately not accepted here.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MASTER_RELATIVE_PATHS = (
    "assets/prototypes/broly/source/master.png",
    "assets/prototypes/broly/source/master.webp",
    "assets/prototypes/broly/source/master.tif",
)
MANIFEST_RELATIVE_PATH = "assets/prototypes/broly/source/provenance.json"
ALLOWED_SUFFIXES = {".png", ".webp", ".tif"}
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_EDGE = 4096
MAX_PIXELS = 16_000_000
MIN_SHORT_EDGE = 900
MIN_LONG_EDGE = 1400
REQUIRED_OPERATIONS = {
    "local_processing",
    "modification",
    "public_display",
    "public_repository_distribution",
}
ALLOWED_ORIGIN_TYPES = {
    "user_owned",
    "commissioned",
    "licensed",
    "rights_holder_supplied",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _text(value: Any, field: str, errors: list[str], maximum: int = 2048) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > maximum:
        errors.append(f"{field} must be a non-empty string of at most {maximum} characters")
        return ""
    return value.strip()


def discover_master(root: Path = ROOT) -> Path | None:
    for relative in MASTER_RELATIVE_PATHS:
        candidate = root / relative
        if candidate.is_file():
            return candidate
    return None


def inspect_master(
    source_path: Path,
    manifest_path: Path,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Return a machine-readable gate report without modifying any source file."""
    errors: list[str] = []
    human_review_errors: list[str] = []
    dimensions: list[int] | None = None
    alpha_extrema: list[int] | None = None
    source_hash: str | None = None
    source_relative: str | None = None
    manifest: dict[str, Any] | None = None

    try:
        source_relative = source_path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        errors.append("source file must be inside the repository working tree")

    if source_relative not in MASTER_RELATIVE_PATHS:
        errors.append("source file path is not one of the approved Broly master intake paths")

    if not source_path.is_file():
        errors.append(f"source file is missing: {source_path}")
    else:
        size = source_path.stat().st_size
        if size <= 0 or size > MAX_FILE_BYTES:
            errors.append(f"source file size must be 1–{MAX_FILE_BYTES} bytes")
        if source_path.suffix.lower() not in ALLOWED_SUFFIXES:
            errors.append("source file extension must be PNG, WebP or TIFF")
        try:
            if 0 < size <= MAX_FILE_BYTES:
                source_hash = sha256_file(source_path)
            if 0 < size <= MAX_FILE_BYTES:
                with Image.open(source_path) as image:
                    image.load()
                    width, height = image.size
                    dimensions = [int(width), int(height)]
                    if image.format not in {"PNG", "WEBP", "TIFF"}:
                        errors.append(f"unsupported decoded image format: {image.format}")
                    if width <= 0 or height <= 0 or width > MAX_EDGE or height > MAX_EDGE:
                        errors.append(f"source edge dimensions must be within 1–{MAX_EDGE}px")
                    if width * height > MAX_PIXELS:
                        errors.append(f"source canvas must not exceed {MAX_PIXELS} pixels")
                    short_edge, long_edge = sorted((width, height))
                    if short_edge < MIN_SHORT_EDGE or long_edge < MIN_LONG_EDGE:
                        errors.append(
                            f"source resolution is {width}x{height}; requires short edge "
                            f">={MIN_SHORT_EDGE}px and long edge >={MIN_LONG_EDGE}px"
                        )
                    if image.mode not in {"RGBA", "LA"}:
                        errors.append("source master must preserve a transparent alpha channel (RGBA or LA)")
                    alpha = image.convert("RGBA").getchannel("A")
                    alpha_min, alpha_max = alpha.getextrema()
                    alpha_extrema = [int(alpha_min), int(alpha_max)]
                    if alpha_max == 0 or alpha_min == 255:
                        errors.append("source alpha must contain both transparent and visible pixels")
        except Exception as exc:
            errors.append(f"source image could not be decoded safely: {exc}")

    if not manifest_path.is_file():
        errors.append(f"permission manifest is missing: {manifest_path}")
    elif manifest_path.stat().st_size > 64 * 1024:
        errors.append("permission manifest exceeds the 64 KB safety limit")
    else:
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                errors.append("permission manifest root must be a JSON object")
            else:
                manifest = loaded
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"permission manifest is not valid JSON: {exc}")

    if manifest is not None:
        if manifest.get("schema_version") != 1:
            errors.append("permission manifest schema_version must be 1")
        if manifest.get("character_id") != 730 or manifest.get("dbl_id") != "DBL95-02L":
            errors.append("permission manifest must identify Broly: Fury / DBL95-02L / character 730")
        if manifest.get("source_file") != source_relative:
            errors.append("manifest source_file does not match the selected master path")
        if manifest.get("source_sha256") != source_hash or not re.fullmatch(
            r"[0-9a-f]{64}", str(manifest.get("source_sha256", ""))
        ):
            errors.append("manifest source_sha256 does not match the source file bytes")
        if manifest.get("dimensions") != dimensions:
            errors.append("manifest dimensions do not match the decoded source image")
        if manifest.get("rights_status") != "approved":
            errors.append('rights_status must be exactly "approved"')

        origin_type = manifest.get("origin_type")
        if not isinstance(origin_type, str) or origin_type not in ALLOWED_ORIGIN_TYPES:
            errors.append(f"origin_type must be one of {sorted(ALLOWED_ORIGIN_TYPES)}")
        _text(manifest.get("rights_holder"), "rights_holder", errors)
        _text(manifest.get("permission_basis"), "permission_basis", errors)
        _text(manifest.get("permission_evidence"), "permission_evidence", errors)
        _text(
            manifest.get("rights_holder_permission_evidence"),
            "rights_holder_permission_evidence",
            errors,
        )
        if manifest.get("rights_holder_permission_status") != "approved":
            errors.append('rights_holder_permission_status must be exactly "approved" for the underlying Dragon Ball character IP')
        source_origin = _text(manifest.get("source_origin"), "source_origin", errors)
        origin_host = ""
        if source_origin in {"user-created", "commissioned-original"}:
            origin_host = ""
        else:
            try:
                candidate_url = source_origin if "://" in source_origin else "//" + source_origin
                origin_host = (urlsplit(candidate_url).hostname or "").lower()
            except ValueError:
                errors.append("source_origin URL is malformed")
            if not origin_host:
                errors.append("source_origin must be a known origin label or a URL with a hostname")
        if origin_host == "dblegends.net" or origin_host.endswith(".dblegends.net"):
            _text(manifest.get("site_permission_evidence"), "site_permission_evidence", errors)
            if manifest.get("site_permission_status") != "approved":
                errors.append('site_permission_status must be exactly "approved" for DBLegends-derived content')
        review = manifest.get("human_rights_review")
        if not isinstance(review, dict):
            human_review_errors.append("human_rights_review must be an object signed off by a human reviewer")
            review = {}
        if review.get("status") != "approved":
            human_review_errors.append('human_rights_review.status must be exactly "approved"')
        _text(review.get("reviewer"), "human_rights_review.reviewer", human_review_errors)
        _text(review.get("evidence_reference"), "human_rights_review.evidence_reference", human_review_errors)
        reviewed_on = review.get("reviewed_on")
        if not isinstance(reviewed_on, str):
            human_review_errors.append("human_rights_review.reviewed_on must be an ISO date")
        else:
            try:
                date.fromisoformat(reviewed_on)
            except ValueError:
                human_review_errors.append("human_rights_review.reviewed_on must use YYYY-MM-DD")
        if review.get("permission_scope_checked") is not True:
            human_review_errors.append("human_rights_review.permission_scope_checked must be true")
        for review_field in (
            "character_identity_and_pose_checked",
            "image_geometry_and_alpha_checked",
            "license_and_permissions_checked",
            "no_upscale_from_poseproof",
        ):
            if review.get(review_field) is not True:
                human_review_errors.append(f"human_rights_review.{review_field} must be true")

        permitted = manifest.get("permitted_operations")
        if not isinstance(permitted, list) or not all(isinstance(item, str) for item in permitted):
            errors.append("permitted_operations must be an array of strings")
            permitted = []
        permitted_set = set(permitted)
        missing_operations = sorted(REQUIRED_OPERATIONS - permitted_set)
        if missing_operations:
            errors.append("permission evidence does not cover required operations: " + ", ".join(missing_operations))
        if manifest.get("automated_source_collection") is not False:
            errors.append("automated_source_collection must be false; provide the source manually")
        ai_processing = manifest.get("ai_processing")
        if not isinstance(ai_processing, str) or ai_processing not in {"not_used", "not_authorized"}:
            errors.append('ai_processing must be "not_used" or "not_authorized" for this pipeline')

    review_attestation_recorded = manifest is not None and not human_review_errors
    production_approved = not errors and review_attestation_recorded
    report = {
        "schema_version": 1,
        "gate": "BROLY_PRODUCTION_SOURCE_INTAKE",
        "status": "PASS" if production_approved else "BLOCKED",
        "source_preflight_passed": not errors,
        "human_rights_review_required": not review_attestation_recorded,
        "human_rights_review_recorded": review_attestation_recorded,
        "production_approved": production_approved,
        "source_file": source_relative,
        "source_sha256": source_hash,
        "dimensions": dimensions,
        "alpha_extrema": alpha_extrema,
        "limits": {
            "minimum_short_edge_px": MIN_SHORT_EDGE,
            "minimum_long_edge_px": MIN_LONG_EDGE,
            "maximum_edge_px": MAX_EDGE,
            "maximum_pixels": MAX_PIXELS,
            "maximum_file_bytes": MAX_FILE_BYTES,
        },
        "manifest_file": (
            manifest_path.resolve().relative_to(root.resolve()).as_posix()
            if manifest_path.exists() and manifest_path.resolve().is_relative_to(root.resolve())
            else str(manifest_path)
        ),
        "permission_evidence_reference": manifest.get("permission_evidence") if manifest else None,
        "permitted_operations": manifest.get("permitted_operations", []) if manifest else [],
        "automated_source_collection": False,
        "ai_processing": "not_used",
        "source_preflight_errors": errors,
        "human_rights_review_errors": human_review_errors,
        "errors": errors + human_review_errors,
        "note": (
            "This gate checks declared provenance and technical constraints; it does not make "
            "a legal determination or independently verify a license. The human_rights_review "
            "object is an explicit human attestation, not an automated verification. Keep the "
            "underlying permission evidence available for human review."
        ),
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-production", action="store_true",
                        help="exit non-zero unless an approved production master passes every gate")
    parser.add_argument("--source", type=Path, help="explicit local source path (never fetched)")
    parser.add_argument("--manifest", type=Path, help="explicit local sidecar permission manifest")
    parser.add_argument("--report", type=Path, help="write the JSON report to this local path")
    args = parser.parse_args()

    source = args.source or discover_master(ROOT)
    manifest = args.manifest or (ROOT / MANIFEST_RELATIVE_PATH)
    if source is None:
        report = {
            "schema_version": 1,
            "gate": "BROLY_PRODUCTION_SOURCE_INTAKE",
            "status": "BLOCKED",
            "source_preflight_passed": False,
            "human_rights_review_required": True,
            "human_rights_review_recorded": False,
            "production_approved": False,
            "source_file": None,
            "errors": ["no production master exists at any approved intake path"],
            "limits": {
                "minimum_short_edge_px": MIN_SHORT_EDGE,
                "minimum_long_edge_px": MIN_LONG_EDGE,
                "maximum_edge_px": MAX_EDGE,
                "maximum_pixels": MAX_PIXELS,
                "maximum_file_bytes": MAX_FILE_BYTES,
            },
            "note": "The 320x400 repository cutout is a pose-proof fallback and is not accepted as a production master.",
        }
    else:
        report = inspect_master(source, manifest, ROOT)

    encoded = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    if args.require_production and not report["production_approved"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
