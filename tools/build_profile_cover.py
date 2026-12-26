#!/usr/bin/env python3
"""Build the editorial profile cover (no character artwork).

The single SSB Vegito presentation lives in the Legends Roster main hero
(assets/legends/554-ssgss-vegito.svg). The old cover-editorial.svg also showed
SSB Vegito, so the profile rendered the same unit twice. This cover carries
the developer identity only: ink backdrop, one type scale, restrained accents.

Run: python tools/build_profile_cover.py
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "profile-cover.svg"

DISPLAY = "'Arial Narrow','Roboto Condensed','Helvetica Neue',Impact,sans-serif"
BODY = "'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
META = "ui-monospace,'Cascadia Mono','Segoe UI Mono',Consolas,monospace"

SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-labelledby="title desc">
<title id="title">Rey — Muhammad Raihan Izzuddin Ismadi profile cover</title>
<desc id="desc">Editorial cover for the GitHub profile MRaihan-XXL: computer engineering student building where hardware meets the web. No character artwork.</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#151923"/><stop offset=".6" stop-color="#0d1017"/><stop offset="1" stop-color="#080a0f"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".035" stroke-width="1"/></pattern>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#58a6ff" stop-opacity=".16"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/></radialGradient>
</defs>
<rect width="1200" height="300" rx="24" fill="url(#bg)"/>
<rect width="1200" height="300" rx="24" fill="url(#grid)"/>
<ellipse cx="1010" cy="70" rx="260" ry="160" fill="url(#glow)"/>
<rect x="64" y="58" width="36" height="3" rx="1.5" fill="#84c8ff"/>
<text x="64" y="122" font-family="{DISPLAY}" font-size="104" font-weight="700" letter-spacing="3" fill="#f5f7fb">REY</text>
<text x="64" y="168" font-family="{BODY}" font-size="26" fill="#b8c1d0">Muhammad Raihan Izzuddin Ismadi</text>
<text x="64" y="228" font-family="{META}" font-size="15" font-weight="700" letter-spacing="3.2" fill="#8b95a7">COMPUTER ENGINEERING STUDENT · HARDWARE × WEB</text>
<line x1="850" y1="64" x2="850" y2="236" stroke="#ffffff" stroke-opacity=".1" stroke-width="1"/>
<text x="1136" y="106" text-anchor="end" font-family="{META}" font-size="14" letter-spacing="3" fill="#6f7889">GITHUB PROFILE</text>
<text x="1136" y="154" text-anchor="end" font-family="{DISPLAY}" font-size="46" font-weight="700" letter-spacing="1.4" fill="#f2f4f8">MRaihan-XXL</text>
<text x="1136" y="204" text-anchor="end" font-family="{META}" font-size="14" letter-spacing="2" fill="#9aa3b2">ARDUINO · C++ · PHP · LARAVEL</text>
<text x="1136" y="232" text-anchor="end" font-family="{META}" font-size="14" letter-spacing="2" fill="#9aa3b2">PYTHON · JAVASCRIPT · DOCKER</text>
<rect x=".5" y=".5" width="1199" height="299" rx="23.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
</svg>
"""


def main() -> None:
    if "554" in SVG or "<image" in SVG:
        raise SystemExit("cover must not contain character artwork or ID 554")
    OUT.write_text(SVG, encoding="utf-8", newline="\n")
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
