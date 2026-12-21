#!/usr/bin/env python3
"""Build the automatic project catalog from the verified repository snapshot.

Reads generated/snapshot.json (written by collect_analytics.py) and writes:
  - generated/projects.json     : machine-readable classified catalog
  - assets/project-catalog.svg  : visual catalog embedded in README.md
  - README.md                   : marker-delimited project index block

Output files are only rewritten when their content actually changes, so a
no-op synchronization run creates no Git diff. README metadata is fetched only
for low-confidence repositories (cached by pushed_at, max 5 requests per run).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from analytics import api, projects, snapshot  # noqa: E402

ROOT = HERE.parents[1]
MAX_README_FETCHES = 5


def _default_fetcher():
    token = api.token()

    def fetch(repo_name: str):
        return projects.fetch_readme_excerpt(api.USER, repo_name, token)

    return fetch


def run(
    root: Path = ROOT,
    *,
    snapshot_data: dict | None = None,
    fetcher=None,
    now: str | None = None,
    write: bool = True,
) -> dict:
    catalog_path = root / "generated" / "projects.json"
    svg_path = root / "assets" / "project-catalog.svg"
    readme_path = root / "README.md"

    snap = snapshot_data if snapshot_data is not None else snapshot.load()
    if not isinstance(snap, dict):
        print("projects: no valid snapshot; existing catalog left untouched")
        return {"status": "preserved", "reason": "missing snapshot"}

    repos = (snap.get("light") or {}).get("repos")
    if repos is None:
        # API failure upstream: keep the last valid catalog (snapshot already
        # preserves its own previous cache) rather than writing an empty one.
        print("projects: repository data unavailable; preserving last valid catalog")
        return {"status": "preserved", "reason": "repository data unavailable"}

    repositories_freshness = ((snap.get("freshness") or {}).get("repositories") or {})
    if isinstance(repositories_freshness, dict) and repositories_freshness.get("status") == "stale":
        print(
            "projects: warning: repository data is stale "
            f"({repositories_freshness.get('error') or 'upstream fetch failed'}); "
            "using last valid repository list"
        )

    previous = projects.load_json(catalog_path)
    if not isinstance(previous, dict):
        previous = None
    overrides = projects.load_overrides(root / "data" / "project-overrides.json")
    if fetcher is None:
        fetcher = _default_fetcher()

    readme_cache = projects.collect_readme_cache(
        repos, previous, fetcher, max_fetches=MAX_README_FETCHES
    )
    catalog = projects.build_catalog(
        repos,
        previous=previous,
        overrides=overrides,
        readme_cache=readme_cache,
        owner=api.USER,
        now=None,
    )

    unchanged = (
        previous is not None
        and projects.catalog_fingerprint(previous) == projects.catalog_fingerprint(catalog)
    )
    if unchanged:
        catalog["generated_at"] = previous.get("generated_at") or (now or snapshot.utcnow())
        changes = {"added": [], "updated": [], "renamed": [], "removed": []}
    else:
        catalog["generated_at"] = now or snapshot.utcnow()
        changes = projects.diff_catalogs(previous, catalog)

    rendered_json = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    rendered_svg = projects.render_catalog_svg(catalog)
    readme_block = projects.render_readme_block(catalog)

    changed_files: list[str] = []
    if write:
        if projects.write_if_changed(catalog_path, rendered_json):
            changed_files.append("generated/projects.json")
        if projects.write_if_changed(svg_path, rendered_svg):
            changed_files.append("assets/project-catalog.svg")
        try:
            readme_text = readme_path.read_text(encoding="utf-8")
        except OSError:
            print("projects: README.md not found; skipping README block update")
        else:
            try:
                updated_readme = projects.update_readme_block(readme_text, readme_block)
            except ValueError as exc:
                print(f"projects: warning: {exc}")
            else:
                if projects.write_if_changed(readme_path, updated_readme):
                    changed_files.append("README.md")

    counts = catalog.get("counts") or {}
    print(f"projects: discovered {counts.get('projects', 0)} public repositories "
          f"across {counts.get('categories', 0)} categories "
          f"({counts.get('featured', 0)} featured)")
    if previous is None:
        print(f"projects: initial catalog created ({len(changes['added'])} projects)")
    elif unchanged:
        print("projects: data unchanged (no-op); generated files untouched")
    else:
        print("projects: changes detected — "
              f"added={len(changes['added'])} updated={len(changes['updated'])} "
              f"renamed={len(changes['renamed'])} removed={len(changes['removed'])}")
        for key in ("added", "updated", "renamed", "removed"):
            if changes[key]:
                print(f"projects:   {key}: {json.dumps(changes[key], ensure_ascii=False)}")
    for category in catalog.get("categories") or []:
        print(f"projects:   [{category['count']:>2}] {category['name']}")
    if changed_files:
        print("projects: wrote " + ", ".join(changed_files))
    else:
        print("projects: no generated file changed")
    return {
        "status": "ok",
        "unchanged": unchanged,
        "changes": changes,
        "changed_files": changed_files,
        "catalog": catalog,
    }


def main() -> None:
    run()


if __name__ == "__main__":
    main()
