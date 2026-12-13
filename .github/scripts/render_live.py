#!/usr/bin/env python3
"""Render live SVG cards for the profile README.

Outputs (auto-refreshed by .github/workflows/live-profile.yml every 6h):
  - assets/work-hours.svg : push-activity heatmap, hour x weekday, WIB (UTC+7)
  - assets/live-repos.svg : most recently pushed repositories

Stdlib only. Data: GitHub REST API (public events + public repos).
"""
from __future__ import annotations

import html
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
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
    return [r for r in repos if r["name"] != USER][:8]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def rel_time(iso: str) -> str:
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    seconds = (datetime.now(timezone.utc) - dt).total_seconds()
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{int(seconds // 60)}m ago"
    if seconds < 86400:
        return f"{int(seconds // 3600)}h ago"
    if seconds < 86400 * 30:
        return f"{int(seconds // 86400)}d ago"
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
        f'regenerated automatically every 6h</text>',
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
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts.append(
        f'<text x="{width / 2}" y="{height - 14}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="10" fill="#484f58">generated {stamp} &#183; github-actions[bot]</text>'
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
        f'automatically &#183; regenerated every 6h</text>',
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
            f'fill="#f0883e">&#9733; {stars}</text>'
        )
        parts.append(
            f'<text x="{width - 36}" y="{baseline}" text-anchor="end" font-family="{FONT}" '
            f'font-size="13" fill="#58a6ff">{esc(rel_time(repo["pushed_at"]))}</text>'
        )

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts.append(
        f'<text x="{width / 2}" y="{height - 16}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="10" fill="#484f58">generated {stamp} &#183; github-actions[bot]</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    events = fetch_push_events()
    repos = fetch_repos()
    ASSETS.mkdir(parents=True, exist_ok=True)

    hours_svg = render_work_hours(events)
    repos_svg = render_live_repos(repos)
    (ASSETS / "work-hours.svg").write_text(hours_svg, encoding="utf-8")
    (ASSETS / "live-repos.svg").write_text(repos_svg, encoding="utf-8")

    print(f"push events analyzed : {len(events)}")
    print(f"repos rendered       : {len(repos)}")
    print(f"wrote                : {ASSETS / 'work-hours.svg'}")
    print(f"wrote                : {ASSETS / 'live-repos.svg'}")


if __name__ == "__main__":
    main()
