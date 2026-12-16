"""Pure metric calculations over validated contribution days and repositories.

Every function returns None when the input is insufficient — never a fabricated
zero. Windows are counted in UTC from the newest contribution day.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def current_streak(days: list[dict] | None) -> int | None:
    if not days:
        return None
    ordered = sorted(days, key=lambda d: d["date"], reverse=True)
    # GitHub's calendar may include today with 0; grace one empty day.
    if ordered[0]["count"] == 0 and len(ordered) > 1:
        ordered = ordered[1:]
    n = 0
    for day in ordered:
        if day["count"] > 0:
            n += 1
        else:
            break
    return n


def longest_streak(days: list[dict] | None) -> int | None:
    if not days:
        return None
    best = run = 0
    for day in sorted(days, key=lambda d: d["date"]):
        run = run + 1 if day["count"] > 0 else 0
        best = max(best, run)
    return best


def window_sum(days: list[dict] | None, length: int, offset: int = 0) -> int | None:
    """Sum of the last `length` days; offset=length gives the preceding window."""
    if not days:
        return None
    ordered = sorted(days, key=lambda d: d["date"], reverse=True)
    slice_ = ordered[offset : offset + length]
    if not slice_ or len(slice_) < length:
        return None
    return sum(d["count"] for d in slice_)


def active_days(days: list[dict] | None, length: int | None = None) -> int | None:
    if not days:
        return None
    ordered = sorted(days, key=lambda d: d["date"], reverse=True)
    chosen = ordered[:length] if length else ordered
    if length and len(chosen) < length:
        return None
    return sum(1 for d in chosen if d["count"] > 0)


def busiest_weekday(days: list[dict] | None) -> dict | None:
    if not days:
        return None
    totals = Counter()
    for day in days:
        try:
            weekday = datetime.strptime(day["date"], "%Y-%m-%d").weekday()
        except ValueError:
            continue
        totals[weekday] += day["count"]
    if not totals or max(totals.values()) == 0:
        return None
    idx, count = totals.most_common(1)[0]
    return {"name": WEEKDAYS[idx], "contributions": count}


def daily_series(days: list[dict] | None, length: int = 90) -> list[dict] | None:
    if not days:
        return None
    ordered = sorted(days, key=lambda d: d["date"], reverse=True)[:length]
    if not ordered:
        return None
    return list(reversed(ordered))


def last_push(repos: list[dict] | None) -> dict | None:
    if not repos:
        return None
    latest = max(repos, key=lambda r: r["pushed_at"])
    try:
        pushed = datetime.fromisoformat(latest["pushed_at"].replace("Z", "+00:00"))
    except ValueError:
        return None
    age_days = (datetime.now(timezone.utc) - pushed).days
    status = "ACTIVE" if age_days <= 7 else "STEADY" if age_days <= 30 else "QUIET"
    return {
        "repo": latest["name"],
        "language": latest["language"],
        "pushed_at": latest["pushed_at"],
        "age_days": age_days,
        "status": status,
    }


def language_shares(rows: list[dict] | None) -> list[dict] | None:
    if not rows:
        return None
    total = sum(r["bytes"] for r in rows)
    if total <= 0:
        return None
    return [
        {"name": r["name"], "bytes": r["bytes"], "share": round(r["bytes"] / total, 4)}
        for r in rows[:8]
    ]


def timeline(repos: list[dict] | None, limit: int = 6) -> list[dict] | None:
    """Repository creation milestones — no invented 'first commit' claims."""
    if not repos:
        return None
    rows = sorted(repos, key=lambda r: r["created_at"])[:limit]
    return [
        {
            "name": r["name"],
            "created_at": r["created_at"],
            "year": r["created_at"][:4],
            "language": r["language"],
        }
        for r in rows
    ]
