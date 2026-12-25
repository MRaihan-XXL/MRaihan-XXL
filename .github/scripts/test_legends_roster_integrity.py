#!/usr/bin/env python3
"""Integrity gate for the nine-character Legends roster.

Checks canonical data (nine unique IDs, one hero, eight supporting), the
generated card SVGs (metadata, embedded WebP, animation config), cutout
transparency, README references and the interactive player (no duplicated
hero entry, controls present, no stale framed-card copy).
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERO_ID = 554
ALL_IDS = [554, 508, 495, 735, 680, 730, 751, 726, 717]
SVG_NS = "{http://www.w3.org/2000/svg}"
SUPPORT_SLUGS = {
    508: "508-gogeta", 495: "495-lss-broly", 735: "735-ssj3-goku-ssj2-vegeta",
    680: "680-ssj-goku", 730: "730-broly-fury", 751: "751-ssj4-goku-vegeta",
    726: "726-goku-black-rose", 717: "717-super-vegito",
}


def check_data() -> None:
    data = json.loads((ROOT / "data/legends-roster-v2.json").read_text(encoding="utf-8"))
    chars = data["characters"]
    ids = [c["id"] for c in chars]
    assert len(chars) == 9 and len(set(ids)) == 9, "roster must hold nine unique IDs"
    assert set(ids) == set(ALL_IDS), f"unexpected roster IDs: {sorted(ids)}"
    heroes = [c for c in chars if c["role"] == "hero"]
    assert [c["id"] for c in heroes] == [HERO_ID], "exactly one hero, ID 554"
    support = [c for c in chars if c["role"] == "support"]
    assert len(support) == 8 and HERO_ID not in [c["id"] for c in support], "support excludes the hero"
    for c in chars:
        assert c["page"] == f"https://dblegends.net/character/{c['id']}"
        audit = c["asset_audit"]
        assert audit["source_kind"] in ("transparent_cutout", "dual_transparent_cutout"), f"{c['id']}: expected verified cutout"
        assert audit["alpha_channel_available"] is True
        assert audit["mask_quality_status"] in ("verified_alpha", "visual_review_passed")
        asset = ROOT / c["public_asset"]["path"]
        raw = asset.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == c["public_asset"]["sha256"], f"{c['id']}: hash mismatch"
    manifest = json.loads((ROOT / "generated/legends-cards.json").read_text(encoding="utf-8"))
    assert manifest["hero"]["roster_id"] == HERO_ID
    cards = manifest["cards"]
    assert len(cards) == 8 and len({c["id"] for c in cards}) == 8
    assert HERO_ID not in {c["id"] for c in cards}, "hero must not be duplicated as a support card"
    assert {c["id"] for c in cards} == set(SUPPORT_SLUGS), "support manifest IDs mismatch"


def check_assets() -> None:
    for cid in ALL_IDS:
        path = ROOT / f"assets/legends/characters/{cid}.webp"
        raw = path.read_bytes()
        assert raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f"{cid}: not WebP"
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        hist = im.getchannel("A").histogram()
        total = im.width * im.height
        assert hist[0] / total > 0.15, f"{cid}: asset is not transparent"
        assert hist[255] / total > 0.05, f"{cid}: asset lacks an opaque character"
        if cid in (730, 751, 726):
            # segmented cutouts must be mostly transparent, not a full poster
            assert hist[0] / total > 0.30, f"{cid}: segmented cutout still looks like a full card"
            assert (im.width, im.height) != (360, 720), f"{cid}: stale card-art dimensions"


def check_svgs() -> None:
    seen = {}
    for cid in ALL_IDS:
        slug = SUPPORT_SLUGS.get(cid, "554-ssgss-vegito")
        path = ROOT / f"assets/legends/{slug}.svg"
        assert path.is_file(), f"missing SVG {path.name}"
        text = path.read_text(encoding="utf-8")
        tree = ET.fromstring(text)
        meta = tree.find(f"{SVG_NS}metadata")
        assert meta is not None, f"{path.name}: missing metadata"
        rid = int(meta.attrib["data-roster-id"])
        assert rid == cid, f"{path.name}: roster id mismatch"
        seen.setdefault(rid, []).append(path.name)
        assert meta.attrib.get("data-asset") == f"assets/legends/characters/{cid}.webp"
        raw = (ROOT / f"assets/legends/characters/{cid}.webp").read_bytes()
        assert f"data:image/webp;base64,{base64.b64encode(raw).decode('ascii')}" in text, f"{cid}: stale embedded artwork"
        assert f"https://dblegends.net/character/{cid}" in text, f"{cid}: source URL missing"
        # editorial v5 animation system: layered depth stack, aura motion, float, reduced motion
        for token in ("@keyframes", "lgsPulse", "lgsRim", "lgsGhost", "lgsFloatChar",
                      "lgsPlume", "lgsArc", "lgsMote", "prefers-reduced-motion",
                      'class="lgs-char"'):
            assert token in text, f"{cid}: animation token missing: {token}"
        for cls in ('class="lgs-rim"', 'class="lgs-ghost"', 'class="lgs-plume"', 'class="lgs-mote"'):
            assert cls in text, f"{cid}: layered depth element missing: {cls}"
        assert "data-depth-stack=" in text and "data-motion-profile=" in text, f"{cid}: depth/motion metadata missing"
        assert "no skeletal rig" in text, f"{cid}: SVG must honestly state it is not a skeletal rig"
        assert "parallax illusion" in text, f"{cid}: SVG must describe the 2.5D effect as a parallax illusion"
        if cid == 735:
            assert 'data-layered-parts="735a-goku+735b-vegeta"' in text, "735: missing two-layer declaration"
            assert text.count("lgs-duo-") >= 2, "735: both fighters need independent motion layers"
        else:
            assert "data-layered-parts" not in text, f"{cid}: only 735 has split source layers"
    assert "@keyframes lgsSpin" not in (ROOT / "assets/legends/554-ssgss-vegito.svg").read_text(encoding="utf-8")
    assert len(seen[HERO_ID]) == 1, "hero SVG duplicated across files"
    for rid in ALL_IDS:
        assert len(seen.get(rid, [])) == 1, f"{rid}: expected exactly one card SVG"


def check_readme_gifs() -> None:
    """README embeds animated GIFs; each one must really animate and loop."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    slugs = ["554-ssgss-vegito"] + [SUPPORT_SLUGS[cid] for cid in ALL_IDS if cid != HERO_ID]
    for slug in slugs:
        gif_ref = f"assets/legends/{slug}.gif"
        assert f'<img src="{gif_ref}"' in text, f"README must embed {gif_ref}"
        path = ROOT / gif_ref
        assert path.is_file(), f"missing GIF {gif_ref}"
        assert path.stat().st_size < 2 * 1024 * 1024, f"{gif_ref} is too heavy for README"
        with Image.open(path) as gif:
            assert gif.format == "GIF", f"{gif_ref} is not a GIF"
            assert getattr(gif, "n_frames", 1) >= 8, f"{gif_ref} has too few frames"
            assert gif.info.get("loop") == 0, f"{gif_ref} must loop forever"
            frames = []
            for i in range(0, gif.n_frames, max(1, gif.n_frames // 8)):
                gif.seek(i)
                frames.append(gif.convert("RGB").tobytes())
            assert len(set(frames)) == len(frames), f"{gif_ref} frames are not distinct"


def check_readme() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    # dual rendering: anchor links to the animated SVG, image shows the rendered GIF
    hero_slug = "554-ssgss-vegito"
    assert text.count(f'href="assets/legends/{hero_slug}.svg"') == 1, "README must link the 554 hero SVG once"
    for cid, slug in SUPPORT_SLUGS.items():
        assert text.count(f'href="assets/legends/{slug}.svg"') == 1, f"README must link {slug}.svg once"
        assert text.count(f'<img src="assets/legends/{slug}.gif"') == 1, f"README must embed {slug}.gif once"
    assert text.count(f'<img src="assets/legends/{hero_slug}.gif"') == 1, "README must embed the 554 hero GIF once"
    check_readme_gifs()
    assert "no transparent master" not in text, "README still claims 730/751/726 have no cutout"
    for match in re.findall(r'\]\(([^)#][^)]*)\)', text):
        if match.startswith(("http://", "https://", "mailto:")):
            continue
        target = match.split("#", 1)[0].split("?", 1)[0]
        if not target:
            continue
        if target.startswith("assets/") or target.startswith("docs/") or target.startswith("data/"):
            assert (ROOT / target).exists(), f"README link target missing: {target}"
    for img in re.findall(r'<img src="([^"]+)"', text):
        if img.startswith(("http://", "https://")):
            continue
        assert (ROOT / img.split("?")[0]).exists(), f"README image missing: {img}"


def check_player() -> None:
    html = (ROOT / "player/legends.html").read_text(encoding="utf-8")
    ids = [int(m) for m in re.findall(r"\{id:(\d+),", html.split("var ROSTER = [", 1)[1].split("];", 1)[0])]
    assert ids == ALL_IDS and len(set(ids)) == 9, f"player roster IDs mismatch: {ids}"
    assert "if (i === 0) return;" in html, "support grid must skip the hero (no duplicate hero card)"
    assert "heroBtn" in html and 'id="heroBtn"' in html, "missing main hero button"
    assert 'id="ghost"' in html and 'class="ghost"' in html, "missing depth ghost layer in player"
    assert "Open the interactive Legends Breakframe Player" not in html, "stale portal-era player copy"
    assert 'src="../assets/legends/characters/554.webp"' in html, "hero default image mismatch"
    assert '"../assets/legends/characters/" + c.id + ".webp"' in html
    for cid in ALL_IDS:
        assert (ROOT / f"assets/legends/characters/{cid}.webp").is_file()
    for stale in ("no transparent master", "Official card artwork (no transparent master)",
                  "Tier C", "in a framed portal", "portal-corner", "portal-inner"):
        assert stale not in html, f"player still contains stale copy: {stale}"
    for control in ('id="motionBtn"', 'id="auraBtn"', 'id="intensity"', 'id="speed"',
                    'aria-live="polite"', 'prefers-reduced-motion', 'class="layer hero-wrap"'):
        assert control in html, f"player missing control/marking: {control}"


def main() -> None:
    check_data()
    check_assets()
    check_svgs()
    check_readme()
    check_player()
    print("LEGENDS ROSTER INTEGRITY: PASS — 9 unique IDs, 1 hero, 8 supports, no duplicated hero,"
          " verified cutouts, animated SVGs, README links and player controls.")


if __name__ == "__main__":
    main()
