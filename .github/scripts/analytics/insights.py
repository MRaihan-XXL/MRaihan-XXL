"""Evidence-based insight generation.

Every note carries its period, source metrics, method and the snapshot
timestamp. Insufficient data produces an honest message instead of a guess.
"""
from __future__ import annotations

from . import trends


def _note(text: str, period: str, method: str, metric: str, stamp: str, status: str = "available") -> dict:
    return {
        "text": text,
        "period": period,
        "method": method,
        "metric": metric,
        "timestamp": stamp,
        "status": status,
    }


def build(snapshot: dict) -> list[dict]:
    light = snapshot.get("light") or {}
    heavy = snapshot.get("heavy") or {}
    stamp = snapshot.get("generated_at") or "unknown"
    notes: list[dict] = []

    d30 = light.get("contributions_30d")
    prev30 = light.get("prev_30d")
    delta = trends.pct_delta(d30, prev30)
    if d30 is not None and prev30 is not None and delta is not None:
        if prev30 <= 20:
            change = d30 - prev30
            direction = "up" if change > 0 else "down" if change < 0 else "unchanged"
            sentence = (
                f"The last 30 days recorded {d30} contributions, {direction} by "
                f"{abs(change)} from the previous 30 days ({prev30})."
            )
        else:
            phrase = "higher than" if delta > 0 else "lower than" if delta < 0 else "level with"
            sentence = (
                f"Contributions in the last 30 days ({d30}) are {phrase} "
                f"the previous 30 days ({prev30}): {trends.label(delta)}."
            )
        notes.append(
            _note(
                sentence,
                "30 days vs previous 30 days",
                "GraphQL contribution calendar, UTC, 30-day windows",
                f"contributions_30d={d30}; prev_30d={prev30}",
                stamp,
            )
        )
    elif d30 is not None:
        notes.append(
            _note(
                f"The last 30 days contain {d30} contributions; no comparable prior window was available.",
                "30 days",
                "GraphQL contribution calendar, UTC",
                f"contributions_30d={d30}",
                stamp,
                "partial",
            )
        )

    weekday = light.get("busiest_weekday")
    if isinstance(weekday, dict):
        notes.append(
            _note(
                f"{weekday['name']} is the most active weekday across the available contribution calendar ({weekday['contributions']} contributions).",
                "365 days",
                "Sum of contribution counts grouped by UTC weekday",
                f"busiest_weekday={weekday['name']}; count={weekday['contributions']}",
                stamp,
            )
        )

    langs = heavy.get("languages") or []
    if langs:
        top = langs[0]
        share = round(top.get("share", 0) * 100)
        notes.append(
            _note(
                f"{top['name']} accounts for {share}% of measured code bytes across {heavy.get('language_repo_count', 'the sampled')} public repositories. Code volume is not expertise.",
                "last daily language refresh",
                "GitHub languages API, byte totals on owned non-fork repositories",
                f"language={top['name']}; share={share}%; repos={heavy.get('language_repo_count')}",
                heavy.get("fetched_at") or stamp,
            )
        )

    push = light.get("last_push")
    if isinstance(push, dict):
        notes.append(
            _note(
                f"Most recently pushed repository: {push['repo']} ({push['language'] or 'language not reported'}), {push['age_days']} days ago at the snapshot time.",
                "latest public push",
                "REST repositories list sorted by pushed_at; age in UTC",
                f"repo={push['repo']}; pushed_at={push['pushed_at']}",
                stamp,
            )
        )

    active = light.get("active_days_365")
    if isinstance(active, int):
        notes.append(
            _note(
                f"Active days in the available calendar: {active}. Consistency is counted as days with at least one contribution.",
                "365 days",
                "GraphQL contribution calendar, UTC",
                f"active_days_365={active}",
                stamp,
            )
        )

    if not notes:
        notes.append(
            _note(
                "Not enough verified data to generate an insight. The next successful refresh will try again.",
                "current snapshot",
                "No source metric available",
                "insufficient data",
                stamp,
                "insufficient",
            )
        )
    return notes[:5]
