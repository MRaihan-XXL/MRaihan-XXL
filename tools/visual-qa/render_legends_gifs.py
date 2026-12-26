#!/usr/bin/env python3
"""Render the nine Legends cards to animated GIFs with the real browser.

GitHub README <img> tags do not reliably advance SVG CSS animations. The SVGs
stay the source of truth (and the player keeps using the character cutouts);
this tool samples the live SVG animation timeline in headless Chrome and
assembles one looping GIF per unit for README embedding.

Frames are rendered larger than the old 380x450 output so README images stay
sharp. A shared palette keeps colors stable and the file under 2 MiB.

Usage: python tools/visual-qa/render_legends_gifs.py [unit-id ...]
"""
from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
LEGENDS = ROOT / "assets/legends"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"

# unit id -> (svg slug, output gif, viewport w, h, loop ms, frame count)
UNITS = {
    554: ("554-ssgss-vegito", "554-ssgss-vegito.gif", 1152, 648, 6800, 20),
    508: ("508-gogeta", "508-gogeta.gif", 640, 758, 6800, 18),
    495: ("495-lss-broly", "495-lss-broly.gif", 640, 758, 6800, 18),
    735: ("735-ssj3-goku-ssj2-vegeta", "735-ssj3-goku-ssj2-vegeta.gif", 640, 758, 6800, 18),
    680: ("680-ssj-goku", "680-ssj-goku.gif", 640, 758, 6800, 18),
    730: ("730-broly-fury", "730-broly-fury.gif", 640, 758, 6800, 18),
    751: ("751-ssj4-goku-vegeta", "751-ssj4-goku-vegeta.gif", 640, 758, 6800, 18),
    726: ("726-goku-black-rose", "726-goku-black-rose.gif", 640, 758, 6800, 18),
    717: ("717-super-vegito", "717-super-vegito.gif", 640, 758, 6800, 18),
}


def sample_frames(page, svg: Path, width: int, height: int, loop_ms: int, count: int) -> list[Image.Image]:
    """Pause every CSS animation and step the shared timeline at fixed frames."""
    page.set_viewport_size({"width": width, "height": height})
    page.emulate_media(reduced_motion="no-preference")
    page.goto(svg.resolve().as_uri())
    page.wait_for_timeout(250)
    n = page.evaluate("() => document.getAnimations().length")
    if n < 10:
        raise RuntimeError(f"{svg.name}: expected layered animations, found {n}")
    page.evaluate("() => document.getAnimations().forEach(a => a.pause())")
    frames: list[Image.Image] = []
    for i in range(count):
        t = round(loop_ms * i / count)
        page.evaluate("t => document.getAnimations().forEach(a => { a.currentTime = t; })", t)
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        raw = page.screenshot(type="png", omit_background=True)
        frames.append(Image.open(BytesIO(raw)).convert("RGBA"))
    return frames


def make_gif(frames: list[Image.Image], out: Path, loop_ms: int) -> None:
    """Build a shared-palette looping GIF; outer corners use the ink backdrop."""
    width, height = frames[0].size
    picks = frames[:: max(1, len(frames) // 8)]
    montage = Image.new("RGB", (width, height * len(picks)), (8, 10, 15))
    for i, frame in enumerate(picks):
        rgb = Image.new("RGB", frame.size, (8, 10, 15))
        rgb.paste(frame.convert("RGB"), mask=frame.getchannel("A"))
        montage.paste(rgb, (0, i * height))
    colors = 128 if width > 1000 else 96
    palette = montage.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    delay = round(loop_ms / len(frames))
    qframes = []
    for frame in frames:
        alpha = frame.getchannel("A")
        rgb = Image.new("RGB", frame.size, (8, 10, 15))
        rgb.paste(frame.convert("RGB"), mask=alpha)
        qframes.append(rgb.quantize(palette=palette, dither=Image.Dither.NONE))
    qframes[0].save(
        out,
        save_all=True,
        append_images=qframes[1:],
        duration=delay,
        loop=0,
        optimize=True,
        disposal=1,
    )


def main() -> None:
    only = {int(v) for v in sys.argv[1:]} if len(sys.argv) > 1 else set(UNITS)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        page = browser.new_page()
        cdp = page.context.new_cdp_session(page)
        cdp.send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        for cid, (slug, gif, w, h, loop_ms, count) in UNITS.items():
            if cid not in only:
                continue
            svg = LEGENDS / f"{slug}.svg"
            out = LEGENDS / gif
            frames = sample_frames(page, svg, w, h, loop_ms, count)
            make_gif(frames, out, loop_ms)
            changed = sum(1 for a, b in zip(frames, frames[1:]) if a.tobytes() != b.tobytes())
            print(f"{cid}: {gif} {w}x{h} frames={len(frames)} changed_pairs={changed} size={out.stat().st_size / 1024:.0f} KiB")
            if changed < len(frames) // 2:
                raise RuntimeError(f"{cid}: GIF frames do not change enough ({changed})")
        if errors:
            raise RuntimeError(f"page errors: {errors[:3]}")
        browser.close()


if __name__ == "__main__":
    main()
