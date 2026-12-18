#!/usr/bin/env python3
"""Synthetic, offline tests for the approved-scene intake and player manifest."""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from import_approved_scene import IntakeError, import_scene, validate_source


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_fixture(root: Path, scene_id: str = "synthetic-test") -> Path:
    source = root / "assets" / "approved-scenes" / scene_id / "source"
    source.mkdir(parents=True)
    hashes = {}
    for index in range(3):
        path = source / f"frame_{index:04d}.png"
        image = Image.new("RGBA", (320, 240), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((70 + index * 4, 40, 250 + index * 4, 220), fill=(30, 150, 230, 220))
        image.save(path)
        hashes[path.name] = digest(path)
    provenance = {
        "schema_version": 1,
        "rights_status": "approved",
        "origin_type": "commissioned",
        "rights_holder": "Synthetic test fixture",
        "permission_basis": "Generated geometric test fixture",
        "permission_evidence": "test-fixture-only",
        "rights_holder_permission_status": "approved",
        "rights_holder_permission_evidence": "test-fixture-only",
        "underlying_ip_permission_status": "approved",
        "source_origin": "commissioned-original",
        "permitted_operations": [
            "local_processing", "modification", "public_display", "public_repository_distribution"
        ],
        "human_rights_review": {
            "status": "approved",
            "reviewer": "Automated synthetic test",
            "evidence_reference": "test-fixture-only",
            "reviewed_on": "2026-12-18"
        },
        "frame_sha256": hashes
    }
    (source.parent / "provenance.json").write_text(json.dumps(provenance), encoding="utf-8")
    return source


def expect_reject(label, callback):
    try:
        callback()
    except IntakeError:
        print(f"PASS — rejects {label}")
        return
    raise AssertionError(f"accepted invalid input: {label}")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="scene-intake-test-") as temporary:
        root = Path(temporary)
        source = make_fixture(root)
        report = validate_source(source, root)
        assert len(report["frames"]) == 3
        assert report["dimensions"] == [320, 240]
        result = import_scene(source, "synthetic-test", "Synthetic motion test", 24, root)
        assert result["frame_count"] == 3
        scene = json.loads((root / "player" / "scene.json").read_text())
        assert scene["fps"] == 24 and len(scene["frames"]) == 3
        assert all((root / "player" / path).is_file() for path in scene["frames"])
        print("PASS — imports rights-cleared local frames and writes a player scene")

        bad_root = root / "bad-rights"
        bad_source = make_fixture(bad_root, "bad-rights")
        sidecar = bad_source.parent / "provenance.json"
        data = json.loads(sidecar.read_text())
        data["underlying_ip_permission_status"] = "review_required"
        sidecar.write_text(json.dumps(data))
        expect_reject("unapproved underlying IP rights", lambda: validate_source(bad_source, bad_root))

        gap_root = root / "gap"
        gap_source = make_fixture(gap_root, "gap")
        (gap_source / "frame_0001.png").unlink()
        expect_reject("gapped frame numbering", lambda: validate_source(gap_source, gap_root))

        mismatch_root = root / "mismatch"
        mismatch_source = make_fixture(mismatch_root, "mismatch")
        extra = mismatch_source / "frame_0003.png"
        Image.new("RGBA", (321, 240), (0, 0, 0, 0)).save(extra)
        data = json.loads((mismatch_source.parent / "provenance.json").read_text())
        data["frame_sha256"][extra.name] = digest(extra)
        (mismatch_source.parent / "provenance.json").write_text(json.dumps(data))
        expect_reject("inconsistent registered canvas", lambda: validate_source(mismatch_source, mismatch_root))

        no_permission_root = root / "no-permission"
        no_permission_source = make_fixture(no_permission_root, "no-permission")
        sidecar = no_permission_source.parent / "provenance.json"
        data = json.loads(sidecar.read_text())
        data["rights_holder_permission_status"] = "review_required"
        sidecar.write_text(json.dumps(data))
        expect_reject("missing rights-holder permission", lambda: validate_source(no_permission_source, no_permission_root))

    print("SCENE INTAKE TESTS: PASS")


if __name__ == "__main__":
    main()
