#!/usr/bin/env python3
"""Original, procedural SVG energy choreography.

All shapes are authored here. The module does not fetch, embed, or redistribute
Dragon Ball Legends animation atlases, Spine scenes, textures, or frame exports.
It creates deterministic, character-specific aura shells, flame tongues,
lightning arcs, shock rings, and particles around existing transparent cutouts.
"""
from __future__ import annotations

import math
import random
from xml.sax.saxutils import escape

PROFILES = {
    "electric": {"spikes": 15, "bolts": 5, "flow": 1.0},
    "eruption": {"spikes": 11, "bolts": 3, "flow": 0.72},
    "flow": {"spikes": 9, "bolts": 2, "flow": 0.58},
    "flame": {"spikes": 13, "bolts": 2, "flow": 0.82},
    "impact": {"spikes": 10, "bolts": 4, "flow": 0.9},
    "kinetic": {"spikes": 14, "bolts": 4, "flow": 0.95},
    "flare": {"spikes": 12, "bolts": 3, "flow": 0.78},
}

def energy_styles() -> str:
    return """
.fx-static{opacity:.72}
.fx-motion{opacity:1}
.fx-motion .fx-shell{transform-box:fill-box;transform-origin:center;animation:fx-breathe 4.6s ease-in-out infinite}
.fx-electric .fx-shell{animation:fx-electric 2.1s steps(2,end) infinite}
.fx-eruption .fx-shell,.fx-flame .fx-shell{animation:fx-erupt 2.8s ease-in-out infinite}
.fx-flow .fx-shell{animation:fx-flow 5.2s ease-in-out infinite}
.fx-impact .fx-shell{animation:fx-impact 2.4s cubic-bezier(.16,.8,.3,1) infinite}
.fx-flare .fx-shell{animation:fx-flare 3.1s ease-in-out infinite}
@keyframes fx-electric{0%,100%{transform:scale(.97) skewX(-.5deg)}35%{transform:scale(1.045) skewX(1deg)}38%{transform:scale(1.015)}70%{transform:scale(1.035) skewX(-1deg)}}
@keyframes fx-erupt{0%,100%{transform:scale(.96,1)}45%{transform:scale(1.04,1.08)}65%{transform:scale(1.01,1.03)}}
@keyframes fx-flow{0%,100%{transform:translateX(-3px) scale(.98)}50%{transform:translateX(4px) scale(1.035)}}
@keyframes fx-impact{0%{transform:scale(.9);opacity:.65}45%{transform:scale(1.08);opacity:1}100%{transform:scale(.98);opacity:.78}}
@keyframes fx-flare{0%,100%{transform:scale(.98,1)}50%{transform:scale(1.025,1.09)}}
.fx-motion .fx-current{animation:fx-dash 3.2s linear infinite}
.fx-motion .fx-spark{animation:fx-spark 2.8s ease-in-out infinite}
.fx-motion .fx-ring{transform-box:fill-box;transform-origin:center;animation:fx-ring 3.8s ease-out infinite}
@keyframes fx-breathe{0%,100%{opacity:.52;transform:scale(.975)}50%{opacity:.96;transform:scale(1.035)}}
@keyframes fx-dash{to{stroke-dashoffset:-220}}
@keyframes fx-spark{0%,100%{opacity:.12;transform:translateY(7px) scale(.6)}35%,72%{opacity:1}50%{transform:translateY(-7px) scale(1.2)}}
@keyframes fx-ring{0%{opacity:0;transform:scale(.72)}18%{opacity:.52}100%{opacity:0;transform:scale(1.2)}}
@media(prefers-reduced-motion:reduce){
  /* Keep the complete aura visible; only freeze motion for accessibility. */
  .fx-motion{display:inline!important;opacity:.88!important}
  .fx-static{display:inline!important;opacity:1!important}
  .fx-motion *,.fx-static *{animation:none!important;transition:none!important}
  .fx-motion .fx-shell{transform:none!important;opacity:.92!important}
  .fx-motion .fx-current,.fx-motion .fx-spark,.fx-motion .fx-ring{opacity:.82!important}
}
"""

def energy_defs(prefix: str, primary: str, secondary: str) -> str:
    p = escape(prefix)
    return (
        f'<radialGradient id="{p}-halo" cx="50%" cy="50%" r="62%">'
        f'<stop offset="0" stop-color="{primary}" stop-opacity=".04"/>'
        f'<stop offset=".58" stop-color="{primary}" stop-opacity=".20"/>'
        f'<stop offset=".84" stop-color="{secondary}" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="{primary}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{p}-arc" x1="0" y1="1" x2="1" y2="0">'
        f'<stop stop-color="{secondary}"/><stop offset=".48" stop-color="{primary}"/>'
        f'<stop offset="1" stop-color="#ffffff"/>'
        f'</linearGradient>'
        f'<filter id="{p}-glow" x="-90%" y="-90%" width="280%" height="280%">'
        f'<feGaussianBlur stdDeviation="5" result="blur"/>'
        f'<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>'
        f'</filter>'
        f'<filter id="{p}-soft" x="-100%" y="-100%" width="300%" height="300%">'
        f'<feGaussianBlur stdDeviation="12"/>'
        f'</filter>'
    )

def _ring_path(rx: float, ry: float, seed: int, count: int = 64) -> str:
    rng = random.Random(seed)
    pts = []
    for i in range(count):
        a = math.tau * i / count
        modulation = 1 + 0.055 * math.sin(a * 5 + seed) + 0.035 * math.sin(a * 11 + seed * .37)
        modulation += rng.uniform(-0.018, 0.018)
        x = math.cos(a) * rx * modulation
        y = math.sin(a) * ry * modulation
        pts.append((x, y))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"

def energy_group(prefix: str, cx: float, cy: float, rx: float, ry: float,
                 primary: str, secondary: str, seed: int = 1,
                 phase: float = 0.0, kind: str = "electric",
                 data_id: int | str | None = None) -> str:
    """Return static fallback plus original animated SVG energy around a figure."""
    profile = PROFILES.get(kind, PROFILES["electric"])
    rng = random.Random(seed)
    p = escape(prefix)
    shell = _ring_path(rx * .88, ry * .91, seed)
    outer = _ring_path(rx * 1.04, ry * 1.06, seed + 17)
    # Flames point outward from the aura envelope and remain behind the character.
    tongues = []
    for i in range(profile["spikes"]):
        angle = math.tau * i / profile["spikes"] + rng.uniform(-.10, .10)
        inner_r = rng.uniform(.76, .9)
        outer_r = rng.uniform(1.04, 1.28)
        bend = rng.uniform(-.16, .16)
        x1, y1 = math.cos(angle) * rx * inner_r, math.sin(angle) * ry * inner_r
        x2, y2 = math.cos(angle + bend) * rx * outer_r, math.sin(angle + bend) * ry * outer_r
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        width = rng.uniform(1.8, 4.2)
        color = secondary if i % 4 == 0 else primary
        tongues.append(
            f'<path d="M{x1:.1f},{y1:.1f} Q{mx + rng.uniform(-12,12):.1f},{my + rng.uniform(-12,12):.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" '
            f'opacity="{rng.uniform(.42,.86):.2f}" filter="url(#{p}-glow)"/>'
        )
    bolts = []
    for i in range(profile["bolts"]):
        angle = math.tau * (i + .35) / profile["bolts"] + rng.uniform(-.18, .18)
        r0, r1 = rng.uniform(.72, .88), rng.uniform(1.04, 1.22)
        x0, y0 = math.cos(angle) * rx * r0, math.sin(angle) * ry * r0
        x1, y1 = math.cos(angle) * rx * r1, math.sin(angle) * ry * r1
        dx, dy = x1 - x0, y1 - y0
        points = [(x0, y0)]
        for j in range(1, 5):
            t = j / 5
            points.append((x0 + dx * t + rng.uniform(-10, 10), y0 + dy * t + rng.uniform(-10, 10)))
        points.append((x1, y1))
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
        bolts.append(
            f'<path class="fx-current" d="{d}" fill="none" stroke="url(#{p}-arc)" '
            f'stroke-width="{rng.choice((1.8,2.2,2.8,3.4))}" stroke-linecap="round" '
            f'stroke-dasharray="18 12 4 22" opacity=".88" style="animation-delay:-{phase + i*.31:.2f}s"/>'
        )
    sparks = []
    for i in range(11):
        angle = rng.uniform(0, math.tau)
        r = rng.uniform(.84, 1.18)
        x, y = math.cos(angle) * rx * r, math.sin(angle) * ry * r
        radius = rng.uniform(1.1, 2.8)
        sparks.append(
            f'<circle class="fx-spark" cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" '
            f'fill="{secondary if i % 3 == 0 else primary}" '
            f'style="animation-delay:-{phase + i*.19:.2f}s"/>'
        )
    static = (
        f'<g class="fx-static" transform="translate({cx:.1f} {cy:.1f})">'
        f'<ellipse rx="{rx*.9:.1f}" ry="{ry*.92:.1f}" fill="url(#{p}-halo)" filter="url(#{p}-soft)"/>'
        f'<path d="{shell}" fill="none" stroke="{primary}" stroke-width="2.2" opacity=".46"/>'
        f'<path d="{outer}" fill="none" stroke="{secondary}" stroke-width="1.1" opacity=".35"/>'
        f'</g>'
    )
    dynamic = (
        f'<g class="fx-motion fx-{escape(kind)}" data-original-energy="{escape(str(data_id if data_id is not None else prefix))}" '
        f'transform="translate({cx:.1f} {cy:.1f})">'
        f'<g class="fx-shell">'
        f'<ellipse rx="{rx*.96:.1f}" ry="{ry*.98:.1f}" fill="url(#{p}-halo)" filter="url(#{p}-soft)"/>'
        f'<path d="{outer}" fill="none" stroke="{primary}" stroke-width="3.0" stroke-dasharray="30 13 5 18" opacity=".72" filter="url(#{p}-glow)"/>'
        f'<path d="{shell}" fill="none" stroke="{secondary}" stroke-width="1.5" stroke-dasharray="9 18 3 24" opacity=".86"/>'
        f'{"".join(tongues)}'
        f'</g>'
        f'<g>{ "".join(bolts) }</g>'
        f'<g>{ "".join(sparks) }</g>'
        f'<ellipse class="fx-ring" rx="{rx*.62:.1f}" ry="{ry*.68:.1f}" fill="none" stroke="{secondary}" stroke-width="2" opacity=".5"/>'
        f'<ellipse class="fx-ring" rx="{rx*.73:.1f}" ry="{ry*.78:.1f}" fill="none" stroke="{primary}" stroke-width="1" opacity=".34" style="animation-delay:-{phase+1.3:.2f}s"/>'
        f'</g>'
    )
    return static + dynamic
