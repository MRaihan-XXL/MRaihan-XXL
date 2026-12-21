"""Light/heavy data collection with snapshot-based caching and safe fallback.

Light (every 5 minutes): contribution calendar + profile + repositories.
Heavy (about once daily): repository languages + PR/issue search totals.
A failed request never overwrites the last valid snapshot; values that are
unavailable render as missing (None), never as an invented zero.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from . import api, insights, metrics, snapshot, trends, validator

HEAVY_MAX_AGE = 20 * 60 * 60  # refresh at most once per 20 hours
HEAVY_FAILURE_BACKOFF = 60 * 60  # retry a failed heavy refresh at most hourly
DAYS = 365


def _cache(previous: dict | None, key: str, fallback):
    if not previous:
        return fallback
    return (previous.get("cache") or {}).get(key, fallback)


def _fingerprint(data: dict) -> str:
    """Data-only hash: timestamps are excluded so no-op runs create no commit."""
    payload = {k: v for k, v in data.items() if k not in ("generated_at", "last_success_at", "status")}
    freshness = payload.get("freshness")
    if isinstance(freshness, dict):
        payload["freshness"] = {
            source: (
                {k: v for k, v in info.items() if k != "updated_at"}
                if isinstance(info, dict)
                else info
            )
            for source, info in freshness.items()
        }
    notes = []
    for note in payload.get("insights") or []:
        notes.append({k: v for k, v in note.items() if k != "timestamp"})
    if "insights" in payload:
        payload["insights"] = notes
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def _collect_light() -> tuple[dict, bool]:
    """Return (metrics dict, ok) where ok means the core calendar was valid."""
    query = """
    query($login:String!) {
      user(login:$login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    raw = api.graphql(query, {"login": api.USER})
    days = None
    if isinstance(raw, dict):
        try:
            weeks = raw["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            days = validator.valid_days([d for w in weeks for d in w["contributionDays"]])
        except (KeyError, TypeError):
            days = None

    repos_raw = api.api_get_paginated(
        f"/users/{api.USER}/repos", {"sort": "pushed", "type": "owner"}
    )
    repos = validator.valid_repos(repos_raw)
    repos_ok = repos is not None
    # The profile repo is refreshed by this very workflow; its bot commits are not
    # evidence of what the developer is currently building.
    if repos is not None:
        repos = [r for r in repos if r["name"].lower() != api.USER.lower()]
    profile = api.api_get(f"/users/{api.USER}")
    public_repos = None
    if isinstance(profile, dict):
        public_repos = validator.as_int(profile.get("public_repos"))

    light = {
        "contributions": sum(d["count"] for d in days) if days else None,
        "contributions_30d": metrics.window_sum(days, 30),
        "contributions_90d": metrics.window_sum(days, 90),
        "contributions_365d": metrics.window_sum(days, 365),
        "prev_30d": metrics.window_sum(days, 30, offset=30),
        "delta_30d": trends.pct_delta(metrics.window_sum(days, 30), metrics.window_sum(days, 30, offset=30)),
        "commits_365d": None,  # GraphQL commit totals come from the legacy radar renderer
        "active_days_365": metrics.active_days(days, 365),
        "current_streak": metrics.current_streak(days),
        "longest_streak": metrics.longest_streak(days),
        "busiest_weekday": metrics.busiest_weekday(days),
        "daily_90d": metrics.daily_series(days, 90),
        "last_push": metrics.last_push(repos),
        "timeline": metrics.timeline(repos),
        "repos_public": public_repos,
        "repos_owned": len(repos) if repos_ok else None,
        "repos": repos,
        "repos_status": "ok" if repos_ok else "error",
        "repos_error": None if repos_ok else "repository API request failed",
        "days": days,
    }
    return light, days is not None


def _search_count(q: str) -> int | None:
    result = api.api_get("/search/issues", {"q": q, "per_page": 1})
    if not isinstance(result, dict):
        return None
    return validator.as_int(result.get("total_count"))


def _collect_heavy(repos: list[dict] | None) -> dict:
    today = datetime.now(timezone.utc).date()
    d30 = (today - timedelta(days=30)).isoformat()
    languages_rows: list[dict] = []
    sampled = 0
    for repo in (repos or [])[:12]:
        if repo["fork"] or repo["archived"]:
            continue
        raw = api.api_get(f"/repos/{api.USER}/{repo['name']}/languages")
        rows = validator.valid_languages(raw)
        if rows:
            sampled += 1
            languages_rows.extend(rows)

    # Merge duplicate language names across repositories.
    totals: dict[str, int] = {}
    for row in languages_rows:
        totals[row["name"]] = totals.get(row["name"], 0) + row["bytes"]
    merged = [{"name": k, "bytes": v} for k, v in totals.items()]
    merged.sort(key=lambda r: r["bytes"], reverse=True)

    return {
        "fetched_at": snapshot.utcnow(),
        "prs_opened_30d": _search_count(f"author:{api.USER} type:pr created:>={d30}"),
        "prs_merged_30d": _search_count(f"author:{api.USER} type:pr is:merged merged:>={d30}"),
        "issues_opened_30d": _search_count(f"author:{api.USER} type:issue created:>={d30}"),
        "issues_closed_30d": _search_count(f"author:{api.USER} type:issue is:closed closed:>={d30}"),
        "languages": metrics.language_shares(merged),
        "language_repo_count": sampled or None,
    }


def main(force_heavy: bool = False) -> None:
    previous = snapshot.load()
    light, core_ok = _collect_light()
    if not core_ok:
        # Total API failure: keep the last valid file untouched (no empty write).
        print("collect: core contribution data unavailable; preserving previous snapshot")
        if previous is None:
            print("collect: no previous snapshot either; nothing to preserve")
        return

    # Fall back to cached data for fields that failed this run.
    repos_failed = light.get("repos_status") == "error"
    repos_empty = light.get("repos") == []
    for key in ("repos", "days", "daily_90d", "last_push", "busiest_weekday", "timeline"):
        if light.get(key) is None:
            light[key] = _cache(previous, key, None)
    if repos_failed:
        cached_owned = _cache(previous, "repos_owned", None)
        if cached_owned is None and previous:
            cached_owned = (previous.get("light") or {}).get("repos_owned")
        light["repos_owned"] = cached_owned
        print("collect: warning: repository fetch failed; preserving cached repositories (stale)")
    if repos_empty:
        # A valid empty repository list is not an API failure; derived fields
        # must reflect the empty list instead of stale cached values.
        for key in ("last_push", "busiest_weekday", "timeline"):
            light[key] = None

    heavy = previous.get("heavy") if previous else None
    success_age = snapshot.age_seconds({"generated_at": (heavy or {}).get("fetched_at")}) if heavy else None
    last_attempt = _cache(previous, "heavy_attempt_at", None)
    if last_attempt is None and previous:
        prev_heavy_freshness = ((previous.get("freshness") or {}).get("heavy") or {})
        if isinstance(prev_heavy_freshness, dict):
            last_attempt = prev_heavy_freshness.get("last_attempt_at")
    attempt_age = snapshot.age_seconds({"generated_at": last_attempt})
    need_heavy = force_heavy or not heavy or success_age is None or success_age >= HEAVY_MAX_AGE
    if need_heavy and not force_heavy and attempt_age is not None and attempt_age < HEAVY_FAILURE_BACKOFF:
        need_heavy = False
        print("collect: heavy refresh in failure backoff; skipping")
    heavy_attempt_at = last_attempt
    if need_heavy:
        refreshed = _collect_heavy(light.get("repos"))
        attempt_at = snapshot.utcnow()
        if refreshed.get("languages") or refreshed.get("prs_opened_30d") is not None:
            heavy = refreshed
            heavy_attempt_at = refreshed.get("fetched_at") or attempt_at
        else:
            heavy_attempt_at = attempt_at
            print("collect: heavy refresh returned no data; keeping previous heavy cache (retry backoff)")

    now = snapshot.utcnow()
    prev_freshness = previous.get("freshness") if previous else None
    prev_repos_freshness = (
        prev_freshness.get("repositories")
        if isinstance(prev_freshness, dict) and isinstance(prev_freshness.get("repositories"), dict)
        else {}
    )
    if repos_failed:
        repo_freshness = {
            "status": "stale",
            "updated_at": prev_repos_freshness.get("updated_at") or (previous or {}).get("generated_at"),
            "error": light.get("repos_error") or "repository API request failed",
        }
    else:
        repo_freshness = {"status": "ok", "updated_at": now, "error": None}

    data = {
        "light": light,
        "heavy": heavy,
        "freshness": {
            "repositories": repo_freshness,
            "heavy": {
                "last_attempt_at": heavy_attempt_at,
                "last_success_at": (heavy or {}).get("fetched_at"),
            },
        },
        "cache": {
            "days": light.get("days"),
            "repos": light.get("repos"),
            "repos_owned": light.get("repos_owned"),
            "heavy_attempt_at": heavy_attempt_at,
        },
    }
    # Use the previous data timestamp so fingerprints stay stable across no-op runs.
    prior_stamp = previous.get("generated_at", "") if previous else ""
    data["insights"] = insights.build({"light": light, "heavy": heavy, "generated_at": prior_stamp})

    if previous and _fingerprint(data) == _fingerprint(previous):
        print("collect: data unchanged; no snapshot write (no-op)")
        return

    data["generated_at"] = now
    data["last_success_at"] = (
        now if not repos_failed else ((previous or {}).get("last_success_at") or now)
    )
    data["status"] = "ok" if light.get("daily_90d") and heavy and not repos_failed else "partial"
    for item in data["insights"]:
        item["timestamp"] = now
    snapshot.save(data)
    print(f"collect: snapshot written at {now} (status={data['status']}, heavy_refresh={need_heavy})")
