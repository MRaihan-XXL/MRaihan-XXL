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


def _repo_int(value) -> int | None:
    n = as_int(value)
    return max(0, n) if n is not None else None


def valid_repos(raw) -> list[dict] | None:
    """Normalize public repository metadata, rejecting private/internal repos."""
    if not isinstance(raw, list):
        return None
    repos = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        # Defence in depth: the public endpoint never returns private repos,
        # but reject them explicitly if a payload ever contains one.
        if item.get("private") is True or item.get("visibility") in ("private", "internal"):
            continue
        name = as_str(item.get("name"))
        pushed = as_str(item.get("pushed_at"))
        created = as_str(item.get("created_at"))
        if not (name and pushed and created):
            continue
        key = name.casefold()
        if key in seen:
            continue
        seen.add(key)
        repo_id = item.get("id")
        if isinstance(repo_id, bool) or not isinstance(repo_id, int):
            repo_id = None
        topics = []
        if isinstance(item.get("topics"), list):
            for topic in item["topics"]:
                if isinstance(topic, str) and topic.strip():
                    topics.append(topic.strip().lower())
        updated = as_str(item.get("updated_at")) or pushed
        repos.append(
            {
                "id": repo_id,
                "name": name,
                "full_name": as_str(item.get("full_name")) or f"MRaihan-XXL/{name}",
                "url": f"https://github.com/MRaihan-XXL/{name}",
                "description": " ".join((as_str(item.get("description")) or "").split()),
                "language": as_str(item.get("language")),
                "topics": topics[:20],
                "fork": bool(item.get("fork")),
                "archived": bool(item.get("archived")),
                "stars": _repo_int(item.get("stargazers_count")),
                "forks": _repo_int(item.get("forks_count")),
                "open_issues": _repo_int(item.get("open_issues_count")),
                "homepage": as_str(item.get("homepage")) if str(item.get("homepage") or "").startswith(("http://", "https://")) else "",
                "default_branch": as_str(item.get("default_branch")) or "main",
                "pushed_at": pushed,
                "updated_at": updated,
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
