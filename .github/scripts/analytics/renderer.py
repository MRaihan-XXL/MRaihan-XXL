"""SVG renderers for the Developer Intelligence system.

All values come from analytics/snapshot.json. Missing data renders as an em
dash, never as a fabricated zero. Deterministic output keeps bot commits quiet.
"""
from __future__ import annotations

import html
from datetime import datetime

NAVY = "#080b12"
PANEL = "#0d1424"
PANEL2 = "#0a1220"
ICE = "#e6f1ff"
SKY = "#79c0ff"
CYAN = "#39c5ff"
BLUE = "#1f6feb"
BRIGHT = "#58a6ff"
SLATE = "#8b949e"
FONT = "'Segoe UI', Roboto, system-ui, sans-serif"
MONO = "'Courier New', Courier, monospace"
DISPLAY = "Impact, 'Bahnschrift Condensed', 'Arial Narrow Bold', sans-serif"

LANG_COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "PHP": "#4f5d95",
    "Python": "#3572a5", "C++": "#f34b7d", "C": "#555555", "HTML": "#e34c26",
    "CSS": "#563d7c", "Shell": "#89e051", "Java": "#b07219", "Go": "#00add8",
}

DEFS = """<defs>
<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.4" fill="#39c5ff" opacity="0.16"/></pattern>
<linearGradient id="fillblue" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1f6feb" stop-opacity="0.55"/><stop offset="100%" stop-color="#1f6feb" stop-opacity="0.02"/></linearGradient>
</defs>"""


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def dash(value) -> str:
    return "—" if value is None or value == "" else str(value)


def wrap(text: str, width: int = 30, limit: int = 5) -> list[str]:
    words = str(text).split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
        if len(lines) == limit:
            break
    if current and len(lines) < limit:
        lines.append(current)
    if lines and len(" ".join(lines)) < len(str(text)):
        lines[-1] = lines[-1][: width - 1] + "…"
    return lines


def _stamp(snapshot: dict) -> str:
    raw = snapshot.get("generated_at")
    if not raw:
        return "unknown"
    try:
        return datetime.fromisoformat(str(raw).replace("Z", "+00:00")).strftime("%b %d %Y %H:%M UTC")
    except ValueError:
        return str(raw)


def _shell(width: int, height: int, label: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{esc(label)}">'
        f"{DEFS}<rect width=\"{width}\" height=\"{height}\" fill=\"{NAVY}\"/>"
        f'<rect width="{width}" height="{height}" fill="url(#halftone)"/>'
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" fill="none" '
        f'stroke="{CYAN}" stroke-opacity="0.4" stroke-width="1.5"/>'
        f"{body}</svg>"
    )


def render_dev_status(snapshot: dict) -> str:
    """Narrow canvas: text stays legible when GitHub scales to a 390px phone."""
    light = snapshot.get("light") or {}
    push = light.get("last_push") or {}
    stamp = _stamp(snapshot)
    status = push.get("status") or "UNKNOWN"
    status_color = {"ACTIVE": CYAN, "STEADY": BLUE, "QUIET": SLATE}.get(status, SLATE)
    building = push.get("repo")
    streak = light.get("current_streak")
    body = f'''
<text x="28" y="36" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{CYAN}">DEVELOPER STATUS</text>
<text x="28" y="56" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{SLATE}">CURRENTLY BUILDING</text>
<rect x="460" y="20" width="92" height="26" fill="{NAVY}" stroke="{status_color}" stroke-width="2"/>
<text x="506" y="38" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{status_color}">{status}</text>
<rect x="28" y="70" width="524" height="1" fill="{CYAN}" fill-opacity="0.5"/>
<text x="28" y="112" font-family="{DISPLAY}" font-size="38" fill="{ICE}">{esc(dash(building))}</text>
<text x="28" y="134" font-family="{MONO}" font-size="12" fill="{SKY}">{esc(dash(push.get("language")))} &#183; {dash(push.get("age_days"))}d ago</text>
<text x="28" y="176" font-family="{MONO}" font-size="11" fill="{SLATE}">CURRENT STREAK</text>
<text x="552" y="178" text-anchor="end" font-family="{DISPLAY}" font-size="24" fill="{CYAN}">{dash(streak)}{"d" if streak is not None else ""}</text>
<text x="28" y="218" font-family="{MONO}" font-size="11" fill="{SLATE}">ACTIVE DAYS / 365</text>
<text x="552" y="220" text-anchor="end" font-family="{DISPLAY}" font-size="24" fill="{BRIGHT}">{dash(light.get("active_days_365"))}</text>
<text x="28" y="260" font-family="{MONO}" font-size="11" fill="{SLATE}">LAST PUSH (UTC)</text>
<text x="552" y="262" text-anchor="end" font-family="{MONO}" font-size="14" fill="{ICE}">{esc(dash(_short_date(push.get("pushed_at"))))}</text>
<text x="28" y="310" font-family="{MONO}" font-size="9" fill="{SLATE}">SNAPSHOT {esc(stamp)} &#183; REST + GRAPHQL &#183; PUBLIC DATA</text>
'''
    return _shell(580, 330, "Developer status: live repository activity and GitHub metrics", body)


def _short_date(value) -> str:
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%b %d, %Y")
    except ValueError:
        return str(value)


def render_intel_trend(snapshot: dict) -> str:
    light = snapshot.get("light") or {}
    series = light.get("daily_90d") or []
    d30, d90, d365 = (light.get(k) for k in ("contributions_30d", "contributions_90d", "contributions_365d"))
    delta = light.get("delta_30d")
    if series:
        values = [point["count"] for point in series]
        peak = max(values) or 1
        x0, x1, y0, y1 = 44, 536, 150, 300
        step = (x1 - x0) / max(1, len(values) - 1)
        pts = " ".join(f"{x0 + i * step:.1f},{y1 - (v / peak) * (y1 - y0):.1f}" for i, v in enumerate(values))
        area = f"{x0},{y1} {pts} {x1},{y1}"
        chart = f'''
<polygon points="{area}" fill="url(#fillblue)"/>
<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-linejoin="round"/>
<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{BLUE}" stroke-opacity="0.6" stroke-width="1"/>
<text x="{x0}" y="322" font-family="{MONO}" font-size="9" fill="{SLATE}">{esc(series[0]["date"])}</text>
<text x="{x1}" y="322" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">{esc(series[-1]["date"])}</text>
<text x="{x0}" y="140" font-family="{MONO}" font-size="9" fill="{SLATE}">peak {peak} / day</text>
'''
    else:
        chart = f'<text x="290" y="230" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{SLATE}">trend data unavailable — will retry</text>'

    delta_text = "—" if delta is None else f"{delta:+g}%"
    delta_color = CYAN if delta is not None and delta >= 0 else BRIGHT
    body = f'''
<text x="40" y="42" font-family="{DISPLAY}" font-size="30" fill="{ICE}">CONTRIBUTION TREND</text>
<text x="40" y="64" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">30 / 90 / 365 DAY WINDOWS &#183; UTC</text>
<text x="40" y="106" font-family="{MONO}" font-size="10" fill="{SLATE}">30D</text>
<text x="40" y="134" font-family="{DISPLAY}" font-size="30" fill="{CYAN}">{dash(d30)}</text>
<text x="200" y="106" font-family="{MONO}" font-size="10" fill="{SLATE}">90D</text>
<text x="200" y="134" font-family="{DISPLAY}" font-size="30" fill="{BRIGHT}">{dash(d90)}</text>
<text x="360" y="106" font-family="{MONO}" font-size="10" fill="{SLATE}">365D</text>
<text x="360" y="134" font-family="{DISPLAY}" font-size="30" fill="{ICE}">{dash(d365)}</text>
<rect x="466" y="100" width="70" height="30" fill="{NAVY}" stroke="{delta_color}" stroke-width="2"/>
<text x="501" y="121" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{delta_color}">{esc(delta_text)}</text>
{chart}
<text x="40" y="348" font-family="{MONO}" font-size="9" fill="{SLATE}">SNAPSHOT {esc(_stamp(snapshot))} &#183; SOURCE: GRAPHQL CONTRIBUTION CALENDAR</text>
'''
    return _shell(580, 360, "Contribution trend across 30, 90 and 365 day windows", body)


def render_intel_languages(snapshot: dict) -> str:
    heavy = snapshot.get("heavy") or {}
    langs = heavy.get("languages") or []
    if langs:
        rows = []
        for i, row in enumerate(langs[:6]):
            y = 108 + i * 38
            pct = round(row.get("share", 0) * 100)
            width = max(4, int(pct * 4.6))
            color = LANG_COLORS.get(row["name"], BLUE)
            rows.append(f'''
<text x="40" y="{y + 12}" font-family="{MONO}" font-size="11" fill="{ICE}">{esc(row["name"])}</text>
<rect x="190" y="{y + 1}" width="240" height="15" fill="{PANEL}"/>
<rect x="190" y="{y + 1}" width="{width}" height="15" fill="{color}"/>
<text x="446" y="{y + 13}" font-family="{MONO}" font-size="11" fill="{SKY}">{pct}%</text>
<text x="500" y="{y + 13}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">{row["bytes"] // 1024}KB</text>
''')
        body_rows = "".join(rows)
        fetched = heavy.get("fetched_at") or "unknown"
    else:
        body_rows = (
            f'<text x="290" y="200" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{SLATE}">'
            f'language data unavailable — daily refresh pending</text>'
        )
        fetched = "no successful heavy refresh"
    body = f'''
<text x="40" y="42" font-family="{DISPLAY}" font-size="30" fill="{ICE}">LANGUAGE BYTES</text>
<text x="40" y="64" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">SHARE OF CODE VOLUME &#183; NOT EXPERTISE</text>
{body_rows}
<text x="40" y="348" font-family="{MONO}" font-size="9" fill="{SLATE}">REFRESHED {esc(_short_date(fetched))} &#183; SOURCE: GITHUB LANGUAGES API</text>
'''
    return _shell(580, 360, "Language distribution by bytes of code", body)


def render_intel_insights(snapshot: dict) -> str:
    """Vertical stack at 580px keeps every insight readable on a phone."""
    notes = snapshot.get("insights") or []
    cards = []
    for i, note in enumerate(notes[:5]):
        y = 78 + i * 132
        color = CYAN if note.get("status") == "available" else SLATE
        lines = wrap(note.get("text", ""), width=52, limit=3)
        text_lines = "".join(
            f'<text x="44" y="{y + 50 + j * 20}" font-family="{FONT}" font-size="14" fill="{ICE}">{esc(line)}</text>'
            for j, line in enumerate(lines)
        )
        cards.append(f'''
<rect x="28" y="{y}" width="524" height="122" fill="{PANEL}" stroke="{color}" stroke-width="2"/>
<rect x="28" y="{y}" width="4" height="122" fill="{color}"/>
<text x="44" y="{y + 24}" font-family="{MONO}" font-size="9" letter-spacing="0" fill="{color}">{esc(note.get("period", ""))[:24]} &#183; {esc(note.get("method", ""))[:30]}</text>
{text_lines}
<text x="44" y="{y + 115}" font-family="{MONO}" font-size="8" fill="{SLATE}">{esc(note.get("metric", ""))[:34]} &#183; {esc(_short_date(note.get("timestamp")))}</text>
''')
    body = f'''
<text x="28" y="36" font-family="{DISPLAY}" font-size="28" fill="{ICE}">AUTOMATED INSIGHTS</text>
<text x="28" y="56" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{CYAN}">EVIDENCE-BASED &#183; PERIOD + METHOD + TIMESTAMP</text>
{"".join(cards)}
'''
    return _shell(580, 78 + len(notes[:5]) * 132 + 20, "Automated evidence-based developer insights", body)


def render_dev_journey(snapshot: dict) -> str:
    """Vertical timeline at 580px; repository creation dates only."""
    light = snapshot.get("light") or {}
    points = (light.get("timeline") or [])[:6]
    if points:
        nodes = []
        for i, item in enumerate(points):
            y = 102 + i * 54
            color = LANG_COLORS.get(item.get("language"), BLUE)
            nodes.append(f'''
<circle cx="46" cy="{y}" r="6" fill="{NAVY}" stroke="{CYAN}" stroke-width="3"/>
<text x="68" y="{y - 8}" font-family="{MONO}" font-size="10" fill="{CYAN}">{esc(item["year"])}</text>
<text x="68" y="{y + 12}" font-family="{DISPLAY}" font-size="19" fill="{ICE}">{esc(item["name"][:22])}</text>
<text x="552" y="{y + 4}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{color}">{esc(dash(item.get("language")))}</text>
<line x1="46" y1="{y + 14}" x2="46" y2="{y + 54}" stroke="{BLUE}" stroke-opacity="0.6" stroke-width="2"/>
''')
        body_nodes = "".join(nodes)
    else:
        body_nodes = '<text x="290" y="170" text-anchor="middle" font-family="' + MONO + f'" font-size="13" fill="{SLATE}">timeline data unavailable — will retry</text>'
    height = 96 + max(1, len(points)) * 54 + 34
    body = f'''
<text x="28" y="36" font-family="{DISPLAY}" font-size="28" fill="{ICE}">DEVELOPER JOURNEY</text>
<text x="28" y="56" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{CYAN}">REPOSITORY CREATION MILESTONES</text>
{body_nodes}
<text x="28" y="{height - 12}" font-family="{MONO}" font-size="9" fill="{SLATE}">SNAPSHOT {esc(_stamp(snapshot))} &#183; SOURCE: REST CREATED_AT</text>
'''
    return _shell(580, height, "Development timeline from repository creation dates", body)


def render_repo_ranking(snapshot: dict) -> str:
    """Real repository performance: stars, forks, last update — no combat stats."""
    light = snapshot.get("light") or {}
    repos = [
        r for r in (light.get("repos") or [])
        if not r.get("fork") and not r.get("archived")
    ]
    rows = []
    if repos:
        by_stars = sorted(repos, key=lambda r: (r.get("stars") or 0), reverse=True)[:6]
        peak = max((r.get("stars") or 0) for r in by_stars) or 1
        for i, r in enumerate(by_stars):
            y = 96 + i * 44
            stars = r.get("stars") or 0
            width = max(3, int(220 * stars / peak))
            color = LANG_COLORS.get(r.get("language"), BLUE)
            rows.append(f'''
<text x="28" y="{y + 12}" font-family="{MONO}" font-size="11" fill="{ICE}">{esc(r["name"][:22])}</text>
<rect x="210" y="{y + 1}" width="220" height="14" fill="{PANEL}"/>
<rect x="210" y="{y + 1}" width="{width}" height="14" fill="{color}"/>
<text x="446" y="{y + 13}" font-family="{MONO}" font-size="11" fill="{SKY}">&#9733; {stars}</text>
<text x="552" y="{y + 13}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">{esc(dash(_short_date(r.get("pushed_at"))))}</text>
''')
        active = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)[:3]
        lines = " · ".join(r["name"] for r in active)
    else:
        lines = "unavailable"
        rows.append(
            f'<text x="290" y="200" text-anchor="middle" font-family="{MONO}" '
            f'font-size="13" fill="{SLATE}">repository data unavailable — will retry</text>'
        )
    body = f'''
<text x="28" y="36" font-family="{DISPLAY}" font-size="28" fill="{ICE}">REPOSITORY PERFORMANCE</text>
<text x="28" y="56" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{CYAN}">STARS &#183; OWNED NON-FORK REPOSITORIES</text>
{"".join(rows)}
<text x="28" y="378" font-family="{MONO}" font-size="9" fill="{SLATE}">MOST RECENTLY PUSHED: {esc(lines[:70])}</text>
<text x="28" y="398" font-family="{MONO}" font-size="9" fill="{SLATE}">SNAPSHOT {esc(_stamp(snapshot))} &#183; SOURCE: REST REPOSITORIES</text>
'''
    return _shell(580, 420, "Repository performance by stars and last update", body)
