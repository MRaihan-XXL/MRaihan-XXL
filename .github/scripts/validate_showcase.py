#!/usr/bin/env python3
"""Structural and asset QA for the generated Legends Showcase."""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG = ROOT / "generated" / "character-showcase.svg"
DATA = ROOT / "data" / "characters.json"
NS = {"svg": "http://www.w3.org/2000/svg"}

def fail(message: str) -> None:
    print(f"SHOWCASE QA: FAIL — {message}", file=sys.stderr)
    raise SystemExit(1)

def main() -> None:
    if not SVG.is_file():
        fail("generated SVG is missing")
    raw = SVG.read_text(encoding="utf-8")
    size = len(raw.encode("utf-8"))
    if size > 7 * 1024 * 1024:
        fail(f"SVG exceeds 7 MiB ({size / 1024 / 1024:.2f} MiB)")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        fail(f"SVG is not well-formed XML: {exc}")

    data = json.loads(DATA.read_text(encoding="utf-8"))
    expected = [c for c in data["characters"] if c["role"] == "support"]
    if len(expected) != 8:
        fail(f"metadata must contain exactly eight support units, found {len(expected)}")
    if any(c["id"] == 656 for c in expected):
        fail("Beast Gohan (656) must not remain in the supporting roster")
    goku = next((c for c in expected if c["id"] == 680), None)
    if not goku or goku["code"] != "DBL85-01U" or goku["rarity"] != "ULTRA":
        fail("Super Saiyan Goku DBL85-01U must replace Beast Gohan as an ULTRA")
    goku_art = ROOT / goku["art"]
    if not goku_art.is_file():
        fail(f"DBL85-01U cutout is missing: {goku_art}")
    try:
        import cv2
        goku_image = cv2.imdecode(
            __import__("numpy").frombuffer(goku_art.read_bytes(), dtype=__import__("numpy").uint8),
            cv2.IMREAD_UNCHANGED,
        )
    except Exception as exc:
        fail(f"could not decode DBL85-01U cutout: {exc}")
    if goku_image is None or goku_image.ndim != 3 or goku_image.shape[2] != 4:
        fail("DBL85-01U artwork must be a transparent RGBA/WebP cutout")
    if int(goku_image[:, :, 3].min()) == 255:
        fail("DBL85-01U artwork has no transparent pixels")

    cards = root.findall(".//*[@data-character]")
    if len(cards) != 8:
        fail(f"expected eight rendered cards, found {len(cards)}")
    rendered_ids = [node.attrib.get("data-character") for node in cards]
    expected_ids = [str(c["id"]) for c in expected]
    if rendered_ids != expected_ids:
        fail(f"card order/IDs mismatch: {rendered_ids} != {expected_ids}")
    if len(set(rendered_ids)) != 8:
        fail("duplicate character IDs detected")

    ids = [node.attrib["id"] for node in root.findall(".//*[@id]")]
    if len(ids) != len(set(ids)):
        fail("duplicate SVG IDs detected")

    for card, character in zip(cards, expected):
        text = " ".join(card.itertext())
        if character["code"] not in text:
            fail(f'{character["id"]}: DBL code missing from rendered card')
        classes = " ".join(node.attrib.get("class", "") for node in card.iter())
        if not any(token in classes for token in ("character-hover", "rigged-character")):
            fail(f'{character["id"]}: character motion layer missing')
        if "energy-current" not in classes or "lightning" not in classes:
            fail(f'{character["id"]}: energy choreography missing')

    images = root.findall(".//svg:image", NS)
    if not images:
        fail("no character artwork images found")
    for node in images:
        href = node.attrib.get("href", "")
        if href.startswith(("http://", "https://")):
            fail("external image URL found; character art must be bundled")
        if not href.startswith("data:image/"):
            fail("character image is not embedded as a data URI")

    style = "\n".join(node.text or "" for node in root.findall(".//svg:style", NS))
    if "prefers-reduced-motion:reduce" not in style:
        fail("reduced-motion accessibility fallback is missing")
    for required in ("aura-core", "character-hover", "depth-layer", "energy-current", "shockwave"):
        if required not in style:
            fail(f"expected animation class {required!r} is missing")

    print("SHOWCASE QA: PASS")
    print("  cards: 8 (4 ULTRA + 4 LEGEND)")
    print(f"  bundled images: {len(images)}")
    print(f"  SVG size: {size / 1024:.1f} KiB")
    print("  checks: XML, unique IDs, DBL metadata, bundled art, motion, reduced-motion")

if __name__ == "__main__":
    main()
