"""SVG renderers for the Developer Intelligence system.

All values come from analytics/snapshot.json. Missing data renders as an em
dash, never as a fabricated zero. Deterministic output keeps bot commits quiet.
"""
from __future__ import annotations

import html
import math
from datetime import datetime, timezone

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
        f"{DEFS}<style><![CDATA["
        f"@keyframes telemetryPulse{{0%,100%{{opacity:.42}}50%{{opacity:.9}}}}"
        f"@keyframes telemetryDash{{to{{stroke-dashoffset:-240}}}}"
        f"@keyframes telemetryScan{{0%{{transform:translateX(-8px);opacity:0}}12%{{opacity:.18}}88%{{opacity:.18}}100%{{transform:translateX({width + 8}px);opacity:0}}}}"
        f"@keyframes telemetryDraw{{to{{stroke-dashoffset:0}}}}"
        f".telemetry-frame{{stroke-dasharray:18 12;animation:telemetryDash 18s linear infinite,telemetryPulse 5s ease-in-out infinite}}"
        f".telemetry-scan{{animation:telemetryScan 9s ease-in-out infinite;pointer-events:none}}"
        f".telemetry-value{{animation:telemetryPulse 4.8s ease-in-out infinite}}"
        f".telemetry-trend{{stroke-dasharray:900;stroke-dashoffset:900;animation:telemetryDraw 3.2s ease-out forwards}}"
        f"@media(prefers-reduced-motion:reduce){{.telemetry-frame,.telemetry-scan,.telemetry-value,.telemetry-trend{{animation:none!important;stroke-dashoffset:0}}}}"
        f"]]></style><rect width=\"{width}\" height=\"{height}\" fill=\"{NAVY}\"/>"
        f'<rect width="{width}" height="{height}" fill="url(#halftone)"/>'
        f'<rect class="telemetry-frame" x="1" y="1" width="{width - 2}" height="{height - 2}" fill="none" '
        f'stroke="{CYAN}" stroke-opacity="0.4" stroke-width="1.5"/>'
        f'{body}<rect class="telemetry-scan" x="0" y="0" width="3" height="{height}" fill="{CYAN}" opacity="0.12"/>'
        f"</svg>"
    )


def render_dev_status(snapshot: dict) -> str:
    """Full-width status: current project plus three large live KPI cards."""
    light = snapshot.get("light") or {}
    push = light.get("last_push") or {}
    stamp = _stamp(snapshot)
    status = push.get("status") or "UNKNOWN"
    status_color = {"ACTIVE": CYAN, "STEADY": BLUE, "QUIET": SLATE}.get(status, SLATE)
    streak = light.get("current_streak")
    body = f'''
<text x="28" y="42" font-family="{DISPLAY}" font-size="24" fill="{CYAN}">DEVELOPER STATUS</text>
<text x="28" y="66" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{SLATE}">CURRENTLY BUILDING</text>
<rect x="960" y="20" width="112" height="32" fill="{NAVY}" stroke="{status_color}" stroke-width="2"/>
<text x="1016" y="42" text-anchor="middle" font-family="{MONO}" font-size="16" font-weight="bold" fill="{status_color}">{status}</text>
<line x1="28" y1="82" x2="1072" y2="82" stroke="{CYAN}" stroke-opacity="0.6"/>
<text x="28" y="146" font-family="{DISPLAY}" font-size="58" fill="{ICE}">{esc(dash(push.get("repo")))}</text>
<text x="28" y="176" font-family="{MONO}" font-size="16" fill="{SKY}">{esc(dash(push.get("language")))} &#183; {dash(push.get("age_days"))}d ago &#183; UTC</text>
<g>
<rect x="28" y="200" width="330" height="96" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>
<text x="44" y="226" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{SLATE}">CURRENT STREAK</text>
<text x="44" y="276" font-family="{DISPLAY}" class="telemetry-value" font-size="42" fill="{CYAN}">{dash(streak)}{"d" if streak is not None else ""}</text>
</g>
<g>
<rect x="386" y="200" width="330" height="96" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>
<text x="402" y="226" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{SLATE}">ACTIVE DAYS / 365</text>
<text x="402" y="276" font-family="{DISPLAY}" class="telemetry-value" font-size="42" fill="{BRIGHT}">{dash(light.get("active_days_365"))}</text>
</g>
<g>
<rect x="744" y="200" width="328" height="96" fill="{PANEL}" stroke="{BLUE}" stroke-width="1.5"/>
<text x="760" y="226" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{SLATE}">LAST PUSH (UTC)</text>
<text x="760" y="276" font-family="{MONO}" font-size="24" fill="{ICE}">{esc(dash(_short_date(push.get("pushed_at"))))}</text>
</g>
<text x="28" y="318" font-family="{MONO}" font-size="12" fill="{SLATE}">SNAPSHOT {esc(stamp)} &#183; REST + GRAPHQL &#183; PUBLIC DATA ONLY</text>
'''
    return _shell(1100, 330, "Developer status with live repository activity and three KPIs", body)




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
        pts = " ".join(f"{x0 + i * step:.1f},{y1 - math.sqrt(v / peak) * (y1 - y0):.1f}" for i, v in enumerate(values))
        area = f"{x0},{y1} {pts} {x1},{y1}"
        chart = f'''
<polygon points="{area}" fill="url(#fillblue)"/>
<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2.5" stroke-linejoin="round" class="telemetry-trend"/>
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
<text x="40" y="64" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{CYAN}">30 / 90 / 365 DAY WINDOWS &#183; UTC &#183; SQRT-SCALED DAILY PLOT</text>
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
<rect x="190" y="{y + 1}" width="{width}" height="15" fill="{color}" class="telemetry-value"/>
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
    """Five evidence cards with a consistent display/mono/body type system."""
    notes = snapshot.get("insights") or []
    cards = []
    card_h = 148
    row_step = 160
    for i, note in enumerate(notes[:5]):
        last = i == 4
        x = 28 if last else 28 + (i % 2) * 532
        w = 1044 if last else 520
        y = 78 + (i // 2) * row_step
        color = CYAN if note.get("status") == "available" else SLATE
        lines = wrap(note.get("text", ""), width=42, limit=3)
        text_lines = "".join(
            f'<text x="{x + 18}" y="{y + 58 + j * 24}" font-family="{FONT}" font-size="18" fill="{ICE}">{esc(line)}</text>'
            for j, line in enumerate(lines)
        )
        cards.append(f'''
<rect x="{x}" y="{y}" width="{w}" height="{card_h}" fill="{PANEL}" stroke="{color}" stroke-width="2"/>
<rect x="{x}" y="{y}" width="4" height="{card_h}" fill="{color}"/>
<text x="{x + 18}" y="{y + 27}" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{color}">{esc(note.get("period", ""))[:24]} &#183; {esc(note.get("method", ""))[:30]}</text>
{text_lines}
<line x1="{x + 18}" y1="{y + card_h - 27}" x2="{x + w - 18}" y2="{y + card_h - 27}" stroke="{BLUE}" stroke-opacity="0.35"/>
<text x="{x + 18}" y="{y + card_h - 10}" font-family="{MONO}" font-size="9" fill="{SLATE}">{esc(note.get("metric", ""))[:60]} &#183; {esc(_short_date(note.get("timestamp")))}</text>
''')
    rows = (len(notes[:5]) + 1) // 2
    height = 78 + max(1, rows) * row_step + 12
    body = f'''
<text x="28" y="40" font-family="{DISPLAY}" font-size="32" fill="{ICE}">AUTOMATED INSIGHTS</text>
<text x="28" y="62" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{CYAN}">EVIDENCE-BASED &#183; PERIOD + METHOD + SOURCE METRIC + TIMESTAMP</text>
{"".join(cards)}
'''
    return _shell(1100, height, "Evidence-based developer insights with consistent typography and spacing", body)


def render_dev_journey(snapshot: dict) -> str:
    """Wide horizontal timeline: repository creation milestones only."""
    light = snapshot.get("light") or {}
    points = (light.get("timeline") or [])[:6]
    if points:
        x0, x1 = 150, 950
        step = (x1 - x0) / max(1, len(points) - 1)
        nodes = []
        for i, item in enumerate(points):
            x = x0 + i * step
            color = LANG_COLORS.get(item.get("language"), BLUE)
            nodes.append(f'''
<circle cx="{x:.0f}" cy="158" r="7" fill="{NAVY}" stroke="{CYAN}" stroke-width="3"/>
<text x="{x:.0f}" y="126" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{CYAN}">{esc(item["year"])}</text>
<text x="{x:.0f}" y="{202 + (i % 2) * 34}" text-anchor="middle" font-family="{DISPLAY}" font-size="22" fill="{ICE}">{esc(item["name"][:20])}</text>
<text x="{x:.0f}" y="{228 + (i % 2) * 34}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{color}">{esc(dash(item.get("language")))}</text>
''')
        body_nodes = f'<line x1="{x0}" y1="158" x2="{x1}" y2="158" stroke="{BLUE}" stroke-width="2"/>' + "".join(nodes)
    else:
        body_nodes = f'<text x="550" y="170" text-anchor="middle" font-family="{MONO}" font-size="16" fill="{SLATE}">timeline data unavailable — will retry</text>'
    body = f'''
<text x="28" y="40" font-family="{DISPLAY}" font-size="32" fill="{ICE}">DEVELOPER JOURNEY</text>
<text x="28" y="62" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{CYAN}">REPOSITORY CREATION MILESTONES &#183; NO INVENTED FIRST COMMITS</text>
{body_nodes}
<text x="28" y="286" font-family="{MONO}" font-size="11" fill="{SLATE}">SNAPSHOT {esc(_stamp(snapshot))} &#183; SOURCE: REST CREATED_AT</text>
'''
    return _shell(1100, 300, "Wide development timeline from repository creation dates", body)


def render_repo_ranking(snapshot: dict) -> str:
    """Rank owned repositories by stars; when all are zero, show real push recency."""
    light = snapshot.get("light") or {}
    repos = [
        r for r in (light.get("repos") or [])
        if not r.get("fork") and not r.get("archived")
    ]
    rows = []
    if repos:
        by_stars = sorted(repos, key=lambda r: (r.get("stars") or 0, r.get("pushed_at") or ""), reverse=True)[:6]
        peak = max((r.get("stars") or 0) for r in by_stars) or 0
        try:
            stamp = datetime.fromisoformat(str(snapshot.get("generated_at", "")).replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
        except ValueError:
            stamp = datetime.now(timezone.utc)
        for i, r in enumerate(by_stars):
            y = 96 + i * 44
            stars = r.get("stars") or 0
            try:
                pushed = datetime.fromisoformat(str(r.get("pushed_at", "")).replace("Z", "+00:00"))
                age = max(0, (stamp - pushed).days)
            except ValueError:
                age = None
            if peak:
                width = max(3, int(220 * stars / peak))
                value = f"★ {stars}"
            else:
                recency = 0 if age is None else max(0, min(1, 1 - age / 90))
                width = int(220 * recency)
                value = f"★ {stars} · {age}d" if age is not None else f"★ {stars} · —"
            color = LANG_COLORS.get(r.get("language"), BLUE)
            bar = f'<rect x="210" y="{y + 1}" width="{width}" height="14" fill="{color}" class="telemetry-value"/>' if width else ""
            rows.append(f'''
<text x="28" y="{y + 12}" font-family="{MONO}" font-size="11" fill="{ICE}">{esc(r["name"][:22])}</text>
<rect x="210" y="{y + 1}" width="220" height="14" fill="{PANEL}"/>
{bar}
<text x="446" y="{y + 13}" font-family="{MONO}" font-size="11" fill="{SKY}">{esc(value)}</text>
<text x="552" y="{y + 13}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{SLATE}">{esc(dash(_short_date(r.get("pushed_at"))))}</text>
''')
        active = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)[:3]
        lines = " · ".join(r["name"] for r in active)
        metric_label = "STARS · OWNED NON-FORK REPOSITORIES" if peak else "PUSH RECENCY · 90D WINDOW · STAR COUNTS SHOWN"
    else:
        lines = "unavailable"
        metric_label = "NO VERIFIED REPOSITORY DATA"
        rows.append(
            f'<text x="290" y="200" text-anchor="middle" font-family="{MONO}" '
            f'font-size="13" fill="{SLATE}">repository data unavailable — will retry</text>'
        )
    body = f'''
<text x="28" y="36" font-family="{DISPLAY}" font-size="28" fill="{ICE}">REPOSITORY ACTIVITY</text>
<text x="28" y="56" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{CYAN}">{metric_label}</text>
{"".join(rows)}
<text x="28" y="378" font-family="{MONO}" font-size="9" fill="{SLATE}">MOST RECENTLY PUSHED: {esc(lines[:70])}</text>
<text x="28" y="398" font-family="{MONO}" font-size="9" fill="{SLATE}">SNAPSHOT {esc(_stamp(snapshot))} &#183; SOURCE: REST REPOSITORIES</text>
'''
    return _shell(580, 420, "Repository activity by stars or push recency and last update", body)
