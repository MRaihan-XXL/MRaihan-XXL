#!/usr/bin/env python3
"""Detect duplicated presentation of the main hero (ID 554) across the profile.

Not just duplicate JSON IDs: this checks every place a character can be shown.

Canonical roster:
  554 main hero (one presentation)  +  508, 495, 735, 680, 730, 751, 726, 717
  Super Vegito (717) is a different unit and stays in the supporting roster.

Checks:
  1. generated/legends-cards.json: hero 554 once, eight unique supporting IDs,
     554 absent from the support list, nine distinct motion profiles.
  2. assets/legends/*.svg: metadata data-roster-id appears once per ID, 554 is
     only in the hero banner, and the hero is not duplicated as a card.
  3. README.md source: the 554 hero GIF/SVG is embedded once, 554 never appears
     in the supporting grid, all eight support GIFs appear once, and 717 is
     present as a separate unit.
  4. README rendered output (HTML from the README markdown via the local
     preview harness and the raw HTML tags): only one 554 image/source.
  5. player/legends.html: the roster array lists 554 once at index 0, the
     supporting grid skips index 0, and no support button points at 554.webp.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO_ID = 554
HERO_SLUG = "554-ssgss-vegito"
SUPPORT = {
    508: "508-gogeta", 495: "495-lss-broly", 735: "735-ssj3-goku-ssj2-vegeta",
    680: "680-ssj-goku", 730: "730-broly-fury", 751: "751-ssj4-goku-vegeta",
    726: "726-goku-black-rose", 717: "717-super-vegito",
}
ALL_IDS = [HERO_ID] + list(SUPPORT)
SVG_NS = "{http://www.w3.org/2000/svg}"


def fail(msg: str) -> None:
    print(f"LEGENDS PRESENTATION: FAIL — {msg}", file=sys.stderr)
    raise SystemExit(1)


def check_manifest() -> None:
    data = json.loads((ROOT / "generated/legends-cards.json").read_text(encoding="utf-8"))
    hero = data["hero"]
    cards = data["cards"]
    if hero.get("roster_id") != HERO_ID or hero.get("role") != "hero":
        fail("manifest hero must be roster id 554")
    ids = [c["id"] for c in cards]
    if len(ids) != 8 or len(set(ids)) != 8 or HERO_ID in ids:
        fail(f"support list must contain exactly eight non-554 unique units: {ids}")
    if set(ids) != set(SUPPORT):
        fail(f"support IDs do not match the canonical eight: {sorted(ids)}")
    profiles = [hero["motion_profile"]] + [c["motion_profile"] for c in cards]
    if len(set(profiles)) != 9:
        fail(f"each unit must have its own motion profile: {profiles}")
    motifs = [hero["aura"]] + [c["aura"] for c in cards]
    if len(set(motifs)) < 6:
        fail(f"aura motifs are too repetitive: {motifs}")
    if "2.5D layered depth stack" not in hero.get("motion_tier", ""):
        fail("manifest must describe the honest layered 2.5D tier")
    if "no skeletal rig" not in hero.get("motion_tier", ""):
        fail("manifest must state that the motion is not a skeletal rig")
    badge = data.get("design_system", {}).get("version", "")
    if not badge.startswith(("editorial-v5", "editorial-v6")):
        fail(f"unexpected design system version: {badge!r}")


def check_svgs() -> None:
    seen: dict[int, list[str]] = {}
    for path in sorted((ROOT / "assets/legends").glob("*.svg")):
        tree = ET.parse(path)
        meta = tree.getroot().find(f"{SVG_NS}metadata")
        if meta is None:
            fail(f"{path.name}: missing metadata")
        rid = int(meta.attrib["data-roster-id"])
        seen.setdefault(rid, []).append(path.name)
        if rid == HERO_ID and path.name != f"{HERO_SLUG}.svg":
            fail(f"hero 554 is presented in a second SVG: {path.name}")
        if rid != HERO_ID and path.name == f"{HERO_SLUG}.svg":
            fail(f"hero file carries a different roster id: {rid}")
        stack = meta.attrib.get("data-depth-stack", "")
        for layer in ("aura-back", "depth-ghost", "accent-rim", "character", "foreground-haze"):
            if layer not in stack:
                fail(f"{path.name}: depth stack missing layer {layer}")
    if seen.get(HERO_ID) != [f"{HERO_SLUG}.svg"]:
        fail(f"hero 554 SVG count must be exactly one: {seen.get(HERO_ID)}")
    for cid, slug in SUPPORT.items():
        if seen.get(cid) != [f"{slug}.svg"]:
            fail(f"{cid}: expected exactly one SVG ({slug}.svg), found {seen.get(cid)}")
    if len(seen) != 9:
        fail(f"expected nine unique roster IDs in SVGs, found {sorted(seen)}")
    hero_text = (ROOT / f"assets/legends/{HERO_SLUG}.svg").read_text(encoding="utf-8")
    if "no skeletal rig" not in hero_text or "parallax illusion" not in hero_text:
        fail("hero SVG must state the honest 2.5D description")
    duo_text = (ROOT / "assets/legends/735-ssj3-goku-ssj2-vegeta.svg").read_text(encoding="utf-8")
    if 'data-layered-parts="735a-goku+735b-vegeta"' not in duo_text:
        fail("735 SVG must record its two separate source layers")
    for part in ("735a-goku", "735b-vegeta"):
        if f'part-{part}' not in duo_text:
            fail(f"735 SVG is missing layered part {part}")


def check_readme() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    hero_gif = f"assets/legends/{HERO_SLUG}.gif"
    hero_svg = f"assets/legends/{HERO_SLUG}.svg"
    if text.count(f'<img src="{hero_gif}"') != 1:
        fail("README must embed the 554 hero GIF exactly once")
    if text.count(f'href="{hero_svg}"') != 1:
        fail("README must link the 554 hero SVG exactly once")
    # 554 must never be presented as a supporting card.
    supports = re.findall(r'href="(assets/legends/[^"]+)"', text)
    card_refs = [r for r in supports if r != hero_svg]
    if len(card_refs) != 8 or len(set(card_refs)) != 8:
        fail(f"README supporting links must be eight unique cards: {card_refs}")
    for ref in card_refs:
        if HERO_SLUG in ref:
            fail(f"hero 554 duplicated in supporting link: {ref}")
    for cid, slug in SUPPORT.items():
        if f'href="assets/legends/{slug}.svg"' not in text:
            fail(f"{cid}: missing supporting card link in README")
        if text.count(f'<img src="assets/legends/{slug}.gif"') != 1:
            fail(f"{cid}: supporting GIF must appear exactly once")
    if f'<img src="assets/legends/{HERO_SLUG}.gif"' not in text:
        fail("hero GIF missing from README")
    # The legacy profile cover also showed SSB Vegito; that duplicated 554 on
    # the rendered profile. It must stay out of the README.
    for legacy in ("assets/cover-editorial.svg", "assets/cover-animated.gif"):
        if legacy in text:
            fail(f"README embeds legacy SSB Vegito cover {legacy}; 554 must appear once")
    # No play-button style control in the roster section.
    if "▶" in text:
        fail("README contains a play glyph (▶); README GIFs must autoplay without a button")
    if "<video" in text.lower():
        fail("README must not embed a video element in the roster section")
    # Only the hero mentions 554 by ID in the roster block.
    roster = text.split("## Legends Roster", 1)[1].split("## Developer Status", 1)[0]
    mentions = [m for m in re.findall(r"554", roster)]
    if len(mentions) < 1:
        fail("hero ID 554 missing from the roster section")
    if roster.count(f"{HERO_SLUG}.gif") != 1:
        fail("hero GIF must appear once in the roster section")
    if roster.count(f"{HERO_SLUG}.svg") != 1:
        fail("hero SVG link must appear once in the roster section")


def check_readme_rendered() -> None:
    """Check the rendered HTML shape: the local harness mirrors README output."""
    harness = (ROOT / "tools/visual-qa/legends-roster-harness.html").read_text(encoding="utf-8")
    hero_gif = f"assets/legends/{HERO_SLUG}.gif"
    if harness.count(hero_gif) != 1:
        fail("rendered harness must show the 554 hero exactly once")
    imgs = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', harness)
    local = [i for i in imgs if i.startswith("../../assets/legends/")]
    if len(local) != 9 or len(set(local)) != 9:
        fail(f"rendered roster must show nine unique images: {local}")
    if sum(1 for i in local if HERO_SLUG in i) != 1:
        fail("rendered roster duplicates the 554 hero image")
    for cid, slug in SUPPORT.items():
        if sum(1 for i in local if slug in i) != 1:
            fail(f"rendered roster must show {cid} exactly once")


def check_player() -> None:
    html = (ROOT / "player/legends.html").read_text(encoding="utf-8")
    roster = html.split("var ROSTER = [", 1)[1].split("];", 1)[0]
    ids = [int(m) for m in re.findall(r"\{id:(\d+),", roster)]
    if ids != ALL_IDS:
        fail(f"player roster must list the hero once at index 0 then the eight supports: {ids}")
    if ids.count(HERO_ID) != 1:
        fail("player roster presents 554 more than once")
    if "if (i === 0) return;" not in html:
        fail("player supporting grid must skip the hero (index 0)")
    if 'src="../assets/legends/characters/554.webp"' not in html:
        fail("player default character must be 554.webp")
    # Any hard-coded support thumbnail for 554 would duplicate the hero.
    thumbs = re.findall(r'legends/characters/(\d+)\.webp', html)
    if thumbs.count(str(HERO_ID)) != 2:
        # default stage img + default ghost img, both for the single hero stage
        fail(f"player must reference 554.webp only for the single hero stage: {thumbs}")
    # Player must not autoplay sound (no audio/video), and must respect reduced motion.
    if "<video" in html.lower() or "<audio" in html.lower():
        fail("player must not embed audio/video autoplay")
    if "prefers-reduced-motion" not in html:
        fail("player must respect prefers-reduced-motion")


def main() -> None:
    check_manifest()
    check_svgs()
    check_readme()
    check_readme_rendered()
    check_player()
    print("LEGENDS PRESENTATION: PASS — hero 554 appears once as the main hero; eight unique supporting")
    print("units include Super Vegito (717); no duplicate 554 in README, SVGs, harness or player; no play button.")


if __name__ == "__main__":
    main()
