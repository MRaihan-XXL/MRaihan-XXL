#!/usr/bin/env python3
"""Regression contract tests for the hero SVG, live strip and reduced-motion split."""
from __future__ import annotations

import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from render_hero import live_block  # noqa: E402
from validate_hero_rig import (  # noqa: E402
    hero_contract_errors,
    live_strip_errors,
    offcanvas_parts,
    smil_outside_motion,
)

SVG = "http://www.w3.org/2000/svg"
SNAP = {
    "generated_at": "2026-12-19T01:35:00Z",
    "light": {
        "current_streak": 7,
        "contributions_30d": 440,
        "last_push": {"repo": "all-in-one", "age_days": 0},
    },
}


def write_fixture(tmp: str, text: str) -> Path:
    path = Path(tmp) / "hero.svg"
    path.write_text(text, encoding="utf-8")
    return path


def test_smil_outside_motion_fails() -> None:
    root = ET.fromstring(
        f'<svg xmlns="{SVG}"><g class="hero-static"><animate attributeName="opacity"/></g>'
        f'<g><animateTransform attributeName="transform"/></g></svg>'
    )
    assert len(smil_outside_motion(root)) == 2, smil_outside_motion(root)
    root = ET.fromstring(
        f'<svg xmlns="{SVG}"><g class="hero-motion"><animate attributeName="opacity"/></g></svg>'
    )
    assert smil_outside_motion(root) == []


def test_offcanvas_active_layer_fails() -> None:
    root = ET.fromstring(
        f'<svg xmlns="{SVG}"><image data-part="legs" x="535" y="678" width="236" height="289" '
        f'href="data:image/webp;base64,AA"/></svg>'
    )
    assert offcanvas_parts(root) == ["legs (535.0,678.0,236.0,289.0)"], offcanvas_parts(root)


def test_marked_clipped_layer_is_allowed() -> None:
    root = ET.fromstring(
        f'<svg xmlns="{SVG}"><image data-part="legs" data-clipped="true" x="535" y="678" '
        f'width="236" height="289" href="data:image/webp;base64,AA"/></svg>'
    )
    assert offcanvas_parts(root) == []
    # A layer cropped by the bottom edge still intersects the viewBox and stays active.
    root = ET.fromstring(
        f'<svg xmlns="{SVG}"><image data-part="lower_body" x="569" y="363" width="391" height="370" '
        f'href="data:image/webp;base64,AA"/></svg>'
    )
    assert offcanvas_parts(root) == []


def test_live_strip_mismatch_fails() -> None:
    good = f"<!--LIVE:START-->\n{live_block(SNAP)}\n<!--LIVE:END-->"
    assert live_strip_errors(good, SNAP) == []
    stale = good.replace("30D &#183; 440", "30D &#183; 412")
    errors = live_strip_errors(stale, SNAP)
    assert errors and "412" in errors[0] and "440" in errors[0], errors
    assert live_strip_errors("no markers", SNAP) == ["live strip markers are missing"]


def test_css_string_alone_does_not_pass_contract() -> None:
    fixture = f'''<svg xmlns="{SVG}" viewBox="0 0 1200 560"><style><![CDATA[
@media (prefers-reduced-motion: reduce) {{ .hero-motion {{ display:none !important; }} .hero-static {{ display:inline !important; }} }}
]]></style><g class="hero-static"></g><g><animate attributeName="opacity"/></g></svg>'''
    with tempfile.TemporaryDirectory() as tmp:
        errors = hero_contract_errors(write_fixture(tmp, fixture), snap=None)
    assert any("SMIL" in error for error in errors), errors
    assert any("static reduced-motion fallback" in error for error in errors), errors


def test_style_only_fixture_never_reports_clean() -> None:
    fixture = f'''<svg xmlns="{SVG}"><style>@media (prefers-reduced-motion: reduce) {{ .hero-motion {{ display:none !important; }} }}</style>
<g class="hero-motion"><animate attributeName="opacity"/></g></svg>'''
    with tempfile.TemporaryDirectory() as tmp:
        errors = hero_contract_errors(write_fixture(tmp, fixture), snap=None)
    assert errors, "a minimal fixture must not pass the hero contract"


def main() -> None:
    tests = [value for name, value in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"HERO CONTRACT TESTS: PASS ({len(tests)} tests)")


if __name__ == "__main__":
    main()
