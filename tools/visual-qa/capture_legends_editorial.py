#!/usr/bin/env python3
"""Browser QA for the editorial-v5 Legends visuals (local evidence capture).

Uses headless Chrome through Playwright. Writes screenshots and a checks JSON to
docs/visual/roster-editorial-2026-12-26/. Not part of CI (CI has no Chrome);
run it locally before accepting a visual change:

    python tools/visual-qa/capture_legends_editorial.py
"""
from __future__ import annotations

import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/visual/roster-editorial-2026-12-26"
FRAMES = OUT / "frames"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
HERO = "554-ssgss-vegito"
SLUGS = [
    "554-ssgss-vegito", "508-gogeta", "495-lss-broly", "735-ssj3-goku-ssj2-vegeta",
    "680-ssj-goku", "730-broly-fury", "751-ssj4-goku-vegeta", "726-goku-black-rose",
    "717-super-vegito",
]
TIMES = [0, 1700, 3400]


def save_jpg(page, path: Path, quality: int = 82, max_w: int = 1280) -> None:
    raw = page.screenshot(type="png", full_page=False, timeout=90000)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(path, "JPEG", quality=quality)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    checks: dict = {}
    errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        page = browser.new_page()
        page.set_default_timeout(90000)
        page.on("pageerror", lambda e: errors.append(str(e)))

        # 1. README roster harness at desktop, tablet and mobile.
        harness = (ROOT / "tools/visual-qa/legends-roster-harness.html").resolve().as_uri()
        for name, w, h in [("roster-desktop-1280", 1280, 900), ("roster-tablet-768", 768, 900),
                           ("roster-mobile-390", 390, 844)]:
            page.set_viewport_size({"width": w, "height": h})
            page.emulate_media(reduced_motion="no-preference")
            page.goto(harness)
            page.wait_for_timeout(900)
            save_jpg(page, OUT / f"{name}.jpg", max_w=1280)
            checks[name] = page.evaluate(
                "() => ({imgs: document.querySelectorAll('.row img').length, heroImgs:"
                " Array.from(document.querySelectorAll('img')).filter(i => i.src.includes('554-ssgss-vegito')).length,"
                " gifAnimated: Array.from(document.querySelectorAll('img')).every(i => i.src.endsWith('.gif'))})"
            )

        # 2. Each SVG at three animation timestamps (paused, stepped timeline).
        svg_checks = {}
        for slug in SLUGS:
            hero = slug == HERO
            w, h = (1000, 563) if hero else (560, 663)
            page.set_viewport_size({"width": w, "height": h})
            page.emulate_media(reduced_motion="no-preference")
            page.goto((ROOT / f"assets/legends/{slug}.svg").resolve().as_uri())
            page.wait_for_timeout(250)
            count = page.evaluate("() => document.getAnimations().length")
            page.evaluate("() => document.getAnimations().forEach(a => a.pause())")
            for t in TIMES:
                page.evaluate("t => document.getAnimations().forEach(a => { a.currentTime = t; })", t)
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                save_jpg(page, FRAMES / f"{slug}-t{t}.jpg", quality=80, max_w=1000)
            # pixel difference between t0 and t1700 proves visible movement
            a = Image.open(FRAMES / f"{slug}-t0.jpg").convert("L")
            b = Image.open(FRAMES / f"{slug}-t1700.jpg").convert("L")
            diff = sum(1 for x, y in zip(a.getdata(), b.getdata()) if abs(x - y) > 8) / (a.width * a.height)
            svg_checks[slug] = {"animations": count, "changed_pixel_fraction_t0_t1700": round(diff, 4)}
            if count < 12:
                errors.append(f"{slug}: too few animations ({count})")
            if diff < 0.01:
                errors.append(f"{slug}: motion not visible between frames ({diff:.4f})")

        # 2b. Reduced motion on hero and one support: animations stop, static art stays.
        reduced_checks = {}
        for slug in (HERO, "730-broly-fury"):
            hero = slug == HERO
            page.set_viewport_size({"width": 1000 if hero else 560, "height": 563 if hero else 663})
            page.emulate_media(reduced_motion="reduce")
            page.goto((ROOT / f"assets/legends/{slug}.svg").resolve().as_uri())
            page.wait_for_timeout(300)
            running = page.evaluate(
                "() => document.getAnimations().filter(a => a.playState === 'running').length"
            )
            reduced_checks[slug] = {"running_animations": running}
            save_jpg(page, OUT / f"reduced-motion-{slug}.jpg", quality=80, max_w=1000)
            if running != 0:
                errors.append(f"{slug}: reduced motion still runs {running} animations")

        # 3. Interactive player: desktop, mobile, duo, controls, reduced motion.
        player = (ROOT / "player/legends.html").resolve().as_uri()
        page.set_viewport_size({"width": 1280, "height": 1000})
        page.emulate_media(reduced_motion="no-preference")
        page.goto(player)
        page.wait_for_timeout(900)
        checks["player"] = page.evaluate("""() => {
            var stage = document.getElementById('stage');
            var c = document.querySelector('.character');
            var anim = c.getAnimations();
            return {
                rosterChildren: document.getElementById('roster').children.length,
                rosterLabels: Array.from(document.getElementById('roster').children).map(b => b.getAttribute('aria-label')),
                heroBtn: document.getElementById('heroBtn').textContent,
                characterSrc: c.getAttribute('src'),
                ghostSrc: document.getElementById('ghost').getAttribute('src'),
                animCount: anim.length,
                animState: anim[0] && anim[0].playState,
                animTime: anim[0] && Math.round(anim[0].currentTime),
                hasPortal: !!document.querySelector('.portal, .portal-inner, .portal-corner, .ring'),
                status: document.getElementById('status').textContent,
                scrollWidth: document.documentElement.scrollWidth,
                innerWidth: window.innerWidth
            };
        }""")
        checks["player"]["timeAdvancedAfterWait"] = None
        page.wait_for_timeout(800)
        checks["player"]["timeAdvancedAfterWait"] = page.evaluate(
            "() => Math.round(document.querySelector('.character').getAnimations()[0].currentTime)"
        )
        save_jpg(page, OUT / "player-desktop-1280.jpg", quality=82, max_w=1280)
        if checks["player"]["rosterChildren"] != 8:
            errors.append("player supporting grid is not eight units")
        if any("554" in label and "Vegito" in label for label in checks["player"]["rosterLabels"]):
            errors.append("player support grid duplicates hero 554")
        if checks["player"]["animState"] != "running":
            errors.append("player motion did not auto-start")
        if checks["player"]["hasPortal"]:
            errors.append("player still contains portal/ring markup")
        if checks["player"]["scrollWidth"] > checks["player"]["innerWidth"]:
            errors.append("player overflows horizontally on desktop")

        page.click("#motionBtn")
        checks["player"]["afterPause"] = page.evaluate(
            "() => ({state: document.querySelector('.character').getAnimations()[0].playState, label: document.getElementById('motionBtn').textContent})"
        )
        page.click("#motionBtn")
        checks["player"]["afterResume"] = page.evaluate(
            "() => document.querySelector('.character').getAnimations()[0].playState"
        )
        page.click("#auraBtn")
        checks["player"]["afterAuraOff"] = page.evaluate(
            "() => getComputedStyle(document.querySelector('.aura')).visibility"
        )
        page.click("#auraBtn")
        # select duo 735 and a support 726
        page.evaluate("() => document.getElementById('roster').children[2].click()")
        page.wait_for_timeout(600)
        checks["player"]["duo735"] = page.evaluate(
            "() => ({name: document.getElementById('name').textContent, img: document.getElementById('character').getAttribute('src'), ghost: document.getElementById('ghost').getAttribute('src')})"
        )
        save_jpg(page, OUT / "player-duo-735.jpg", quality=82, max_w=1280)
        page.evaluate("() => document.getElementById('roster').children[6].click()")
        page.wait_for_timeout(500)
        save_jpg(page, OUT / "player-726.jpg", quality=82, max_w=1280)
        page.evaluate("() => document.getElementById('heroBtn').click()")
        page.wait_for_timeout(300)
        checks["player"]["heroReturn"] = page.evaluate("() => document.getElementById('cid').textContent")

        # mobile player
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(player)
        page.wait_for_timeout(800)
        checks["playerMobile"] = page.evaluate(
            "() => ({scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth,"
            " stageW: Math.round(document.getElementById('stage').getBoundingClientRect().width)})"
        )
        save_jpg(page, OUT / "player-mobile-390.jpg", quality=82, max_w=600)
        if checks["playerMobile"]["scrollWidth"] > checks["playerMobile"]["innerWidth"]:
            errors.append("player overflows horizontally on mobile")

        # reduced motion player
        page.set_viewport_size({"width": 1280, "height": 1000})
        page.emulate_media(reduced_motion="reduce")
        page.goto(player)
        page.wait_for_timeout(600)
        checks["playerReduced"] = page.evaluate(
            "() => ({status: document.getElementById('status').textContent,"
            " paused: document.getElementById('stage').classList.contains('paused'),"
            " running: document.getAnimations().filter(a => a.playState === 'running').length})"
        )
        save_jpg(page, OUT / "player-reduced-motion.jpg", quality=82, max_w=1280)
        if checks["playerReduced"]["running"] != 0:
            errors.append("player reduced motion still runs animations")

        browser.close()

    # 4. GIF checks.
    gif_checks = {}
    for slug in SLUGS:
        path = ROOT / f"assets/legends/{slug}.gif"
        with Image.open(path) as gif:
            frames = []
            for i in range(0, gif.n_frames, max(1, gif.n_frames // 8)):
                gif.seek(i)
                frames.append(gif.convert("RGB").tobytes())
            gif_checks[slug] = {
                "frames": gif.n_frames,
                "size": gif.size,
                "loop": gif.info.get("loop"),
                "bytes": path.stat().st_size,
                "distinct_sampled_frames": len(set(frames)),
            }
            if gif.format != "GIF" or gif.n_frames < 8 or gif.info.get("loop") != 0:
                errors.append(f"{slug}.gif failed frame/loop validation")
            if path.stat().st_size >= 2 * 1024 * 1024:
                errors.append(f"{slug}.gif exceeds 2 MiB")
            if len(set(frames)) != len(frames):
                errors.append(f"{slug}.gif sampled frames are not distinct")

    checks["svg"] = svg_checks
    checks["reducedMotion"] = reduced_checks
    checks["gifs"] = gif_checks
    checks["consoleErrors"] = errors
    (OUT / "qa-checks.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"errors": errors, "svg": svg_checks, "player": checks["player"]}, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
