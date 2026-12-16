"""Atomic snapshot persistence with last-success tracking and staleness checks."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PATH = ROOT / "generated" / "snapshot.json"
_TMP = PATH.with_name("snapshot.json.tmp")


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_time(value) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def age_seconds(snapshot: dict | None, key: str = "generated_at") -> float | None:
    if not isinstance(snapshot, dict):
        return None
    stamp = parse_time(snapshot.get(key))
    if stamp is None:
        return None
    return (datetime.now(timezone.utc) - stamp).total_seconds()


def load() -> dict | None:
    """Never crash on a corrupt snapshot: caller can still run with missing data."""
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and "generated_at" in data else None


def save(snapshot: dict) -> None:
    """Write temp then rename so readers never see a partial file."""
    PATH.parent.mkdir(parents=True, exist_ok=True)
    _TMP.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(_TMP, PATH)
