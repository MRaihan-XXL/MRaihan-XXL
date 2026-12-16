#!/usr/bin/env python3
"""Render live SVG cards for the profile README.

Outputs (auto-refreshed by .github/workflows/live-profile.yml every 5 minutes):
  - assets/work-hours.svg   : push-activity heatmap, hour x weekday, WIB (UTC+7)
  - assets/live-repos.svg   : most recently pushed repositories
  - assets/about-print.svg  : auto-read status from real repository activity
  - assets/live-card.svg    : DB-style radar driven by real GitHub metrics

The Developer Intelligence cards are produced by collect_analytics.py +
render_intelligence.py + render_hero.py (same workflow, same snapshot).

Stdlib only. Data: GitHub REST + GraphQL APIs.
"""
from __future__ import annotations

import html
import json
import math
import os
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

USER = "MRaihan-XXL"
API = "https://api.github.com"
WIB = timezone(timedelta(hours=7))
ASSETS = Path(__file__).resolve().parents[2] / "assets"

PALETTE = ["#161b22", "#12305f", "#17457f", "#1f6feb", "#4493f8", "#58a6ff", "#79c0ff"]
LANG_COLORS = {
    "PHP": "#4f5d95",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Python": "#3572a5",
    "C++": "#f34b7d",
    "C": "#555555",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Docker": "#2496ed",
    "Java": "#b07219",
    "Shell": "#89e051",
}
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def api_get(path: str, params: str = "") -> object:
    url = f"{API}{path}" + (f"?{params}" if params else "")
    headers = {
        "User-Agent": "live-profile-render",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as resp:
        return json.load(resp)


def graphql(query: str, variables: dict) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required for contribution metrics")
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = Request(
        f"{API}/graphql",
        data=payload,
        headers={
            "User-Agent": "live-profile-render",
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urlopen(req, timeout=30) as resp:
        result = json.load(resp)
    if result.get("errors"):
        raise RuntimeError(f"GraphQL errors: {result['errors']}")
    return result.get("data") or {}


def fetch_recent_messages(history: list[tuple[str, int]], limit: int = 3) -> list[str]:
    """Real commit subjects from the user's most-active repositories."""
    messages: list[str] = []
    for name, _ in history:
        try:
            commits = api_get(f"/repos/{USER}/{name}/commits", f"author={USER}&per_page=5")
        except HTTPError as exc:
            print(f"warning: commits unavailable for {name}: {exc.code}")
            continue
        for commit in commits:
            line = " ".join(commit["commit"]["message"].splitlines()[0].split())[:62]
            if line and line not in messages:
                messages.append(line)
        if len(messages) >= limit:
            break
    return messages[:limit]


def fetch_metrics(repos: list[dict], events: list[dict]) -> dict:
    query = """
    query($login:String!) {
      user(login:$login) {
        repositoriesContributedTo(first:20, contributionTypes:[COMMIT]) {
          nodes { name owner { login } }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
          commitContributionsByRepository(maxRepositories:20) {
            repository { name owner { login } }
            contributions { totalCount }
          }
        }
      }
    }
    """
    user = graphql(query, {"login": USER})["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    streak = current = 0
    for count in days:
        current = current + 1 if count > 0 else 0
        streak = max(streak, current)

    profile = api_get(f"/users/{USER}")
    languages = Counter(r.get("language") or "Other" for r in repos)

    external = [
        f'{n["owner"]["login"]}/{n["name"]}'
        for n in user["repositoriesContributedTo"]["nodes"]
        if n["owner"]["login"].lower() != USER.lower()
    ][:4]
    history = sorted(
        cc["commitContributionsByRepository"],
        key=lambda c: c["contributions"]["totalCount"],
        reverse=True,
    )[:4]
    history = [(c["repository"]["name"], c["contributions"]["totalCount"]) for c in history]

    active_days = sum(1 for count in days if count > 0)
    month_totals: dict[str, int] = {}
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            month = day["date"][:7]
            month_totals[month] = month_totals.get(month, 0) + day["contributionCount"]
    busiest = max(month_totals, key=month_totals.get) if month_totals else ""
    busiest_month = datetime.strptime(busiest, "%Y-%m").strftime("%b") if busiest else "—"
    external_count = len(
        [
            n for n in user["repositoriesContributedTo"]["nodes"]
            if n["owner"]["login"].lower() != USER.lower()
        ]
    )

    latest = max(repos, key=lambda r: r["pushed_at"]) if repos else None
    if latest:
        last_dt = datetime.fromisoformat(latest["pushed_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - last_dt).days
        status = "ACTIVE" if age <= 7 else "STEADY" if age <= 30 else "QUIET"
        building = (latest["name"], latest.get("language") or "—")
        last_push = last_dt.strftime("%b %d, %Y")
    else:
        status, building, last_push = "UNKNOWN", ("—", "—"), "—"

    messages = fetch_recent_messages(history)
    if not messages:
        # Events API no longer carries commit payloads — fall back to real push targets.
        for event in events:
            repo_name = event.get("repo", "").split("/")[-1]
            line = f"pushed to {repo_name}"
            if repo_name and line not in messages:
                messages.append(line)
        messages = messages[:3]

    return {
        "contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "repos": profile["public_repos"],
        "followers": profile["followers"],
        "streak": streak,
        "languages": languages.most_common(6),
        "external": external,
        "history": history,
        "building": building,
        "status": status,
        "last_push": last_push,
        "messages": messages[:3],
        "active_days": active_days,
        "busiest_month": busiest_month,
        "external_count": external_count,
    }


def fetch_push_events() -> list[dict]:
    """Public events of the user (max 3 pages x 100), filtered to pushes."""
    events: list[dict] = []
    for page in (1, 2, 3):
        batch = api_get(f"/users/{USER}/events/public", f"per_page=100&page={page}")
        events.extend(batch)
        if len(batch) < 100:
            break
    return [e for e in events if e.get("type") == "PushEvent"]


def fetch_repos() -> list[dict]:
    repos = api_get(f"/users/{USER}/repos", "per_page=100&sort=pushed")
    # Exclude the profile repo itself (this workflow keeps updating it).
    return [r for r in repos if r["name"] != USER]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def short_date(iso: str) -> str:
    """Stable absolute date — no wall-clock text, so the SVG only changes on real data changes."""
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return dt.strftime("%b %d, %Y")


def render_work_hours(events: list[dict]) -> str:
    counts = [[0] * 24 for _ in range(7)]  # [weekday][hour] in WIB
    total = 0
    for event in events:
        ts = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00")).astimezone(WIB)
        counts[ts.weekday()][ts.hour] += 1
        total += 1

    max_count = max(max(row) for row in counts) or 1
    peak_day = peak_hour = 0
    if total:
        peak_flat = max(
            (counts[d][h], d, h) for d in range(7) for h in range(24)
        )
        _, peak_day, peak_hour = peak_flat

    def color(count: int) -> str:
        if count == 0:
            return PALETTE[0]
        idx = 1 + min(5, int((count / max_count) * 5.999))
        return PALETTE[idx]

    width, height = 920, 340
    x0, y0, cw, ch, gap_x, gap_y = 76, 108, 30, 20, 2, 4
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'aria-label="Push activity by hour and weekday, last 90 days, WIB">',
        f'<rect width="{width}" height="{height}" rx="16" fill="#0d1117"/>',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="15" '
        f'fill="none" stroke="#1f6feb" stroke-opacity="0.45" stroke-width="2"/>',
        f'<text x="{width / 2}" y="42" text-anchor="middle" font-family="{FONT}" '
        f'font-size="21" font-weight="700" fill="#58a6ff" letter-spacing="2">'
        f'&#9201; PUSH ACTIVITY &#8212; LAST 90 DAYS (WIB)</text>',
        f'<text x="{width / 2}" y="68" text-anchor="middle" font-family="{FONT}" '
        f'font-size="13" fill="#8b949e">based on your public push timestamps &#183; '
        f'auto-sync every 5 minutes</text>',
    ]

    # hour labels (every 3 hours)
    for hour in range(0, 24, 3):
        cx = x0 + hour * (cw + gap_x) + cw / 2
        parts.append(
            f'<text x="{cx:.0f}" y="94" text-anchor="middle" font-family="{FONT}" '
            f'font-size="11" fill="#484f58">{hour:02d}</text>'
        )

    # grid
    for day in range(7):
        cy = y0 + day * (ch + gap_y)
        parts.append(
            f'<text x="{x0 - 14}" y="{cy + ch - 5}" text-anchor="end" font-family="{FONT}" '
            f'font-size="12" fill="#8b949e">{DAYS[day]}</text>'
        )
        for hour in range(24):
            cx = x0 + hour * (cw + gap_x)
            parts.append(
                f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="4" '
                f'fill="{color(counts[day][hour])}"/>'
            )

    # legend
    legend_y = y0 + 7 * (ch + gap_y) + 18
    parts.append(f'<text x="{x0}" y="{legend_y + 11}" font-family="{FONT}" font-size="11" fill="#484f58">less</text>')
    for i, shade in enumerate(PALETTE):
        parts.append(
            f'<rect x="{x0 + 34 + i * 16}" y="{legend_y}" width="12" height="12" rx="3" fill="{shade}"/>'
        )
    parts.append(
        f'<text x="{x0 + 34 + len(PALETTE) * 16 + 6}" y="{legend_y + 11}" '
        f'font-family="{FONT}" font-size="11" fill="#484f58">more</text>'
    )

    if total:
        footer = (
            f"peak: {DAYS[peak_day]} {peak_hour:02d}:00&#8211;{(peak_hour + 1) % 24:02d}:00 WIB &#183; "
            f"{total} pushes in the window"
        )
    else:
        footer = "no pushes in the last 90 days &#183; go power up!"
    parts.append(
        f'<text x="{width / 2}" y="{height - 34}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="13" font-weight="600" fill="#79c0ff">{footer}</text>'
    )
    parts.append(
        f'<text x="{width / 2}" y="{height - 14}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="10" fill="#484f58">auto-generated from GitHub API &#183; github-actions[bot]</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def render_live_repos(repos: list[dict]) -> str:
    width, row_h = 920, 36
    header_h = 100
    height = header_h + len(repos) * row_h + 46
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="Recently updated repositories">',
        f'<rect width="{width}" height="{height}" rx="16" fill="#0d1117"/>',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="15" '
        f'fill="none" stroke="#1f6feb" stroke-opacity="0.45" stroke-width="2"/>',
        f'<text x="{width / 2}" y="42" text-anchor="middle" font-family="{FONT}" '
        f'font-size="21" font-weight="700" fill="#58a6ff" letter-spacing="2">'
        f'&#128230; REPOSITORIES &#8212; LIVE FEED</text>',
        f'<text x="{width / 2}" y="68" text-anchor="middle" font-family="{FONT}" '
        f'font-size="13" fill="#8b949e">sorted by last push &#183; new repos appear here '
        f'automatically &#183; auto-sync every 5 minutes</text>',
    ]

    if not repos:
        parts.append(
            f'<text x="{width / 2}" y="{header_h + 40}" text-anchor="middle" '
            f'font-family="{FONT}" font-size="15" fill="#8b949e">no repos found</text>'
        )
    else:
        parts.append(
            f'<line x1="30" y1="{header_h - 10}" x2="{width - 30}" y2="{header_h - 10}" '
            f'stroke="#21262d" stroke-width="1.5"/>'
        )

    for i, repo in enumerate(repos):
        y = header_h + i * row_h
        if i % 2 == 0:
            parts.append(
                f'<rect x="20" y="{y - 4}" width="{width - 40}" height="{row_h - 4}" rx="8" '
                f'fill="#161b22" fill-opacity="0.55"/>'
            )
        baseline = y + 20
        raw_name = repo["name"]
        if len(raw_name) > 44:
            raw_name = raw_name[:42] + "..."
        name = esc(raw_name)
        fork_mark = " (fork)" if repo.get("fork") else ""
        parts.append(
            f'<text x="36" y="{baseline}" font-family="{FONT}" font-size="12" fill="#484f58">'
            f'{i + 1:02d}</text>'
        )
        parts.append(
            f'<text x="70" y="{baseline}" font-family="{FONT}" font-size="15" '
            f'font-weight="600" fill="#c9d1d9">{name}{fork_mark}</text>'
        )
        lang = repo.get("language") or ""
        lang_color = LANG_COLORS.get(lang, "#8b949e")
        lang_label = esc(lang) if lang else "&#8212;"
        parts.append(
            f'<circle cx="560" cy="{baseline - 5}" r="6" fill="{lang_color}"/>'
            f'<text x="574" y="{baseline}" font-family="{FONT}" font-size="13" '
            f'fill="#79c0ff">{lang_label}</text>'
        )
        stars = repo.get("stargazers_count", 0)
        parts.append(
            f'<text x="710" y="{baseline}" font-family="{FONT}" font-size="13" '
            f'fill="#39c5ff">&#9733; {stars}</text>'
        )
        parts.append(
            f'<text x="{width - 36}" y="{baseline}" text-anchor="end" font-family="{FONT}" '
            f'font-size="13" fill="#58a6ff">{esc(short_date(repo["pushed_at"]))}</text>'
        )

    parts.append(
        f'<text x="{width / 2}" y="{height - 16}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="10" fill="#484f58">auto-generated from GitHub API &#183; github-actions[bot]</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)





EDITORIAL_CSS = """<style><![CDATA[
@keyframes radarSpin { to { transform:rotate(360deg); } }
.sweep-arm { transform-origin:330px 356px; animation:radarSpin 9s linear infinite; }
@keyframes inkFade { 0%,100% { opacity:0.7; } 50% { opacity:1; } }
.ink { animation:inkFade 5s cubic-bezier(0.32,0.72,0,1) infinite; }
]]></style>"""

DISPLAY_FONT = "Impact, 'Bahnschrift Condensed', 'Haettenschweiler', sans-serif"
MONO_FONT = "'Courier New', Courier, monospace"
SERIF_FONT = "Georgia, 'Times New Roman', serif"


def render_live_card(m: dict) -> str:
    """One editorial stat card: DB-style radar + live numbers, no duplicated radar."""
    width, height = 940, 740
    cx, cy, radius = 330, 356, 186
    axes = [
        ("POWER", m["contributions"], 600),
        ("BLAST ATK", m["commits"], 600),
        ("STRIKE ATK", m["prs"], 20),
        ("BLAST DEF", m["repos"], 20),
        ("STRIKE DEF", m["issues"], 20),
        ("HEALTH", m["streak"], 30),
    ]

    def point(i: int, r: float) -> tuple[float, float]:
        angle = math.radians(-90 + 60 * i)
        return cx + r * math.cos(angle), cy + r * math.sin(angle)

    def polygon(r: float) -> str:
        return " ".join(f"{px:.1f},{py:.1f}" for px, py in (point(i, r) for i in range(6)))

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="Live GitHub numbers and one Dragon Ball style radar">',
        "<defs>",
        '<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.3" fill="#39c5ff" opacity="0.2"/></pattern>',
        EDITORIAL_CSS,
        "</defs>",
        f'<rect width="{width}" height="{height}" fill="#080b12"/>',
        f'<rect width="{width}" height="{height}" fill="url(#dots)"/>',
        f'<rect x="2" y="2" width="{width - 4}" height="{height - 4}" fill="none" '
        f'stroke="#58a6ff" stroke-width="2"/>',
        f'<text x="32" y="58" font-family="{DISPLAY_FONT}" font-size="36" fill="#e6f1ff">DEVELOPER INTELLIGENCE</text>',
        f'<text x="908" y="56" text-anchor="end" font-family="{MONO_FONT}" font-size="12" '
        f'letter-spacing="2" fill="#39c5ff">AUTO-READ / 5 MIN</text>',
        f'<text x="32" y="84" font-family="{SERIF_FONT}" font-size="17" font-style="italic" '
        f'fill="#8b949e">six metrics, pulled from your own history</text>',
        f'<rect x="32" y="100" width="876" height="3" fill="#39c5ff"/>',
        f'<circle cx="{cx}" cy="{cy}" r="230" fill="#0a1220"/>',
    ]
    for ring in (0.25, 0.5, 0.75, 1.0):
        parts.append(
            f'<polygon points="{polygon(radius * ring)}" fill="none" stroke="#1f4a8c" '
            f'stroke-width="1.5" stroke-opacity="0.9"/>'
        )
    for i in range(6):
        px, py = point(i, radius)
        parts.append(
            f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" '
            f'stroke="#1f4a8c" stroke-width="1.5"/>'
        )
    scaled = [point(i, radius * min(1.0, (value / cap) ** 0.62)) for i, (_, value, cap) in enumerate(axes)]
    data_points = " ".join(f"{px:.1f},{py:.1f}" for px, py in scaled)
    parts.append(
        f'<polygon class="ink" points="{data_points}" fill="#1f6feb" fill-opacity="0.45" '
        f'stroke="#39c5ff" stroke-width="3"/>'
    )
    vx, vy = point(0, radius)
    parts.append(
        f'<g class="sweep-arm"><line x1="{cx}" y1="{cy}" x2="{vx:.1f}" y2="{vy:.1f}" '
        f'stroke="#58a6ff" stroke-width="2" opacity="0.7"/></g>'
    )
    for i, (label, value, _) in enumerate(axes):
        lx, ly = point(i, radius + 34)
        anchor = "middle" if abs(lx - cx) < 24 else ("start" if lx > cx else "end")
        parts.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" font-family="{MONO_FONT}" '
            f'font-size="11" fill="#39c5ff">{label}</text>'
        )
        parts.append(
            f'<text x="{lx:.1f}" y="{ly + 22:.1f}" text-anchor="{anchor}" font-family="{DISPLAY_FONT}" '
            f'font-size="24" fill="#e6f1ff">{value}</text>'
        )

    for i, (label, value, cap) in enumerate(axes):
        y = 148 + i * 76
        parts.append(
            f'<text x="620" y="{y}" font-family="{MONO_FONT}" font-size="13" '
            f'letter-spacing="1" fill="#39c5ff">{label}</text>'
        )
        parts.append(
            f'<text x="908" y="{y + 4}" text-anchor="end" font-family="{DISPLAY_FONT}" '
            f'font-size="32" fill="#e6f1ff">{value}</text>'
        )
        parts.append(
            f'<rect x="620" y="{y + 14}" width="288" height="3" fill="#12233f"/>'
            f'<rect x="620" y="{y + 14}" width="{max(4, min(1.0, (value / cap) ** 0.62) * 288):.1f}" '
            f'height="3" fill="#39c5ff"/>'
        )
    extra = [
        ("ACTIVE DAYS", m["active_days"]),
        ("BUSIEST MONTH", m["busiest_month"]),
        ("OTHER REPOS", m["external_count"]),
    ]
    for i, (label, value) in enumerate(extra):
        y = 600 + i * 34
        parts.append(
            f'<text x="620" y="{y}" font-family="{MONO_FONT}" font-size="12" fill="#39c5ff">{label}</text>'
            f'<text x="908" y="{y}" text-anchor="end" font-family="{DISPLAY_FONT}" '
            f'font-size="22" fill="#e6f1ff">{value}</text>'
        )
    parts.append(
        f'<text x="32" y="720" font-family="{MONO_FONT}" font-size="10" fill="#8b949e">'
        f'GITHUB REST + GRAPHQL &#183; AUTO-GENERATED BY REY</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def render_about_print(m: dict) -> str:
    """Auto-read identity card in the same ink-and-paper language as the rest."""
    width, height = 940, 660
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="Auto-read status on a printed sheet">',
        "<defs>",
        '<pattern id="halftone" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.3" fill="#39c5ff" opacity="0.22"/></pattern>',
        "</defs>",
        f'<rect width="{width}" height="{height}" fill="#080b12"/>',
        f'<rect width="{width}" height="{height}" fill="url(#halftone)"/>',
        f'<rect x="32" y="30" width="876" height="600" fill="#0d1424" stroke="#58a6ff" stroke-width="4"/>',
        f'<rect x="42" y="40" width="856" height="580" fill="none" stroke="#58a6ff" '
        f'stroke-opacity="0.4" stroke-width="1.5"/>',
        f'<text x="64" y="92" font-family="{DISPLAY_FONT}" font-size="40" fill="#e6f1ff">STATUS / AUTO-READ</text>',
        f'<text x="876" y="90" text-anchor="end" font-family="{MONO_FONT}" font-size="11" '
        f'letter-spacing="2" fill="#79c0ff">REPOS &#183; HISTORY &#183; COLLAB</text>',
        f'<rect x="64" y="106" width="812" height="4" fill="#39c5ff"/>',
        f'<text x="64" y="138" font-family="{SERIF_FONT}" font-size="17" font-style="italic" '
        f'fill="#9fb7d8">what the repositories say about you right now</text>',
        f'<text x="64" y="204" font-family="{MONO_FONT}" font-size="13" fill="#39c5ff">STATUS</text>',
        f'<text x="64" y="256" font-family="{DISPLAY_FONT}" font-size="52" fill="#e6f1ff">{esc(m["status"])}</text>',
        f'<text x="470" y="140" font-family="{MONO_FONT}" font-size="12" fill="#8b949e">'
        f'LAST PUSH &#183; {esc(m["last_push"])}</text>',
        f'<text x="64" y="310" font-family="{MONO_FONT}" font-size="13" fill="#39c5ff">BUILDING NOW</text>',
        f'<text x="64" y="342" font-family="{DISPLAY_FONT}" font-size="26" fill="#e6f1ff">{esc(m["building"][0])}</text>',
        f'<text x="64" y="368" font-family="{MONO_FONT}" font-size="12" fill="#8b949e">'
        f'{esc(m["building"][1])}</text>',
        f'<text x="64" y="392" font-family="{MONO_FONT}" font-size="13" fill="#39c5ff">FROM COMMIT HISTORY</text>',
    ]
    for i, message in enumerate(m["messages"]):
        y = 422 + i * 28
        parts.append(
            f'<text x="64" y="{y}" font-family="{MONO_FONT}" font-size="12" fill="#b9d4f2">'
            f'&#8226; {esc(message[:46])}</text>'
        )
    parts.append(
        f'<text x="500" y="170" font-family="{MONO_FONT}" font-size="13" fill="#39c5ff">'
        f'TOP REPOS BY COMMITS</text>'
    )
    peak = max((count for _, count in m["history"]), default=1) or 1
    for i, (name, count) in enumerate(m["history"]):
        y = 204 + i * 40
        parts.append(
            f'<text x="500" y="{y}" font-family="{MONO_FONT}" font-size="13" fill="#e6f1ff">{esc(name[:24])}</text>'
            f'<text x="876" y="{y}" text-anchor="end" font-family="{DISPLAY_FONT}" font-size="22" '
            f'fill="#e6f1ff">{count}</text>'
            f'<rect x="500" y="{y + 8}" width="376" height="3" fill="#1a2f4a"/>'
            f'<rect x="500" y="{y + 8}" width="{max(4, count / peak * 376):.1f}" height="3" fill="#39c5ff"/>'
        )
    parts.append(
        f'<text x="500" y="400" font-family="{MONO_FONT}" font-size="13" fill="#39c5ff">'
        f'COLLABORATING &#8212; OTHER REPOS</text>'
    )
    for i, name in enumerate(m["external"]):
        y = 432 + i * 30
        parts.append(
            f'<text x="500" y="{y}" font-family="{MONO_FONT}" font-size="12" fill="#b9d4f2">'
            f'&#8226; {esc(name[:38])}</text>'
        )
    parts.append(
        f'<text x="64" y="600" font-family="{MONO_FONT}" font-size="10" fill="#8b949e">'
        f'auto-read from repositories, contribution history &amp; public events &#183; {m["active_days"]} active days</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)







def main() -> None:
    events = fetch_push_events()
    all_repos = fetch_repos()
    repos = all_repos[:8]
    metrics = fetch_metrics(all_repos, events)
    ASSETS.mkdir(parents=True, exist_ok=True)

    outputs = {
        "work-hours.svg": render_work_hours(events),
        "live-repos.svg": render_live_repos(repos),
        "about-print.svg": render_about_print(metrics),
        "live-card.svg": render_live_card(metrics),
    }
    for filename, svg in outputs.items():
        (ASSETS / filename).write_text(svg, encoding="utf-8")
        print(f"wrote                : {ASSETS / filename}")
    print(f"push events analyzed : {len(events)}")
    print(f"repos rendered       : {len(repos)}")
    print(f"metrics              : {metrics['contributions']} contributions, "
          f"{metrics['commits']} commits, streak {metrics['streak']}")


if __name__ == "__main__":
    main()
