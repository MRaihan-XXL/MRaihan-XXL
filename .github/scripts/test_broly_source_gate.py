#!/usr/bin/env python3
"""Synthetic-only tests for the fail-closed Broly production source gate."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from broly_source_gate import inspect_master  # noqa: E402


class BrolySourceGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "assets/prototypes/broly/source/master.png"
        self.manifest_path = self.root / "assets/prototypes/broly/source/provenance.json"
        self.source.parent.mkdir(parents=True, exist_ok=True)
        image = Image.new("RGBA", (1600, 1000), (0, 0, 0, 0))
        ImageDraw.Draw(image).ellipse((250, 100, 1350, 900), fill=(80, 180, 80, 255))
        image.save(self.source, format="PNG")
        self.manifest = {
            "schema_version": 1,
            "character_id": 730,
            "dbl_id": "DBL95-02L",
            "source_file": "assets/prototypes/broly/source/master.png",
            "source_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "dimensions": [1600, 1000],
            "origin_type": "licensed",
            "rights_holder": "Synthetic test fixture owner",
            "permission_basis": "Synthetic fixture used only to test the gate",
            "permission_evidence": "synthetic-test-fixture:source-intake",
            "source_origin": "https://dblegends.net/character/730",
            "site_permission_evidence": "synthetic-test-fixture:dblegends-admin-grant",
            "rights_holder_permission_evidence": "synthetic-test-fixture:rightsholder-grant",
            "rights_holder_permission_status": "approved",
            "site_permission_status": "approved",
            "rights_status": "approved",
            "human_rights_review": {
                "status": "approved",
                "reviewer": "Synthetic test reviewer",
                "reviewed_on": "2026-12-18",
                "evidence_reference": "synthetic-test-fixture:human-review",
                "permission_scope_checked": True,
                "character_identity_and_pose_checked": True,
                "image_geometry_and_alpha_checked": True,
                "license_and_permissions_checked": True,
                "no_upscale_from_poseproof": True,
            },
            "permitted_operations": [
                "local_processing",
                "modification",
                "public_display",
                "public_repository_distribution",
            ],
            "automated_source_collection": False,
            "ai_processing": "not_used",
        }
        self.write_manifest()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_manifest(self) -> None:
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def gate(self):
        return inspect_master(self.source, self.manifest_path, self.root)

    def test_segmentation_prep_requires_final_production_approval(self) -> None:
        root = Path(__file__).resolve().parents[2]
        source = (root / ".github/scripts/prepare_broly_segmentation.py").read_text(encoding="utf-8")
        self.assertIn('source_gate["production_approved"]', source)
        self.assertNotIn('if not source_gate["source_preflight_passed"]:', source)

    def test_broly_workflow_never_renders_or_publishes_stale_fallback_concepts(self) -> None:
        root = Path(__file__).resolve().parents[2]
        workflow = (root / ".github/workflows/broly-segmentation-review.yml").read_text(encoding="utf-8")
        self.assertIn("contents: read", workflow)
        self.assertIn("broly_source_gate.py --require-production", workflow)
        self.assertIn("prepare_broly_segmentation.py", workflow)
        self.assertIn("actions/upload-artifact@v4", workflow)
        self.assertNotIn("render_broly_popout_concept.py", workflow)
        self.assertNotIn("render_broly_web_showcase.py", workflow)
        self.assertNotIn("render_ssb_hero_concept.py", workflow)
        self.assertNotIn("render_roster_showcase.py", workflow)
        self.assertNotIn("Commit visual QA evidence", workflow)
        self.assertNotIn("git push", workflow)

    def test_legacy_broly_rig_has_no_production_master_reference(self) -> None:
        root = Path(__file__).resolve().parents[2]
        rig = json.loads((root / "assets/prototypes/broly/rig.json").read_text(encoding="utf-8"))
        self.assertIsNone(rig["source_master"])
        self.assertFalse(rig["pose_proof_source"]["production_eligible"])
        self.assertEqual(rig["status"], "unrigged-template-source-blocked")

    def test_legacy_segmentation_template_is_poseproof_only(self) -> None:
        root = Path(__file__).resolve().parents[2]
        template = json.loads((root / "assets/prototypes/broly/segmentation-annotations.template.json").read_text(encoding="utf-8"))
        self.assertFalse(template["production_eligible"])
        self.assertEqual(template["source_role"], "historical-pose-proof-only")
        self.assertIn("320x400", template["blocked_reason"])

    def test_valid_synthetic_master_passes(self) -> None:
        report = self.gate()
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["source_preflight_passed"])
        self.assertTrue(report["human_rights_review_recorded"])
        self.assertTrue(report["production_approved"])
        self.assertEqual(report["dimensions"], [1600, 1000])

    def test_missing_manifest_is_blocked(self) -> None:
        self.manifest_path.unlink()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("manifest is missing" in error for error in report["errors"]))

    def test_empty_manifest_object_is_blocked(self) -> None:
        self.manifest_path.write_text("{}", encoding="utf-8")
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("schema_version" in error for error in report["errors"]))

    def test_oversized_manifest_is_blocked(self) -> None:
        self.manifest_path.write_text(" " * (64 * 1024 + 1), encoding="utf-8")
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("64 KB" in error for error in report["errors"]))

    def test_checksum_mismatch_is_blocked(self) -> None:
        self.manifest["source_sha256"] = "0" * 64
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_tiff_is_not_a_production_master_format(self) -> None:
        tiff_path = self.source.with_suffix(".tif")
        image = Image.new("RGBA", (1600, 1000), (0, 0, 0, 0))
        ImageDraw.Draw(image).ellipse((250, 100, 1350, 900), fill=(80, 180, 80, 255))
        image.save(tiff_path, format="TIFF")
        report = inspect_master(tiff_path, self.manifest_path, self.root)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("approved Broly master intake paths" in error for error in report["errors"]))

    def test_low_resolution_master_is_blocked(self) -> None:
        image = Image.new("RGBA", (320, 400), (0, 0, 0, 0))
        ImageDraw.Draw(image).rectangle((40, 30, 280, 360), fill=(20, 150, 70, 255))
        image.save(self.source, format="PNG")
        self.manifest["source_sha256"] = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.manifest["dimensions"] = [320, 400]
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("requires short edge" in error for error in report["errors"]))

    def test_unapproved_rights_are_blocked(self) -> None:
        self.manifest["rights_status"] = "review_required"
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_db_legends_origin_requires_site_permission(self) -> None:
        self.manifest.pop("site_permission_evidence")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("site_permission_evidence" in error for error in report["errors"]))

    def test_all_sources_require_underlying_character_rights_permission(self) -> None:
        self.manifest["source_origin"] = "commissioned-original"
        self.manifest["origin_type"] = "commissioned"
        self.manifest.pop("site_permission_evidence")
        self.manifest.pop("site_permission_status")
        self.manifest.pop("rights_holder_permission_evidence")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("rights_holder_permission_evidence" in error for error in report["errors"]))

    def test_unapproved_underlying_character_rights_are_blocked(self) -> None:
        self.manifest["rights_holder_permission_status"] = "review_required"
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_commissioned_original_still_requires_character_ip_permission(self) -> None:
        self.manifest["source_origin"] = "commissioned-original"
        self.manifest["origin_type"] = "commissioned"
        self.manifest.pop("site_permission_evidence")
        self.manifest.pop("site_permission_status")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "PASS")

    def test_db_legends_origin_requires_rightsholder_permission(self) -> None:
        self.manifest.pop("rights_holder_permission_evidence")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("rights_holder_permission_evidence" in error for error in report["errors"]))

    def test_db_legends_subdomain_is_also_gated(self) -> None:
        self.manifest["source_origin"] = "jp.dblegends.net/character/730"
        self.manifest.pop("site_permission_evidence")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("site_permission_evidence" in error for error in report["errors"]))

    def test_missing_human_review_attestation_is_blocked(self) -> None:
        self.manifest.pop("human_rights_review")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(report["source_preflight_passed"])
        self.assertFalse(report["production_approved"])
        self.assertTrue(any("human_rights_review" in error for error in report["errors"]))

    def test_human_review_requires_permission_scope_confirmation(self) -> None:
        self.manifest["human_rights_review"]["permission_scope_checked"] = False
        self.write_manifest()
        self.assertFalse(self.gate()["production_approved"])

    def test_human_review_requires_pose_and_license_checks(self) -> None:
        self.manifest["human_rights_review"]["character_identity_and_pose_checked"] = False
        self.write_manifest()
        report = self.gate()
        self.assertFalse(report["production_approved"])
        self.assertTrue(any("character_identity_and_pose_checked" in error for error in report["errors"]))

    def test_missing_public_distribution_scope_is_blocked(self) -> None:
        self.manifest["permitted_operations"].remove("public_repository_distribution")
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("public_repository_distribution" in error for error in report["errors"]))

    def test_automated_source_collection_is_blocked(self) -> None:
        self.manifest["automated_source_collection"] = True
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_ai_processed_source_is_blocked_for_this_pipeline(self) -> None:
        self.manifest["ai_processing"] = "used"
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_wrong_character_is_blocked(self) -> None:
        self.manifest["character_id"] = 554
        self.manifest["dbl_id"] = "DBL61-01U"
        self.write_manifest()
        self.assertEqual(self.gate()["status"], "BLOCKED")

    def test_non_intake_path_is_blocked(self) -> None:
        other = self.root / "assets/characters/not-a-master.png"
        other.parent.mkdir(parents=True, exist_ok=True)
        self.source.replace(other)
        self.manifest["source_file"] = "assets/characters/not-a-master.png"
        self.manifest["source_sha256"] = hashlib.sha256(other.read_bytes()).hexdigest()
        self.write_manifest()
        report = inspect_master(other, self.manifest_path, self.root)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(any("approved Broly master intake paths" in error for error in report["errors"]))

    def test_malformed_manifest_types_do_not_crash(self) -> None:
        self.manifest["origin_type"] = []
        self.manifest["ai_processing"] = []
        self.write_manifest()
        report = self.gate()
        self.assertEqual(report["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
