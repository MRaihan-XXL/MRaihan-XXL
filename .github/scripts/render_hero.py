#!/usr/bin/env python3
"""Inject live GitHub values into the cinematic hero's reserved live strip.

The cover SVG contains markers:
    <!--LIVE:START--> ... <!--LIVE:END-->
Only the content between them is replaced; markers stay for deterministic
regeneration by make_editorial.py. If no valid snapshot exists, the existing
hero is left untouched (safe fallback).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from analytics import renderer, snapshot  # noqa: E402

COVER = HERE.parents[1] / "assets" / "cover-editorial.svg"
PATTERN = re.compile(r"(<!--LIVE:START-->).*?(<!--LIVE:END-->)", re.S)


def main() -> None:
    snap = snapshot.load()
    if not snap:
        print("render_hero: no valid snapshot; hero left untouched")
        return
    light = snap.get("light") or {}
    push = light.get("last_push") or {}
    cached = ""
    age = snapshot.age_seconds(snap)
    if age is not None and age > 24 * 3600:
        cached = " (cached)"

    streak_value = light.get("current_streak")
    age_value = push.get("age_days")
    streak = renderer.dash(streak_value)
    streak_suffix = "d" if streak_value is not None else ""
    age_suffix = "d" if age_value is not None else ""
    d30 = renderer.dash(light.get("contributions_30d"))
    repo = renderer.dash(push.get("repo"))
    age_days = renderer.dash(age_value)
    html = renderer.esc

    block = f'''<g id="live-bar">
<rect x="44" y="446" width="1112" height="26" fill="{renderer.PANEL2}" stroke="{renderer.CYAN}" stroke-opacity="0.5" stroke-width="1"/>
<text x="60" y="463" font-family="{renderer.MONO}" font-size="10" letter-spacing="1" fill="{renderer.CYAN}">STREAK &#183; {html(streak)}{streak_suffix}{cached}</text>
<text x="250" y="463" font-family="{renderer.MONO}" font-size="10" letter-spacing="1" fill="{renderer.SKY}">30D &#183; {html(d30)}{cached}</text>
<text x="440" y="463" font-family="{renderer.MONO}" font-size="10" letter-spacing="1" fill="{renderer.ICE}">LAST PUSH &#183; {html(repo)} / {html(age_days)}{age_suffix}</text>
<text x="1140" y="463" text-anchor="end" font-family="{renderer.MONO}" font-size="9" fill="{renderer.SLATE}">ART: DRAGON BALL LEGENDS / DBLEGENDS.NET</text>
</g>'''

    source = COVER.read_text(encoding="utf-8")
    if not PATTERN.search(source):
        print("render_hero: live markers missing; hero left untouched")
        return
    updated = PATTERN.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", source, count=1)
    if updated == source:
        print("render_hero: no change")
        return
    tmp = COVER.with_suffix(".svg.tmp")
    tmp.write_text(updated, encoding="utf-8")
    os.replace(tmp, COVER)
    print(f"render_hero: live strip injected ({snap.get('generated_at')})")


if __name__ == "__main__":
    main()
