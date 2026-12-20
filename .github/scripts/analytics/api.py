"""GitHub REST + GraphQL client with retry/backoff and rate-limit awareness.

Failures return None (missing data), never zero. Rate-limit waits are capped so
the five-minute workflow cannot stall; the next run retries with the previous
valid snapshot still in place.
"""
from __future__ import annotations

import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"
USER = "MRaihan-XXL"
_RETRY_CODES = {403, 429, 500, 502, 503, 504}
_MAX_WAIT = 5.0


def token() -> str | None:
    value = os.environ.get("GITHUB_TOKEN")
    return value.strip() if value and value.strip() else None


def _wait_for(exc: HTTPError, attempt: int) -> None:
    """Bounded backoff; never blocks the workflow for a full rate-limit window."""
    wait = min(2.0 ** attempt, _MAX_WAIT)
    headers = exc.headers or {}
    if exc.code == 403 and headers.get("x-ratelimit-remaining") == "0":
        try:
            reset = float(headers.get("x-ratelimit-reset", 0))
            wait = min(max(0.0, reset - time.time()), _MAX_WAIT)
        except ValueError:
            pass
    elif exc.code == 429:
        try:
            wait = min(float(headers.get("Retry-After", wait)), _MAX_WAIT)
        except ValueError:
            pass
    if wait > 0:
        time.sleep(wait)


def _request(url: str, *, payload: dict | None = None, timeout: int = 30):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "User-Agent": "MRaihan-XXL-developer-intelligence",
        "Accept": "application/vnd.github+json",
    }
    auth = token()
    if auth:
        headers["Authorization"] = f"Bearer {auth}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(3):
        try:
            with urlopen(Request(url, data=data, headers=headers), timeout=timeout) as resp:
                return json.load(resp)
        except HTTPError as exc:
            if exc.code in _RETRY_CODES and attempt < 2:
                _wait_for(exc, attempt)
                continue
            print(f"api: request failed with HTTP {exc.code} ({url.rsplit('?', 1)[0]})")
            return None
        except (URLError, TimeoutError, ValueError) as exc:
            if attempt < 2:
                time.sleep(min(2.0 ** attempt, _MAX_WAIT))
                continue
            print(f"api: request failed ({type(exc).__name__}) for {url.rsplit('?', 1)[0]}")
            return None
    return None


def api_get(path: str, params: dict | None = None):
    """GET a REST endpoint. Returns parsed JSON or None on failure."""
    query = "?" + urlencode(params) if params else ""
    return _request(f"{API}{path}{query}")


def api_get_paginated(
    path: str,
    params: dict | None = None,
    *,
    per_page: int = 100,
    max_pages: int = 50,
    fetch=None,
):
    """Fetch every page of a list endpoint.

    Returns None when any page fails (so callers keep the last valid cache)
    instead of silently truncating at the first 100 items. ``fetch`` is
    injectable for tests; it defaults to :func:`api_get`.
    """
    getter = fetch or api_get
    items: list = []
    for page in range(1, max_pages + 1):
        query = dict(params or {})
        query.update({"per_page": per_page, "page": page})
        batch = getter(path, query)
        if not isinstance(batch, list):
            return None
        items.extend(batch)
        if len(batch) < per_page:
            return items
    return items


def graphql(query: str, variables: dict | None = None) -> dict | None:
    """POST a GraphQL query. Returns the data object or None on failure."""
    if not token():
        print("api: GITHUB_TOKEN missing; skipping GraphQL metrics")
        return None
    result = _request(f"{API}/graphql", payload={"query": query, "variables": variables or {}})
    if not isinstance(result, dict):
        return None
    if result.get("errors"):
        print(f"api: GraphQL returned {len(result['errors'])} error(s)")
        return None
    return result.get("data") or None
