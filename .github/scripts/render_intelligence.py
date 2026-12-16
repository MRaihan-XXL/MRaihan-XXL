#!/usr/bin/env python3
"""Render Developer Intelligence SVGs from the committed snapshot.

Reads generated/snapshot.json (never calls the API itself) and atomically
writes six SVGs into assets/. Missing data renders as an em dash.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from analytics import renderer, snapshot  # noqa: E402

ASSETS = HERE.parents[1] / "assets"


def main() -> None:
    snap = snapshot.load()
    if not snap:
        print("render_intelligence: no valid snapshot; existing SVGs left untouched")
        return
    outputs = {
        "dev-status.svg": renderer.render_dev_status(snap),
        "intel-trend.svg": renderer.render_intel_trend(snap),
        "intel-languages.svg": renderer.render_intel_languages(snap),
        "intel-insights.svg": renderer.render_intel_insights(snap),
        "dev-journey.svg": renderer.render_dev_journey(snap),
        "repo-ranking.svg": renderer.render_repo_ranking(snap),
    }
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, svg in outputs.items():
        target = ASSETS / name
        tmp = target.with_suffix(".svg.tmp")
        tmp.write_text(svg, encoding="utf-8")
        os.replace(tmp, target)
        print(f"render_intelligence: wrote {name} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
