#!/usr/bin/env python3
"""Structural and asset QA for the generated Legends Showcase."""
from __future__ import annotations

import argparse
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-full-rigs", action="store_true", help="fail unless all eight support cards have validated part rigs")
    args = parser.parse_args()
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
        image_bytes = goku_art.read_bytes()
    except OSError as exc:
        fail(f"could not read DBL85-01U cutout: {exc}")
    if len(image_bytes) < 5000 or image_bytes[:4] != b"RIFF" or image_bytes[8:12] != b"WEBP":
        fail("DBL85-01U artwork is not a valid WebP file")
    has_alpha = False
    offset = 12
    while offset + 8 <= len(image_bytes):
        chunk = image_bytes[offset:offset + 4]
        chunk_size = int.from_bytes(image_bytes[offset + 4:offset + 8], "little")
        payload = image_bytes[offset + 8:offset + 8 + chunk_size]
        if chunk == b"ALPH":
            has_alpha = True
        elif chunk == b"VP8X" and payload and (payload[0] & 0x10):
            has_alpha = True
        elif chunk == b"VP8L" and len(payload) >= 5 and (payload[4] & 0x10):
            has_alpha = True
        offset += 8 + chunk_size + (chunk_size & 1)
    if not has_alpha:
        fail("DBL85-01U WebP does not declare a transparent alpha channel")

    aura_files = []
    for character in expected:
        aura_path = ROOT / "assets" / "characters" / f'aura_{character["id"]}.webp'
        if not aura_path.is_file():
            fail(f"missing color-graded aura texture: {aura_path}")
        aura_bytes = aura_path.read_bytes()
        if len(aura_bytes) < 1000 or aura_bytes[:4] != b"RIFF" or aura_bytes[8:12] != b"WEBP":
            fail(f"invalid aura WebP: {aura_path}")
        if b"ALPH" not in aura_bytes and b"VP8X" not in aura_bytes:
            fail(f"aura WebP has no declared alpha channel: {aura_path}")
        aura_files.append(aura_path)

    cards = root.findall(".//*[@data-character]")
    if len(cards) != 8:
        fail(f"expected eight rendered cards, found {len(cards)}")
    rendered_ids = [node.attrib.get("data-character") for node in cards]
    expected_ids = [str(c["id"]) for c in expected]
    if rendered_ids != expected_ids:
        fail(f"card order/IDs mismatch: {rendered_ids} != {expected_ids}")
    if len(set(rendered_ids)) != 8:
        fail("duplicate character IDs detected")

    rig_status = root.find('.//svg:metadata[@id="rig-status"]', NS)
    if rig_status is None:
        fail("rig-status metadata is missing; the validator cannot distinguish part rigs from whole-image fallback")
    try:
        declared_rigged = int(rig_status.attrib.get("data-rigged-count", "-1"))
        declared_supports = int(rig_status.attrib.get("data-support-count", "-1"))
    except ValueError:
        fail("rig-status counts must be integers")
    actual_rigged = sum(
        any("rigged-character" in node.attrib.get("class", "").split() for node in card.iter())
        for card in cards
    )
    if declared_supports != len(cards) or declared_rigged != actual_rigged:
        fail(
            "rig-status metadata does not match rendered cards: "
            f"declared {declared_rigged}/{declared_supports}, actual {actual_rigged}/{len(cards)}"
        )
    if args.require_full_rigs and actual_rigged != len(cards):
        fail(f"strict rig gate requires 8/8 articulated characters; found {actual_rigged}/8")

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
        if "energy-current" not in classes or "lightning" not in classes or "body-breathe" not in classes:
            fail(f'{character["id"]}: energy choreography missing')
        if len(card.findall(".//svg:animateTransform", NS)) < 2:
            fail(f'{character["id"]}: autoplay character motion must use SMIL transforms')

    popouts = root.findall(".//*[@data-popout]")
    if len(popouts) != 8:
        fail(f"expected eight foreground pop-out layers, found {len(popouts)}")
    fx_nodes = root.findall(".//*[@data-original-energy]")
    fx_ids = [node.attrib.get("data-original-energy") for node in fx_nodes]
    if fx_ids != expected_ids:
        fail(f"original animated energy IDs do not match roster order: {fx_ids}")
    for node, character in zip(fx_nodes, expected):
        vector_paths = node.findall(".//svg:path", NS)
        if len(vector_paths) < 10:
            fail(f'{character["id"]}: original energy choreography is too sparse ({len(vector_paths)} vector paths)')
    aura_nodes = root.findall('.//svg:image[@class="db-aura"]', NS)
    aura_character_ids = [node.attrib.get("data-aura-character") for node in aura_nodes]
    if aura_character_ids != expected_ids:
        fail(f"per-character aura IDs do not match roster order: {aura_character_ids}")
    aura_payloads = [node.attrib.get("href", "") for node in aura_nodes]
    if len(aura_payloads) != 8 or len(set(aura_payloads)) != 8:
        fail("each character must embed a distinct, character-specific aura plate")

    images = root.findall(".//svg:image", NS)
    if len(images) < 16 or raw.count("data:image/webp;base64,") < 16:
        fail("showcase must embed direct character cutouts and character-specific aura textures")
    if 'href="#art-' in raw:
        fail("character cutouts must use direct image nodes for renderer compatibility")
    for node in images:
        href = node.attrib.get("href", "")
        if href.startswith(("http://", "https://")):
            fail("external image URL found; character art must be bundled")
        if not href.startswith("data:image/"):
            fail("character image is not embedded as a data URI")

    style = "\n".join(node.text or "" for node in root.findall(".//svg:style", NS))
    if "prefers-reduced-motion:reduce" not in style:
        fail("reduced-motion accessibility fallback is missing")
    if ".fx-motion{display:none!important}" in style:
        fail("reduced-motion fallback must not hide all animated aura layers")
    if ".fx-static{display:inline!important;opacity:1!important}" not in style:
        fail("static aura fallback must remain fully visible")
    if ".motion-layer{display:inline!important" not in style:
        fail("reduced-motion mode must preserve character artwork")
    for required in ("aura-core", "character-hover", "depth-layer", "energy-current", "shockwave", "fx-motion", "fx-static", "animation:characterHover", "animation-name:characterPopout"):
        if required not in style:
            fail(f"expected animation class {required!r} is missing")

    print("SHOWCASE QA: PASS")
    print("  cards: 8 (4 ULTRA + 4 LEGEND)")
    print(f"  bundled images: {len(images)}")
    print(f"  articulated character rigs: {actual_rigged}/8")
    print(f"  whole-cutout fallback cards: {len(cards)-actual_rigged}/8")
    print(f"  distinct silhouette-derived base plates: {len(aura_payloads)}")
    print(f"  original vector energy groups: {len(fx_nodes)}")
    print(f"  foreground pop-out layers: {len(popouts)}")
    print(f"  SVG size: {size / 1024:.1f} KiB")
    print("  checks: XML, unique IDs, DBL metadata, bundled art, motion, reduced-motion")

if __name__ == "__main__":
    main()
