# Project Discovery — Automatic Repository Catalog

The profile's **PROJECT DISCOVERY — AUTOMATICALLY UPDATED** section is generated from
public GitHub metadata. No new public repository needs a manual README edit.

## How discovery works

1. `.github/workflows/live-profile.yml` runs on its five-minute schedule (and on
   `workflow_dispatch` / pushes to `main`).
2. `collect_analytics.py` → `analytics/collector.py` calls the public
   `GET /users/MRaihan-XXL/repos` endpoint **with pagination**
   (`analytics/api.py:api_get_paginated`, 100 per page, up to 50 pages). A failed
   page aborts the refresh instead of silently truncating the repository list, and
   the last valid snapshot is kept.
3. Each public repository record stores: name/URL, description, primary language,
   topics, creation/push/update dates, stars, forks, open issues, homepage,
   archived/fork flags and default branch.
4. `render_projects.py` reads the snapshot and regenerates:
   - `generated/projects.json` — full machine-readable catalog
   - `assets/project-catalog.svg` — visual catalog embedded in README
   - the marker-delimited block in `README.md` (SVG + clickable project index)
5. Only changed files are written. If the classification and metadata are unchanged,
   the run is a no-op and the workflow creates no commit.

### Exclusions and safety

- Private and internal repositories are rejected in the API endpoint choice and
  again defensively in `validator.py` and `analytics/projects.py`.
- Forks, archived repositories and the profile repository (`MRaihan-XXL`) are
  excluded from the main catalog.
- Duplicate repository names are collapsed to the most recently pushed record.
- Repository-supplied text is escaped before insertion into SVG, HTML or
  Markdown. Repository URLs are constructed from the validated repository name,
  and homepage links must be `http(s)`.
- No personal access token is stored in the repository; the workflow uses the
  built-in `GITHUB_TOKEN` with `contents: write` only.

## How categories are determined

Classification is deterministic (`analytics/projects.py:classify_repository`),
stdlib-only, and never calls a paid AI service at runtime. It scores signals:

| Signal | Weight |
| --- | --- |
| Repository topics | 3 per matching keyword |
| Repository name | 2 per matching keyword |
| Description | 2 per matching keyword |
| README excerpt (low-confidence repos only) | 1 per matching keyword |
| Primary language hint | 0.5–1.2 |

Categories: **AI & Machine Learning**, **Developer Tools & Automation**,
**Web Development**, **Backend Engineering**, **Frontend Engineering**,
**IoT & Embedded Systems**, **Hardware & Robotics**, **Data & Analytics**,
**Infrastructure & DevOps**, **Experiments & Learning**, plus the fallback
**Other Projects** when the best score is below `1.5` (low confidence), or
when a technical category has confidence below `0.4` (score below `2.4`). That
second rule keeps name-only matches from inventing a technical category. A
README heading that only repeats the repository name is ignored as evidence.
Manual overrides in `data/project-overrides.json` may also set the category to
`Other Projects`. Repositories without a detected language render as
`Not specified`.

README metadata is fetched only for low-confidence repositories, at most five
requests per run, cached by `pushed_at` in `generated/projects.json` so a
repository is not re-fetched until it is pushed again.

## What data is public

Only public GitHub repository metadata (the same fields visible on
`https://github.com/MRaihan-XXL?tab=repositories`) and public README text are
used. No private repository names, links, descriptions or metrics are stored in
the snapshot, catalog, SVG or README.

## Refresh frequency

- **Scheduled every 5 minutes** (GitHub Actions minimum reliable schedule): public REST +
  GraphQL telemetry, repository discovery and catalog regeneration. GitHub can
  delay or skip scheduled runs; manual `workflow_dispatch` is always available.
- **About once per day**: heavier language-byte and PR/issue search metrics.
- This is **polling-based near-real-time**, not an instant webhook. A new public
  repository normally appears in the catalog after the next successful scheduled
  run (within roughly five minutes). A future GitHub App/webhook could reduce
  latency but is not required and is not configured.

## Manual featured projects and overrides

- The **Project Spotlight** section in `README.md` is manually curated and is never
  touched by automation. Ordinary discovered repositories cannot overwrite it.
- To pin a discovered project to the front of the catalog, add its name to
  `featured` in `data/project-overrides.json` (curated order is preserved).
- To override its category or description, add an entry under `overrides`:
  ```json
  {
    "featured": ["all-in-one"],
    "overrides": {
      "all-in-one": {
        "category": "Developer Tools & Automation",
        "description": "Curated one-line description."
      }
    }
  }
  ```
  `category` must be one of the ten categories listed above. Remove entries to
  return to automatic classification.

## Files that must not be edited manually

- `generated/snapshot.json`
- `generated/projects.json`
- `assets/project-catalog.svg`
- Everything between `<!-- PROJECT_DISCOVERY:START -->` and
  `<!-- PROJECT_DISCOVERY:END -->` in `README.md`
- Other `assets/intel-*.svg`, `assets/dev-*.svg`, `assets/live-repos.svg`,
  `assets/work-hours.svg`, `assets/repo-ranking.svg`,
  `assets/intel-dashboard-animated.gif`

Edit source data/config (`data/project-overrides.json`, README sections outside
the markers) or the generator scripts instead.

## Tests

`python .github/scripts/test_project_discovery.py` runs the offline suite
(mocked API payloads, no live GitHub calls) covering pagination, exclusions,
missing fields, empty lists, API/rate-limit failures, escaping, classification,
stable sorting, rename/add/update/delete diffing and no-op generation. The suite
also runs in `validate-profile-artwork.yml`.

## Troubleshooting failed synchronization

1. Open **Actions → Live profile cards** and inspect the failing step's log.
2. `projects: repository data unavailable; preserving last valid catalog` means
   the REST fetch failed or hit a rate limit; the previous snapshot/catalog stays
   in place. Wait for the next run or re-run the workflow manually.
3. `collect: core contribution data unavailable; preserving previous snapshot`
   means the GraphQL/REST core request failed; same recovery.
4. If the workflow says `main advanced during telemetry rendering`, another run
   won the race and this snapshot was safely superseded. The next scheduled run
   regenerates from the latest `main`.
5. If the README block is missing, ensure `<!-- PROJECT_DISCOVERY:START -->` and
   `<!-- PROJECT_DISCOVERY:END -->` are present; the renderer refuses to guess
   and logs a warning without touching the README.
6. Run locally without committing:
   ```bash
   python .github/scripts/collect_analytics.py
   python .github/scripts/render_projects.py
   python .github/scripts/test_project_discovery.py
   ```
   Set `GITHUB_TOKEN` in the environment for live API calls; never commit a token.
