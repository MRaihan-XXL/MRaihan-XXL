"""Data validation: reject malformed API payloads and distinguish zero from missing."""
from __future__ import annotations

from datetime import datetime


def as_int(value) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


def as_str(value) -> str | None:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def iso_date(value) -> bool:
    if not isinstance(value, str) or len(value) < 10:
        return False
    try:
        datetime.strptime(value[:10], "%Y-%m-%d")
        return True
    except ValueError:
        return False


def valid_days(raw) -> list[dict] | None:
    """Normalize GraphQL contributionDays: [{date, count}] sorted ascending."""
    if not isinstance(raw, list):
        return None
    days = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        date, count = item.get("date"), as_int(item.get("contributionCount"))
        if iso_date(date) and count is not None:
            days.append({"date": date[:10], "count": count})
    days.sort(key=lambda d: d["date"])
    return days or None


def valid_repos(raw) -> list[dict] | None:
    if not isinstance(raw, list):
        return None
    repos = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        name = as_str(item.get("name"))
        pushed = as_str(item.get("pushed_at"))
        created = as_str(item.get("created_at"))
        if name and pushed and created:
            repos.append(
                {
                    "name": name,
                    "full_name": as_str(item.get("full_name")) or f"MRaihan-XXL/{name}",
                    "language": as_str(item.get("language")),
                    "fork": bool(item.get("fork")),
                    "archived": bool(item.get("archived")),
                    "stars": as_int(item.get("stargazers_count")),
                    "pushed_at": pushed,
                    "created_at": created,
                }
            )
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    return repos or None


def valid_languages(raw) -> list[dict] | None:
    """Normalize /languages API object into [{name, bytes}] sorted by bytes."""
    if not isinstance(raw, dict):
        return None
    rows = []
    for name, size in raw.items():
        n = as_int(size)
        if as_str(name) and n is not None and n > 0:
            rows.append({"name": name.strip(), "bytes": n})
    rows.sort(key=lambda r: r["bytes"], reverse=True)
    return rows or None
