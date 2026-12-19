#!/usr/bin/env python3
"""Validate the registered Vegito layers and the hero reduced-motion contract."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARTS = ROOT / "assets" / "characters" / "parts"
LAYOUT = json.loads((PARTS / "parts_layout.json").read_text(encoding="utf-8"))
SOURCE = ROOT / "assets" / "characters" / "cut_554.webp"
COVER = ROOT / "assets" / "cover-editorial.svg"
VIEWBOX = (0.0, 0.0, 1200.0, 560.0)
Z_ORDER = ("legs", "lower_body", "torso", "arm_left", "arm_hands", "hair_head")
MOTION_TAGS = {"animate", "animateTransform", "animateMotion", "set"}
_REPO_SNAPSHOT = object()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _classes(node: ET.Element) -> set[str]:
    return set((node.get("class") or "").split())


def _parents(root: ET.Element) -> dict[ET.Element, ET.Element]:
    return {child: parent for parent in root.iter() for child in parent}


def smil_outside_motion(root: ET.Element) -> list[str]:
    """Return SMIL nodes that are not inside a .hero-motion container."""
    parents = _parents(root)
    leaks = []
    for node in root.iter():
        if _local(node.tag) not in MOTION_TAGS:
            continue
        current = node
        contained = False
        while current is not None:
            if "hero-motion" in _classes(current):
                contained = True
                break
            current = parents.get(current)
        if not contained:
            leaks.append(_local(node.tag))
    return leaks


def offcanvas_parts(root: ET.Element) -> list[str]:
    """Return rendered data-part images that miss the viewBox without a clipped mark."""
    bad = []
    vx, vy, vw, vh = VIEWBOX
    for node in root.iter():
        if _local(node.tag) != "image":
            continue
        part = node.get("data-part")
        if not part or (node.get("data-clipped") or "").lower() == "true":
            continue
        try:
            x = float(node.get("x"))
            y = float(node.get("y"))
            w = float(node.get("width"))
            h = float(node.get("height"))
        except (TypeError, ValueError):
            bad.append(f"{part} (missing geometry)")
            continue
        if x + w <= vx or x >= vx + vw or y + h <= vy or y >= vy + vh:
            bad.append(f"{part} ({x:.1f},{y:.1f},{w:.1f},{h:.1f})")
    return bad


def _reduce_blocks(raw: str) -> list[str]:
    blocks = []
    for match in re.finditer(r"@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)", raw):
        start = raw.find("{", match.end())
        if start == -1:
            continue
        depth = 0
        for index in range(start, len(raw)):
            char = raw[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    blocks.append(raw[start + 1:index])
                    break
    return blocks


def hero_reduce_css(raw: str) -> str:
    return next((block for block in _reduce_blocks(raw) if ".hero-motion" in block), "")


def live_strip_errors(raw: str, snap: dict | None) -> list[str]:
    if snap is None:
        return []
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from render_hero import PATTERN, live_block

    match = PATTERN.search(raw)
    if not match:
        return ["live strip markers are missing"]
    embedded = re.sub(r"\s+", " ", match.group(0)).strip()
    block = live_block(snap)
    expected = re.sub(r"\s+", " ", f"<!--LIVE:START-->\n{block}\n<!--LIVE:END-->").strip()
    if embedded == expected:
        return []
    found = re.search(r"30D &#183; ([^<]+)", embedded)
    wanted = re.search(r"30D &#183; ([^<]+)", block)
    return [
        "live strip does not match generated/snapshot.json"
        f" (found 30D={found.group(1) if found else '?'}, expected {wanted.group(1) if wanted else '?'})"
    ]


def hero_contract_errors(cover_path: Path | None = None, snap=_REPO_SNAPSHOT) -> list[str]:
    path = Path(cover_path) if cover_path else COVER
    errors: list[str] = []
    try:
        raw = path.read_text(encoding="utf-8")
        root = ET.fromstring(raw)
    except (OSError, ET.ParseError) as exc:
        return [f"hero SVG is not readable XML: {exc}"]

    if 'id="heroPopout"' not in raw:
        errors.append("missing foreground pop-out clip")
    else:
        popout_path = re.search(r'<clipPath id="heroPopout"><path d="([^"]+)"', raw)
        if not popout_path:
            errors.append("foreground mask path is missing")
        elif "L930,450" in popout_path.group(1) or "H650" in popout_path.group(1):
            errors.append("pop-out mask still uses the oversized polygon that exposes lower-body/leg pixels")
    if "hero-body-idle" not in raw or "@keyframes heroBodyIdle" not in raw:
        errors.append("missing coordinated body idle motion")
    if "hero-popout-shadow" not in raw:
        errors.append("missing separated foreground depth shadow")
    if 'data-original-energy="VEGITO"' not in raw:
        errors.append("missing original procedural energy choreography")
    if "veg_aura.webp" in raw or "scene5_oura_01" in raw:
        errors.append("must not embed extracted third-party aura animation assets")
    if "hardshadow" in raw:
        errors.append("must not use the blur-inducing hardshadow filter")

    if 'class="hero-static"' not in raw or 'class="hero-motion"' not in raw:
        errors.append("missing reduced-motion static fallback or animated layers")
    static_groups = [node for node in root.iter() if "hero-static" in _classes(node)]
    static_images = [
        node for group in static_groups for node in group.iter()
        if _local(node.tag) == "image"
        and (node.get("href") or node.get("{http://www.w3.org/1999/xlink}href") or "").startswith("data:image/")
    ]
    if not static_images:
        errors.append("static reduced-motion fallback has no embedded character image")

    reduce_css = hero_reduce_css(raw)
    if not reduce_css:
        errors.append("missing prefers-reduced-motion block for hero layers")
    else:
        if not re.search(r"\.hero-motion\s*\{[^}]*display\s*:\s*none", reduce_css):
            errors.append("reduced-motion block does not disable .hero-motion")
        if not re.search(r"\.hero-static\s*\{[^}]*display\s*:\s*inline", reduce_css):
            errors.append("reduced-motion block does not show .hero-static")
        if re.search(r"\.fx-motion\s*\{[^}]*display\s*:\s*inline", reduce_css):
            errors.append("reduced-motion block must not force .fx-motion visible")

    leaks = smil_outside_motion(root)
    if leaks:
        errors.append(
            f"{len(leaks)} SMIL animation(s) escape the reduced-motion container: {sorted(set(leaks))}"
        )
    outside = offcanvas_parts(root)
    if outside:
        errors.append(f"active layer(s) fully outside the viewBox without a data-clipped mark: {outside}")

    part_nodes = [
        node for node in root.iter() if _local(node.tag) == "image" and node.get("data-part")
    ]
    if len(part_nodes) < 18:
        errors.append(
            f"must render direct registered part images in all depth passes; found {len(part_nodes)}"
        )
    if raw.count("<animateTransform") < 18:
        errors.append("does not contain enough independently animated body-part layers")

    if snap is _REPO_SNAPSHOT:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        from analytics import snapshot as snapshot_module
        snap = snapshot_module.load()
    errors.extend(live_strip_errors(raw, snap if isinstance(snap, dict) else None))
    return errors


def main() -> None:
    errors = hero_contract_errors()
    original = Image.open(SOURCE).convert("RGBA")
    reconstructed = Image.new("RGBA", original.size, (0, 0, 0, 0))
    if original.size != (629, 1353):
        raise SystemExit(f"Unexpected source geometry: {original.size}; expected 629x1353")
    for name in Z_ORDER:
        left, top, right, bottom = LAYOUT[name]["bbox"]
        layer = Image.open(PARTS / f"veg_{name}.webp").convert("RGBA")
        expected_size = (right - left, bottom - top)
        if layer.size != expected_size:
            raise SystemExit(f"{name}: part geometry {layer.size} != declared {expected_size}")
        if layer.getchannel("A").getextrema()[0] == 255:
            raise SystemExit(f"{name}: layer lost transparent alpha")
        reconstructed.alpha_composite(layer, (left, top))
    visible = ImageChops.lighter(original.getchannel("A"), reconstructed.getchannel("A"))
    visible_fraction = ImageStat.Stat(visible).mean[0] / 255.0
    rgb_diff = ImageChops.difference(original.convert("RGB"), reconstructed.convert("RGB"))
    weighted_rgb_diff = ImageChops.multiply(rgb_diff, visible.convert("RGB"))
    rgb_mean = (sum(ImageStat.Stat(weighted_rgb_diff).mean) / 3 / max(visible_fraction, 1e-6))
    alpha_mean = ImageStat.Stat(ImageChops.difference(
        original.getchannel("A"), reconstructed.getchannel("A")
    )).mean[0]

    print("VEGITO RIG RECONSTRUCTION")
    print(f"  source size: {original.width}x{original.height}")
    print(f"  layers: {len(Z_ORDER)} (source partition; legs sits outside the hero crop and is not rendered)")
    print(f"  mean RGB reconstruction error: {rgb_mean:.2f}/255")
    print(f"  mean alpha reconstruction error: {alpha_mean:.2f}/255")
    if rgb_mean > 14 or alpha_mean > 8:
        raise SystemExit("Vegito layers do not reconstruct the source cleanly; repair seams before animation.")
    if errors:
        for error in errors:
            print(f"  contract error: {error}", file=sys.stderr)
        raise SystemExit("VEGITO RIG QA: FAIL — hero contract violations")
    print("  hero pop-out: present")
    print("  original SVG energy: present; no extracted aura sprite embedded")
    print("  foreground depth shadow: present")
    print("  SMIL containment: every SMIL node sits inside a .hero-motion container")
    print("  reduced-motion fallback: static twin layers present and CSS block disables .hero-motion")
    print("  active layer geometry: every rendered data-part image intersects the viewBox")
    print("  live strip: matches generated/snapshot.json when a snapshot is available")
    print("VEGITO RIG QA: PASS")


if __name__ == "__main__":
    main()
