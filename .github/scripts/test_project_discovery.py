#!/usr/bin/env python3
"""Self-contained tests for automatic repository discovery and catalog rendering.

Uses mocked API payloads only; no live GitHub requests are made.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import time
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError, URLError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from analytics import api, collector, projects, snapshot, validator  # noqa: E402
from analytics.projects import (  # noqa: E402
    build_catalog,
    catalog_fingerprint,
    classify_repository,
    collect_readme_cache,
    diff_catalogs,
    discover_repositories,
    normalize_repo,
    render_catalog_svg,
    render_readme_block,
    update_readme_block,
)
import render_live  # noqa: E402
import render_projects  # noqa: E402


def raw_repo(name: str = "demo-project", **overrides) -> dict:
    base = {
        "id": abs(hash(name)) % 1_000_000,
        "name": name,
        "full_name": f"MRaihan-XXL/{name}",
        "description": "A small public project.",
        "language": "Python",
        "topics": [],
        "created_at": "2026-01-01T00:00:00Z",
        "pushed_at": "2026-12-01T00:00:00Z",
        "updated_at": "2026-12-01T00:00:00Z",
        "stargazers_count": 0,
        "forks_count": 0,
        "open_issues_count": 0,
        "homepage": "",
        "default_branch": "main",
        "fork": False,
        "archived": False,
        "private": False,
        "visibility": "public",
    }
    base.update(overrides)
    return base


class DiscoveryTests(unittest.TestCase):
    def test_new_repository_is_discovered(self):
        repos = discover_repositories([raw_repo("brand-new-repo", description="New tool", language="Go", topics=["cli"])])
        self.assertEqual([r["name"] for r in repos], ["brand-new-repo"])
        self.assertEqual(repos[0]["full_name"], "MRaihan-XXL/brand-new-repo")
        self.assertEqual(repos[0]["url"], "https://github.com/MRaihan-XXL/brand-new-repo")
        self.assertEqual(repos[0]["description"], "New tool")
        self.assertEqual(repos[0]["topics"], ["cli"])
        self.assertEqual(repos[0]["default_branch"], "main")

    def test_existing_repository_update_detected(self):
        old = build_catalog([raw_repo("alpha", pushed_at="2026-12-01T00:00:00Z")])
        new = build_catalog(
            [raw_repo("alpha", pushed_at="2026-12-02T00:00:00Z", stargazers_count=3)],
            previous=old,
        )
        diff = diff_catalogs(old, new)
        self.assertIn("alpha", diff["updated"])
        self.assertEqual(diff["added"], [])
        self.assertEqual(diff["removed"], [])
        self.assertEqual(new["projects"][0]["stars"], 3)

    def test_deleted_repository_handled(self):
        old = build_catalog([raw_repo("alpha"), raw_repo("beta")])
        new = build_catalog([raw_repo("alpha")], previous=old)
        diff = diff_catalogs(old, new)
        self.assertEqual(diff["removed"], ["beta"])
        self.assertEqual([p["name"] for p in new["projects"]], ["alpha"])

    def test_renamed_repository_detected(self):
        old = build_catalog([raw_repo("old-name", id=77)])
        new = build_catalog([raw_repo("new-name", id=77)], previous=old)
        diff = diff_catalogs(old, new)
        self.assertEqual(diff["renamed"], [{"from": "old-name", "to": "new-name"}])
        self.assertEqual(diff["added"], [])
        self.assertEqual(diff["removed"], [])

    def test_fork_excluded(self):
        repos = discover_repositories([raw_repo("forked", fork=True), raw_repo("mine")])
        self.assertEqual([r["name"] for r in repos], ["mine"])
        catalog = build_catalog([raw_repo("forked", fork=True), raw_repo("mine")])
        self.assertEqual([p["name"] for p in catalog["projects"]], ["mine"])

    def test_archived_excluded(self):
        repos = discover_repositories([raw_repo("old-archive", archived=True), raw_repo("live")])
        self.assertEqual([r["name"] for r in repos], ["live"])
        catalog = build_catalog([raw_repo("old-archive", archived=True)])
        self.assertEqual(catalog["projects"], [])

    def test_private_and_internal_excluded(self):
        payload = [
            raw_repo("secret-one", private=True, visibility="private"),
            raw_repo("secret-two", visibility="internal"),
            raw_repo("public-one"),
            raw_repo("MRaihan-XXL"),  # profile repository itself
        ]
        repos = discover_repositories(payload)
        self.assertEqual([r["name"] for r in repos], ["public-one"])
        # Validator independently rejects private/internal payloads too
        # (the profile repo itself is filtered by discovery and the collector).
        validated = validator.valid_repos(payload)
        validated_names = [r["name"] for r in validated]
        self.assertNotIn("secret-one", validated_names)
        self.assertNotIn("secret-two", validated_names)
        self.assertIn("public-one", validated_names)

    def test_missing_description_handled(self):
        repo = raw_repo("no-desc", description=None)
        normalized = discover_repositories([repo])[0]
        self.assertEqual(normalized["description"], "")
        catalog = build_catalog([repo])
        self.assertEqual(catalog["projects"][0]["description"], "")
        svg = render_catalog_svg(catalog)
        self.assertIn("No description provided.", svg)
        ET.fromstring(svg)

    def test_missing_language_handled(self):
        repo = raw_repo("no-lang", language=None)
        normalized = discover_repositories([repo])[0]
        self.assertIsNone(normalized["language"])
        catalog = build_catalog([repo])
        self.assertIsNone(catalog["projects"][0]["language"])
        svg = render_catalog_svg(catalog)
        self.assertIn("Not specified", svg)
        self.assertNotIn(">—<", svg)
        ET.fromstring(svg)

    def test_empty_repository_list(self):
        self.assertEqual(discover_repositories([]), [])
        catalog = build_catalog([])
        self.assertEqual(catalog["projects"], [])
        self.assertEqual(catalog["counts"]["projects"], 0)
        svg = render_catalog_svg(catalog)
        ET.fromstring(svg)
        self.assertIn("No public projects discovered yet", svg)
        block = render_readme_block(catalog)
        self.assertIn(projects.README_START, block)

    def _light_with_repository_payload(self, payload):
        calendar = {
            "user": {
                "contributionsCollection": {
                    "contributionCalendar": {
                        "weeks": [
                            {
                                "contributionDays": [
                                    {"date": "2026-12-20", "contributionCount": 1}
                                ]
                            }
                        ]
                    }
                }
            }
        }
        with mock.patch.object(api, "graphql", return_value=calendar), \
             mock.patch.object(api, "api_get_paginated", return_value=payload), \
             mock.patch.object(api, "api_get", return_value={"public_repos": 0}):
            return collector._collect_light()

    def test_validator_distinguishes_empty_list_from_failure(self):
        self.assertEqual(validator.valid_repos([]), [])
        self.assertIsNone(validator.valid_repos(None))
        self.assertIsNone(validator.valid_repos({"message": "error"}))

    def test_empty_api_repository_list_remains_empty(self):
        light, ok = self._light_with_repository_payload([])
        self.assertTrue(ok)
        self.assertEqual(light["repos"], [])
        self.assertEqual(light["repos_owned"], 0)

    def test_profile_repository_only_remains_empty_list(self):
        light, ok = self._light_with_repository_payload([raw_repo("MRaihan-XXL")])
        self.assertTrue(ok)
        self.assertEqual(light["repos"], [])
        self.assertEqual(light["repos_owned"], 0)

    def test_api_repository_failure_returns_none(self):
        light, ok = self._light_with_repository_payload(None)
        self.assertTrue(ok)
        self.assertIsNone(light["repos"])
        self.assertIsNone(light["repos_owned"])

    def test_all_repositories_deleted_renders_empty_catalog(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                f"# Profile\n\n{projects.README_START}\n{projects.README_END}\n",
                encoding="utf-8",
            )
            first = render_projects.run(
                root=root,
                snapshot_data={"light": {"repos": [raw_repo("alpha", topics=["web"], description="website")]}},
                fetcher=lambda _name: "",
                now="2026-12-20T00:00:00Z",
            )
            self.assertEqual(first["catalog"]["counts"]["projects"], 1)

            result = render_projects.run(
                root=root,
                snapshot_data={"light": {"repos": []}},
                fetcher=lambda _name: "",
                now="2026-12-21T00:00:00Z",
            )
            self.assertEqual(result["status"], "ok")
            self.assertEqual(result["changes"]["removed"], ["alpha"])
            catalog = json.loads((root / "generated" / "projects.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog["projects"], [])
            self.assertEqual(catalog["counts"], {"projects": 0, "categories": 0, "featured": 0})
            self.assertEqual(catalog["categories"], [])
            svg = (root / "assets" / "project-catalog.svg").read_text(encoding="utf-8")
            self.assertIn("No public projects discovered yet", svg)
            ET.fromstring(svg)
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn(projects.README_START, readme)
            self.assertNotIn("alpha", readme)

    def test_duplicate_repositories_deduplicated(self):
        first = raw_repo("dupe", pushed_at="2026-01-01T00:00:00Z", description="old")
        second = raw_repo("DUPE", pushed_at="2026-12-01T00:00:00Z", description="new")
        repos = discover_repositories([first, second])
        self.assertEqual(len(repos), 1)
        self.assertEqual(repos[0]["description"], "new")

    def test_homepage_url_scheme_validated(self):
        repo = discover_repositories(
            [raw_repo("home", homepage="javascript:alert(1)"), raw_repo("home2", homepage="https://example.com")]
        )
        by_name = {r["name"]: r for r in repo}
        self.assertEqual(by_name["home"]["homepage"], "")
        self.assertEqual(by_name["home2"]["homepage"], "https://example.com")

    def test_pagination_fetches_all_pages(self):
        pages = {
            1: [{"name": "a"}, {"name": "b"}],
            2: [{"name": "c"}, {"name": "d"}],
            3: [{"name": "e"}],
        }
        calls = []

        def fetch(path, params):
            calls.append((path, params["page"], params["per_page"]))
            return pages.get(params["page"], [])

        result = api.api_get_paginated("/users/x/repos", {"sort": "pushed"}, per_page=2, fetch=fetch)
        self.assertEqual([item["name"] for item in result], ["a", "b", "c", "d", "e"])
        self.assertEqual([c[1] for c in calls], [1, 2, 3])
        self.assertTrue(all(c[2] == 2 for c in calls))

    def test_pagination_failure_returns_none(self):
        def fetch(path, params):
            return [{"name": "a"}, {"name": "b"}] if params["page"] == 1 else None

        self.assertIsNone(api.api_get_paginated("/users/x/repos", per_page=2, fetch=fetch))

    def test_pagination_respects_max_pages(self):
        def fetch(path, params):
            return [{"name": f"r{params['page']}"}]

        result = api.api_get_paginated("/users/x/repos", per_page=1, max_pages=3, fetch=fetch)
        self.assertEqual([r["name"] for r in result], ["r1", "r2", "r3"])

    def test_api_failure_preserves_previous_catalog(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "generated").mkdir(parents=True)
            (root / "assets").mkdir()
            (root / "README.md").write_text(
                f"{projects.README_START}\nold\n{projects.README_END}\n", encoding="utf-8"
            )
            previous = build_catalog(
                [raw_repo("alpha")],
                now="2026-12-19T00:00:00Z",
            )
            (root / "generated" / "projects.json").write_text(
                json.dumps(previous, indent=2) + "\n", encoding="utf-8"
            )
            before = (root / "generated" / "projects.json").read_text(encoding="utf-8")

            result = render_projects.run(
                root=root,
                snapshot_data={"light": {"repos": None}},
                fetcher=lambda _name: "",
            )
            self.assertEqual(result["status"], "preserved")
            self.assertEqual(
                (root / "generated" / "projects.json").read_text(encoding="utf-8"), before
            )

    def test_rate_limit_response_is_bounded_and_safe(self):
        error = HTTPError(
            "https://api.github.com/users/MRaihan-XXL/repos",
            403,
            "rate limit exceeded",
            hdrs={"x-ratelimit-remaining": "0", "x-ratelimit-reset": str(int(time.time()) + 3600)},
            fp=None,
        )
        sleeps = []
        with mock.patch.object(api, "urlopen", side_effect=error), \
             mock.patch.object(api.time, "sleep", side_effect=lambda value: sleeps.append(value)):
            result = api._request("https://api.github.com/users/MRaihan-XXL/repos")
        self.assertIsNone(result)
        self.assertTrue(sleeps)
        self.assertTrue(all(0 <= value <= api._MAX_WAIT for value in sleeps))

    def test_retry_after_is_capped(self):
        error = HTTPError(
            "https://api.github.com/x",
            429,
            "too many requests",
            hdrs={"Retry-After": "99999"},
            fp=None,
        )
        sleeps = []
        with mock.patch.object(api, "urlopen", side_effect=error), \
             mock.patch.object(api.time, "sleep", side_effect=lambda value: sleeps.append(value)):
            result = api._request("https://api.github.com/x")
        self.assertIsNone(result)
        self.assertTrue(all(value <= api._MAX_WAIT for value in sleeps))


def iso_ago(**kwargs) -> str:
    value = datetime.now(timezone.utc) - timedelta(**kwargs)
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def previous_snapshot(repos=None, *, heavy_ago_seconds: int = 0, heavy_attempt=None) -> dict:
    repos = [raw_repo("alpha")] if repos is None else repos
    heavy_fetched = iso_ago(seconds=heavy_ago_seconds)
    return {
        "generated_at": iso_ago(seconds=10),
        "last_success_at": iso_ago(seconds=10),
        "status": "ok",
        "light": {
            "repos": repos,
            "repos_owned": len(repos),
            "days": [{"date": "2026-12-20", "count": 1}],
        },
        "heavy": {
            "fetched_at": heavy_fetched,
            "languages": [{"name": "Python", "bytes": 100, "share": 1.0}],
            "language_repo_count": 1,
            "prs_opened_30d": 1,
            "prs_merged_30d": 0,
            "issues_opened_30d": 0,
            "issues_closed_30d": 0,
        },
        "freshness": {
            "repositories": {"status": "ok", "updated_at": iso_ago(seconds=10), "error": None},
            "heavy": {"last_attempt_at": heavy_attempt or heavy_fetched, "last_success_at": heavy_fetched},
        },
        "cache": {
            "days": [{"date": "2026-12-20", "count": 1}],
            "repos": repos,
            "repos_owned": len(repos),
            "heavy_attempt_at": heavy_attempt or heavy_fetched,
        },
    }


class CollectorReliabilityTests(unittest.TestCase):
    def _light_for_payload(self, payload):
        calendar = {
            "user": {
                "contributionsCollection": {
                    "contributionCalendar": {
                        "weeks": [
                            {
                                "contributionDays": [
                                    {"date": "2026-12-20", "contributionCount": 1}
                                ]
                            }
                        ]
                    }
                }
            }
        }
        with mock.patch.object(api, "graphql", return_value=calendar), \
             mock.patch.object(api, "api_get_paginated", return_value=payload), \
             mock.patch.object(api, "api_get", return_value={"public_repos": 1}):
            return collector._collect_light()

    def _run_main(self, previous, light, heavy_result=None, force_heavy=False):
        saved = []
        with mock.patch.object(collector.snapshot, "load", return_value=previous), \
             mock.patch.object(collector.snapshot, "save", side_effect=saved.append), \
             mock.patch.object(collector, "_collect_light", return_value=(light, True)), \
             mock.patch.object(collector, "_collect_heavy", return_value=heavy_result) as heavy_mock:
            collector.main(force_heavy=force_heavy)
        return saved, heavy_mock

    def test_repository_failure_marks_snapshot_stale_and_preserves_count(self):
        previous = previous_snapshot()
        light, ok = self._light_for_payload(None)
        self.assertTrue(ok)
        self.assertEqual(light["repos_status"], "error")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            saved, heavy_mock = self._run_main(previous, light)
        self.assertEqual(len(saved), 1)
        self.assertFalse(heavy_mock.called)
        data = saved[0]
        self.assertEqual([r["name"] for r in data["light"]["repos"]], ["alpha"])
        self.assertEqual(data["light"]["repos_owned"], 1)
        self.assertEqual(data["freshness"]["repositories"]["status"], "stale")
        self.assertTrue(data["freshness"]["repositories"]["error"])
        self.assertEqual(
            data["freshness"]["repositories"]["updated_at"],
            previous["freshness"]["repositories"]["updated_at"],
        )
        self.assertEqual(data["status"], "partial")
        self.assertIn("stale", output.getvalue().lower())

    def test_repository_failure_preserves_previous_catalog_and_logs_stale(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                f"# Profile\n\n{projects.README_START}\n{projects.README_END}\n",
                encoding="utf-8",
            )
            previous = previous_snapshot()
            initial = render_projects.run(
                root=root,
                snapshot_data={"light": {"repos": previous["light"]["repos"]}},
                fetcher=lambda _name: "",
                now="2026-12-20T00:00:00Z",
            )
            before_catalog = (root / "generated" / "projects.json").read_text(encoding="utf-8")
            before_readme = (root / "README.md").read_text(encoding="utf-8")

            light, _ = self._light_for_payload(None)
            saved, _ = self._run_main(previous, light)
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = render_projects.run(
                    root=root,
                    snapshot_data=saved[0],
                    fetcher=lambda _name: "",
                    now="2026-12-21T00:00:00Z",
                )
            self.assertTrue(result["unchanged"])
            self.assertEqual(result["changed_files"], [])
            self.assertEqual(
                (root / "generated" / "projects.json").read_text(encoding="utf-8"),
                before_catalog,
            )
            self.assertEqual((root / "README.md").read_text(encoding="utf-8"), before_readme)
            self.assertIn("stale", output.getvalue().lower())
            self.assertEqual(initial["catalog"]["counts"]["projects"], 1)

    def test_successful_empty_repositories_clear_catalog_after_stale_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                f"# Profile\n\n{projects.README_START}\n{projects.README_END}\n",
                encoding="utf-8",
            )
            render_projects.run(
                root=root,
                snapshot_data={"light": {"repos": [raw_repo("alpha", topics=["web"])]}},
                fetcher=lambda _name: "",
                now="2026-12-20T00:00:00Z",
            )
            previous = previous_snapshot()
            light, _ = self._light_for_payload([])
            saved, _ = self._run_main(previous, light)
            data = saved[0]
            self.assertEqual(data["light"]["repos"], [])
            self.assertEqual(data["light"]["repos_owned"], 0)
            self.assertEqual(data["freshness"]["repositories"]["status"], "ok")
            self.assertIsNone(data["freshness"]["repositories"]["error"])
            result = render_projects.run(
                root=root,
                snapshot_data=data,
                fetcher=lambda _name: "",
                now="2026-12-21T00:00:00Z",
            )
            self.assertEqual(result["catalog"]["projects"], [])
            self.assertEqual(result["changes"]["removed"], ["alpha"])

    def test_heavy_failure_records_attempt_and_skips_next_run_until_backoff(self):
        previous = previous_snapshot(heavy_ago_seconds=21 * 3600, heavy_attempt=iso_ago(hours=21))
        light, _ = self._light_for_payload([raw_repo("alpha")])
        failed_heavy = {
            "fetched_at": iso_ago(),
            "prs_opened_30d": None,
            "prs_merged_30d": None,
            "issues_opened_30d": None,
            "issues_closed_30d": None,
            "languages": None,
            "language_repo_count": None,
        }
        saved, first_heavy = self._run_main(previous, light, failed_heavy)
        self.assertEqual(first_heavy.call_count, 1)
        self.assertEqual(len(saved), 1)
        data = saved[0]
        self.assertEqual(data["heavy"]["fetched_at"], previous["heavy"]["fetched_at"])
        self.assertEqual(data["freshness"]["heavy"]["last_success_at"], previous["heavy"]["fetched_at"])
        self.assertEqual(data["freshness"]["heavy"]["last_attempt_at"], data["cache"]["heavy_attempt_at"])
        self.assertNotEqual(data["cache"]["heavy_attempt_at"], previous["cache"]["heavy_attempt_at"])

        saved_again, second_heavy = self._run_main(data, light, failed_heavy)
        self.assertEqual(second_heavy.call_count, 0)
        self.assertEqual(saved_again, [])

    def test_forced_heavy_refresh_bypasses_failure_backoff(self):
        previous = previous_snapshot(heavy_ago_seconds=21 * 3600)
        failed_heavy = {
            "fetched_at": iso_ago(),
            "prs_opened_30d": None,
            "prs_merged_30d": None,
            "issues_opened_30d": None,
            "issues_closed_30d": None,
            "languages": None,
            "language_repo_count": None,
        }
        light, _ = self._light_for_payload([raw_repo("alpha")])
        saved, _ = self._run_main(previous, light, failed_heavy)
        backoff_previous = saved[0]
        fresh_heavy = {
            "fetched_at": iso_ago(seconds=1),
            "prs_opened_30d": 2,
            "prs_merged_30d": 1,
            "issues_opened_30d": 0,
            "issues_closed_30d": 0,
            "languages": [{"name": "Python", "bytes": 200, "share": 1.0}],
            "language_repo_count": 1,
        }
        saved_forced, forced_heavy = self._run_main(
            backoff_previous, light, fresh_heavy, force_heavy=True
        )
        self.assertEqual(forced_heavy.call_count, 1)
        self.assertEqual(len(saved_forced), 1)
        data = saved_forced[0]
        self.assertEqual(data["heavy"]["prs_opened_30d"], 2)
        self.assertNotEqual(data["freshness"]["heavy"]["last_attempt_at"], backoff_previous["cache"]["heavy_attempt_at"])
        self.assertEqual(data["freshness"]["heavy"]["last_success_at"], data["heavy"]["fetched_at"])


class RenderLiveRetryTests(unittest.TestCase):
    def _http_error(self, code, headers=None):
        return HTTPError(
            "https://api.github.com/test",
            code,
            "error",
            hdrs=headers or {},
            fp=None,
        )

    def test_429_respects_bounded_retry_and_retry_after(self):
        error = self._http_error(429, {"Retry-After": "2"})
        sleeps = []
        with mock.patch.object(render_live, "urlopen", side_effect=error) as mocked, \
             mock.patch.object(render_live.time, "sleep", side_effect=sleeps.append):
            with self.assertRaises(HTTPError):
                render_live.api_get("/users/test")
        self.assertEqual(mocked.call_count, render_live._MAX_ATTEMPTS)
        self.assertEqual(len(sleeps), render_live._MAX_ATTEMPTS - 1)
        self.assertTrue(all(value == 2.0 for value in sleeps))

    def test_rate_limit_wait_is_capped(self):
        error = self._http_error(403, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": str(int(time.time()) + 3600)})
        sleeps = []
        with mock.patch.object(render_live, "urlopen", side_effect=error) as mocked, \
             mock.patch.object(render_live.time, "sleep", side_effect=sleeps.append):
            with self.assertRaises(HTTPError):
                render_live.api_get("/users/test")
        self.assertEqual(mocked.call_count, render_live._MAX_ATTEMPTS)
        self.assertTrue(all(0 <= value <= render_live._MAX_RETRY_WAIT for value in sleeps))

    def test_5xx_does_not_retry_infinitely(self):
        error = self._http_error(503)
        with mock.patch.object(render_live, "urlopen", side_effect=error) as mocked, \
             mock.patch.object(render_live.time, "sleep"):
            with self.assertRaises(HTTPError):
                render_live.api_get("/users/test")
        self.assertEqual(mocked.call_count, render_live._MAX_ATTEMPTS)

    def test_ordinary_403_permission_error_is_not_retried(self):
        error = self._http_error(403, {"x-ratelimit-remaining": "50"})
        with mock.patch.object(render_live, "urlopen", side_effect=error) as mocked, \
             mock.patch.object(render_live.time, "sleep"):
            with self.assertRaises(HTTPError):
                render_live.api_get("/users/test")
        self.assertEqual(mocked.call_count, 1)

    def test_network_timeout_retries_safely(self):
        response = mock.MagicMock()
        response.__enter__.return_value = io.StringIO(json.dumps({"ok": True}))
        sleeps = []
        with mock.patch.object(render_live, "urlopen", side_effect=[TimeoutError("timed out"), response]) as mocked, \
             mock.patch.object(render_live.time, "sleep", side_effect=sleeps.append):
            result = render_live.api_get("/users/test")
        self.assertEqual(result, {"ok": True})
        self.assertEqual(mocked.call_count, 2)
        self.assertEqual(len(sleeps), 1)
        self.assertLessEqual(sleeps[0], render_live._MAX_RETRY_WAIT)

    def test_commit_message_network_errors_are_handled(self):
        with mock.patch.object(render_live, "api_get", side_effect=URLError("offline")):
            self.assertEqual(render_live.fetch_recent_messages([("alpha", 1)], limit=3), [])
        with mock.patch.object(render_live, "api_get", side_effect=TimeoutError("timed out")):
            self.assertEqual(render_live.fetch_recent_messages([("alpha", 1)], limit=3), [])


class ClassificationTests(unittest.TestCase):
    def _category(self, **kwargs):
        repo = normalize_repo(raw_repo(**kwargs))
        return classify_repository(repo)["category"]

    def test_all_categories_classified_sensibly(self):
        cases = [
            ("AI & Machine Learning", {"name": "ml-lab", "topics": ["machine-learning", "llm"], "description": "Neural network chatbot"}),
            ("Developer Tools & Automation", {"name": "auto-cli", "topics": ["cli", "automation"], "description": "Command line automation toolkit"}),
            ("Web Development", {"name": "pemweb-app", "description": "Photography website and portfolio", "language": "HTML"}),
            ("Backend Engineering", {"name": "php-collection-library", "description": "A collection library and REST API framework", "language": "PHP"}),
            ("Frontend Engineering", {"name": "ui-kit", "topics": ["frontend", "react"], "description": "Responsive user interface components"}),
            ("IoT & Embedded Systems", {"name": "sensor-node", "topics": ["iot", "arduino", "esp32"], "language": "C++"}),
            ("IoT & Embedded Systems", {"name": "H1H024056_Praktikum_IoT", "language": "C++"}),
            ("Experiments & Learning", {"name": "Muhammad-Raihan-Izzuddin-Ismadi_H1H024056_ResponsiPBO25", "language": "PHP"}),
            ("Web Development", {"name": "H1H024056-Raihan-Pemweb2", "language": "PHP"}),
            ("Hardware & Robotics", {"name": "automated-sorting-conveyor", "topics": ["hardware", "conveyor"], "description": "Automated sorting conveyor electronics"}),
            ("Data & Analytics", {"name": "invest-nyawit", "topics": ["data-analysis", "investment"], "description": "Investment analytics and visualization dashboard"}),
            ("Infrastructure & DevOps", {"name": "deploy-kit", "topics": ["docker", "devops", "kubernetes"], "language": "Dockerfile"}),
            ("Experiments & Learning", {"name": "Tugas-Praktikum", "description": "Learning practice and course assignment experiments"}),
        ]
        for expected, payload in cases:
            with self.subTest(expected=expected):
                self.assertEqual(self._category(**payload), expected)

    def test_low_confidence_falls_back_to_other(self):
        repo = normalize_repo(raw_repo("misc-notes", description="", language=None, topics=[]))
        result = classify_repository(repo)
        self.assertEqual(result["category"], "Other Projects")
        self.assertEqual(result["confidence"], 0.0)

    def test_readme_metadata_can_classify_low_signal_repo(self):
        repo = normalize_repo(raw_repo("misc-tool", description="", language=None, topics=[]))
        self.assertEqual(classify_repository(repo)["category"], "Other Projects")
        result = classify_repository(repo, "Arduino ESP32 sensor firmware with MQTT telemetry")
        self.assertEqual(result["category"], "IoT & Embedded Systems")

    def test_low_confidence_name_only_stays_other(self):
        # Only the repository name carries a keyword (score 2.0, confidence 0.33).
        repo = normalize_repo(raw_repo("prompt-mint", description="", language="JavaScript", topics=[]))
        result = classify_repository(repo)
        self.assertEqual(result["category"], "Other Projects")
        self.assertLess(result["confidence"], projects.MIN_TECHNICAL_CONFIDENCE)
        # A second signal (topics) makes the category confident again.
        strong = normalize_repo(raw_repo("prompt-mint", description="", language="JavaScript", topics=["ai", "llm"]))
        self.assertEqual(classify_repository(strong)["category"], "AI & Machine Learning")

    def test_name_only_readme_title_does_not_classify(self):
        # A README that only repeats the repository title adds no evidence.
        repo = normalize_repo(raw_repo("simple-webapp-docker", description="", language=None, topics=[]))
        result = classify_repository(repo, "# simple-webapp-docker\n")
        self.assertEqual(result["category"], "Other Projects")
        # Real README content is still valid evidence.
        real = classify_repository(repo, "REST API, database and backend authentication server")
        self.assertEqual(real["category"], "Backend Engineering")

    def test_manual_override_can_use_other_projects(self):
        catalog = build_catalog(
            [raw_repo("prompt-mint", topics=["ai"], description="Prompt tool")],
            overrides={"featured": [], "overrides": {"prompt-mint": {"category": "Other Projects"}}},
        )
        project = catalog["projects"][0]
        self.assertEqual(project["category"], "Other Projects")
        self.assertEqual(project["classification_method"], "manual")
        self.assertFalse(project["featured"])

    def test_classification_is_deterministic(self):
        repo = normalize_repo(raw_repo("mixed", topics=["web", "php"], description="Web API framework", language="PHP"))
        first = classify_repository(repo)
        for _ in range(5):
            self.assertEqual(classify_repository(repo), first)

    def test_readme_cache_only_fetches_low_confidence_and_caches(self):
        calls = []
        repos = [
            raw_repo("clear-iot", topics=["iot", "arduino"], pushed_at="2026-12-01T00:00:00Z"),
            raw_repo("unclear", description="", language=None, pushed_at="2026-12-01T00:00:00Z"),
        ]

        def fetcher(name):
            calls.append(name)
            return "Arduino sensor firmware"

        cache = collect_readme_cache(repos, None, fetcher, max_fetches=5)
        self.assertEqual(calls, ["unclear"])
        self.assertIn("unclear", cache)
        self.assertNotIn("clear-iot", cache)

        calls.clear()
        previous = {"readme_cache": cache}
        cache2 = collect_readme_cache(repos, previous, fetcher, max_fetches=5)
        self.assertEqual(calls, [])
        self.assertEqual(cache2, cache)

        # A new push invalidates the cached README excerpt.
        calls.clear()
        repos[1]["pushed_at"] = "2026-12-02T00:00:00Z"
        collect_readme_cache(repos, previous, fetcher, max_fetches=5)
        self.assertEqual(calls, ["unclear"])


class RenderingAndSortingTests(unittest.TestCase):
    def test_html_and_svg_escaping(self):
        repo = raw_repo(
            "safe-name",
            description='<script>alert("x" & \'y\')</script>',
            topics=["<b>topic</b>"],
        )
        catalog = build_catalog([repo])
        svg = render_catalog_svg(catalog)
        self.assertNotIn("<script>", svg)
        self.assertNotIn("<b>topic</b>", svg)
        self.assertIn("&lt;script&gt;", svg)
        ET.fromstring(svg)  # must remain valid XML
        self.assertEqual(projects.esc('a & <b> "c"'), "a &amp; &lt;b&gt; &quot;c&quot;")

    def test_malicious_name_rejected(self):
        self.assertIsNone(normalize_repo(raw_repo("../evil")))
        self.assertIsNone(normalize_repo(raw_repo("<svg>")))
        self.assertIsNone(normalize_repo(raw_repo("")))

    def test_stable_sorting_regardless_of_input_order(self):
        repos = [
            raw_repo("zeta", topics=["web"], description="website", pushed_at="2026-11-01T00:00:00Z"),
            raw_repo("alpha", topics=["web"], description="website", pushed_at="2026-12-01T00:00:00Z"),
            raw_repo("beta", topics=["iot", "arduino"], pushed_at="2026-10-01T00:00:00Z"),
        ]
        first = build_catalog(repos)
        second = build_catalog(list(reversed(repos)))
        self.assertEqual([p["name"] for p in first["projects"]], [p["name"] for p in second["projects"]])
        self.assertEqual(catalog_fingerprint(first), catalog_fingerprint(second))
        # Web Development comes before IoT in CATEGORY_ORDER, newest push first.
        names = [p["name"] for p in first["projects"]]
        self.assertEqual(names, ["alpha", "zeta", "beta"])

    def test_exclude_override_hides_repository(self):
        repos = [raw_repo("keep", topics=["web"]), raw_repo("temp-canary", topics=["web"])]
        catalog = build_catalog(repos, overrides={"exclude": ["temp-canary"]})
        self.assertEqual([p["name"] for p in catalog["projects"]], ["keep"])
        self.assertEqual(catalog["counts"]["projects"], 1)

    def test_featured_override_pins_project_first(self):
        repos = [raw_repo("zeta", topics=["web"]), raw_repo("alpha", topics=["iot", "arduino"])]
        overrides = {"featured": ["zeta"], "overrides": {"zeta": {"category": "Data & Analytics", "description": "Curated text"}}}
        catalog = build_catalog(repos, overrides=overrides)
        self.assertEqual(catalog["projects"][0]["name"], "zeta")
        self.assertTrue(catalog["projects"][0]["featured"])
        self.assertEqual(catalog["projects"][0]["category"], "Data & Analytics")
        self.assertEqual(catalog["projects"][0]["description"], "Curated text")
        self.assertEqual(catalog["projects"][0]["classification_method"], "manual")

    def test_svg_contains_clickable_links_and_metadata(self):
        catalog = build_catalog(
            [raw_repo("showcase-repo", description="Visible description", topics=["cli"], language="Go",
                      stargazers_count=7, updated_at="2026-12-10T00:00:00Z")]
        )
        svg = render_catalog_svg(catalog)
        self.assertIn('href="https://github.com/MRaihan-XXL/showcase-repo"', svg)
        self.assertIn("showcase-repo", svg)
        self.assertIn("Visible description", svg)
        self.assertIn("★ 7", svg)
        self.assertIn("Dec 10, 2026", svg)
        ET.fromstring(svg)

    def test_readme_block_update_is_idempotent(self):
        catalog = build_catalog([raw_repo("alpha", topics=["web"], description="website")], now="2026-12-20T00:00:00Z")
        block = render_readme_block(catalog)
        readme = "intro\n\n" + projects.README_START + "\nold\n" + projects.README_END + "\n\noutro\n"
        updated = update_readme_block(readme, block)
        self.assertIn("[alpha](https://github.com/MRaihan-XXL/alpha)", updated)
        self.assertNotIn("\nold\n", updated)
        self.assertEqual(update_readme_block(updated, block), updated)
        with self.assertRaises(ValueError):
            update_readme_block("no markers here", block)

    def test_noop_generation_when_data_unchanged(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                f"# Profile\n\n## PROJECT DISCOVERY — AUTOMATICALLY UPDATED\n\n"
                f"{projects.README_START}\nplaceholder\n{projects.README_END}\n",
                encoding="utf-8",
            )
            snap = {
                "light": {
                    "repos": [
                        raw_repo("alpha", topics=["web"], description="website thing"),
                        raw_repo("beta", description="", language=None, topics=[]),
                    ]
                }
            }
            first = render_projects.run(
                root=root, snapshot_data=snap, fetcher=lambda _name: "", now="2026-12-20T00:00:00Z"
            )
            self.assertEqual(first["status"], "ok")
            self.assertIn("generated/projects.json", first["changed_files"])
            self.assertIn("assets/project-catalog.svg", first["changed_files"])
            self.assertIn("README.md", first["changed_files"])
            catalog_bytes = (root / "generated" / "projects.json").read_text(encoding="utf-8")
            svg_bytes = (root / "assets" / "project-catalog.svg").read_text(encoding="utf-8")

            second = render_projects.run(
                root=root, snapshot_data=snap, fetcher=lambda _name: "", now="2026-12-21T00:00:00Z"
            )
            self.assertTrue(second["unchanged"])
            self.assertEqual(second["changed_files"], [])
            self.assertEqual((root / "generated" / "projects.json").read_text(encoding="utf-8"), catalog_bytes)
            self.assertEqual((root / "assets" / "project-catalog.svg").read_text(encoding="utf-8"), svg_bytes)

    def test_new_repo_appears_in_next_generation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                f"# Profile\n\n{projects.README_START}\n{projects.README_END}\n", encoding="utf-8"
            )
            snap = {"light": {"repos": [raw_repo("alpha", topics=["web"], description="website")]}}
            render_projects.run(root=root, snapshot_data=snap, fetcher=lambda _name: "", now="2026-12-20T00:00:00Z")

            updated_snap = {
                "light": {
                    "repos": [
                        raw_repo("alpha", topics=["web"], description="website"),
                        raw_repo("fresh-iot", topics=["iot", "esp32"], language="C++", description="Sensor firmware"),
                    ]
                }
            }
            result = render_projects.run(
                root=root, snapshot_data=updated_snap, fetcher=lambda _name: "", now="2026-12-20T00:05:00Z"
            )
            self.assertIn("fresh-iot", result["changes"]["added"])
            catalog = json.loads((root / "generated" / "projects.json").read_text(encoding="utf-8"))
            names = [p["name"] for p in catalog["projects"]]
            self.assertIn("fresh-iot", names)
            self.assertEqual(
                next(p for p in catalog["projects"] if p["name"] == "fresh-iot")["category"],
                "IoT & Embedded Systems",
            )
            self.assertIn("fresh-iot", (root / "README.md").read_text(encoding="utf-8"))
            self.assertIn("fresh-iot", (root / "assets" / "project-catalog.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
