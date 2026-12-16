"""Trend comparisons with honest handling of a zero baseline."""
from __future__ import annotations


def pct_delta(current: int | None, previous: int | None) -> float | None:
    """None = unavailable (not zero); 0.0 = genuinely unchanged."""
    if current is None or previous is None or previous == 0:
        return None
    return round((current - previous) / previous * 100, 1)


def label(delta: float | None) -> str:
    if delta is None:
        return "no baseline"
    if delta > 0:
        return f"+{delta:g}%"
    if delta < 0:
        return f"{delta:g}%"
    return "flat"


def direction(delta: float | None) -> str:
    if delta is None:
        return "flat"
    return "up" if delta > 0 else "down" if delta < 0 else "flat"
