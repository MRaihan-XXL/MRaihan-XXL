"""Automatic public-repository discovery, classification and project catalog.

Stdlib only. Everything in this module is deterministic and testable without a
live GitHub API call. Network access is isolated in two places:

  * ``fetch_readme_excerpt`` fetches README metadata for repositories whose
    metadata is not enough to classify them confidently (bounded by the caller).
  * Pagination for the repository list lives in ``analytics/api.py`` and is
    consumed by ``analytics/collector.py``.

No private repository metadata is ever accepted: private/internal items are
filtered here as a second line of defence even though the public
``/users/{login}/repos`` endpoint does not return them.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OWNER = "MRaihan-XXL"
API = "https://api.github.com"
CATALOG_SCHEMA = 1

# Ordered category list. The order is also the deterministic tie-breaker for
# equal classification scores and the display order of catalog groups.
CATEGORIES = [
    "AI & Machine Learning",
    "Developer Tools & Automation",
    "Web Development",
    "Backend Engineering",
    "Frontend Engineering",
    "IoT & Embedded Systems",
    "Hardware & Robotics",
    "Data & Analytics",
    "Infrastructure & DevOps",
    "Experiments & Learning",
]
FALLBACK_CATEGORY = "Other Projects"
CATEGORY_ORDER = CATEGORIES + [FALLBACK_CATEGORY]

MIN_CLASSIFICATION_SCORE = 1.5
# Technical categories need stronger evidence than a single name keyword.
# A repository whose only signal is its name (for example "prompt-mint")
# falls back to "Other Projects" instead of a fabricated technical category.
MIN_TECHNICAL_CONFIDENCE = 0.4

# Deterministic keyword rules. Topics are high-signal, description/name are
# medium-signal, README text is supporting evidence, language is a mild hint.
RULES = {
    "AI & Machine Learning": {
        "topics": [
            "ai", "artificial-intelligence", "machine-learning", "deep-learning",
            "neural-network", "llm", "nlp", "computer-vision", "tensorflow",
            "pytorch", "openai", "chatbot", "generative-ai", "prompt-engineering",
            "ai-agent", "agents", "rag", "ml", "inference", "huggingface",
        ],
        "text": [
            "machine learning", "deep learning", "neural network",
            "artificial intelligence", "large language", "language model", "llm",
            "gpt", "openai", "chatbot", "computer vision", "natural language",
            "tensorflow", "pytorch", "prompt engineering", "prompt",
            "ai agent", "ai agents", "coding agent", "huggingface", "transformer",
            "model inference",
        ],
        "languages": {"Jupyter Notebook": 1.2},
    },
    "Developer Tools & Automation": {
        "topics": [
            "cli", "automation", "devtools", "developer-tools", "tooling", "bot",
            "workflow", "scripts", "scraper", "generator", "productivity",
            "vscode-extension", "github-actions", "codex", "coding-agent",
        ],
        "text": [
            "cli", "command line", "automation", "automate", "developer tool",
            "developer tools", "toolkit", "scraper", "scraping", "bot", "workflow",
            "extension", "productivity", "script", "scripts", "generator",
            "github action", "coding agents", "context",
        ],
        "languages": {"Shell": 0.6},
    },
    "Web Development": {
        "topics": [
            "web", "webapp", "website", "fullstack", "html", "css", "javascript",
            "php", "laravel", "react", "vue", "nextjs", "web-application",
            "github-pages",
        ],
        "text": [
            "web app", "webapp", "website", "web application", "fullstack",
            "full stack", "crud", "landing page", "portfolio", "pemweb", "web",
            "responsive site", "github pages", "user site",
        ],
        "languages": {"HTML": 1.0, "CSS": 0.8, "JavaScript": 0.8, "PHP": 0.6},
    },
    "Backend Engineering": {
        "topics": [
            "backend", "api", "rest", "restful", "graphql", "laravel", "django",
            "flask", "fastapi", "express", "nodejs", "php", "golang", "database",
            "sql", "microservice", "library",
        ],
        "text": [
            "backend", "back end", "back-end", "rest api", "restful", "api",
            "server", "database", "framework", "collection library", "library",
            "orm", "authentication", "microservice", "laravel", "express",
            "flask", "fastapi", "django",
        ],
        "languages": {"PHP": 1.0, "Go": 1.0, "Java": 0.8, "C#": 0.8},
    },
    "Frontend Engineering": {
        "topics": [
            "frontend", "react", "vue", "svelte", "angular", "tailwind", "ui",
            "ux", "nextjs", "vite", "design-system",
        ],
        "text": [
            "frontend", "front end", "front-end", "user interface", "ui", "ux",
            "responsive", "react", "vue", "svelte", "css", "html", "tailwind",
            "browser",
        ],
        "languages": {"TypeScript": 0.8, "CSS": 0.8, "HTML": 0.6},
    },
    "IoT & Embedded Systems": {
        "topics": [
            "iot", "arduino", "esp32", "esp8266", "microcontroller", "embedded",
            "sensor", "sensors", "mqtt", "firmware", "raspberry-pi", "wokwi",
        ],
        "text": [
            "iot", "internet of things", "arduino", "esp32", "esp8266",
            "microcontroller", "mikrokontroler", "mikrokontroller", "embedded",
            "sensor", "sensors", "mqtt", "firmware", "smart home", "smart device",
        ],
        "languages": {"C++": 1.0, "C": 1.0},
    },
    "Hardware & Robotics": {
        "topics": [
            "hardware", "robotics", "robot", "pcb", "conveyor", "electronics",
            "plc", "3d-printing", "cad", "actuator",
        ],
        "text": [
            "hardware", "robotics", "robot", "pcb", "conveyor",
            "sorting conveyor", "electronics", "elektronika", "actuator",
            "rangkaian", "circuit", "automated sorting",
        ],
        "languages": {},
    },
    "Data & Analytics": {
        "topics": [
            "data", "analytics", "data-analysis", "visualization", "dashboard",
            "pandas", "dataset", "statistics", "etl", "finance", "investment",
        ],
        "text": [
            "data analysis", "data analytics", "analytics", "dashboard",
            "visualization", "visualisation", "dataset", "pandas", "statistics",
            "etl", "investment", "invest", "finance", "financial", "stock",
            "quant", "reporting",
        ],
        "languages": {"Jupyter Notebook": 1.0, "R": 1.0, "Python": 0.5},
    },
    "Infrastructure & DevOps": {
        "topics": [
            "devops", "docker", "kubernetes", "k8s", "infrastructure",
            "deployment", "ci-cd", "cloud", "terraform", "linux", "server",
            "nginx", "proxmox", "self-hosted",
        ],
        "text": [
            "devops", "docker", "kubernetes", "infrastructure", "deployment",
            "deploy", "ci cd", "cicd", "cloud", "terraform", "linux", "proxmox",
            "nginx", "container", "self-hosted", "server monitoring",
        ],
        "languages": {"Dockerfile": 1.0, "Shell": 0.8, "HCL": 1.0},
    },
    "Experiments & Learning": {
        "topics": [
            "learning", "experiment", "experiments", "practice", "tutorial",
            "course", "assignment", "school", "university", "lab", "playground",
            "demo",
        ],
        "text": [
            "learning", "experiment", "experiments", "practice", "tutorial",
            "course", "assignment", "homework", "tugas", "praktikum", "responsi",
            "latihan", "belajar", "playground", "demo", "lab", "ujian", "kampus",
            "college", "university", "study",
        ],
        "languages": {},
    },
}

LANG_COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "PHP": "#4f5d95",
    "Python": "#3572a5", "C++": "#f34b7d", "C": "#555555", "HTML": "#e34c26",
    "CSS": "#563d7c", "Shell": "#89e051", "Java": "#b07219", "Go": "#00add8",
    "Dockerfile": "#2496ed", "Jupyter Notebook": "#da5b0b", "R": "#198ce7",
}

CATEGORY_COLORS = {
    "AI & Machine Learning": "#c084fc",
    "Developer Tools & Automation": "#39c5ff",
    "Web Development": "#58a6ff",
    "Backend Engineering": "#2dd4bf",
    "Frontend Engineering": "#f472b6",
    "IoT & Embedded Systems": "#34d399",
    "Hardware & Robotics": "#fb923c",
    "Data & Analytics": "#facc15",
    "Infrastructure & DevOps": "#60a5fa",
    "Experiments & Learning": "#a3e635",
    "Other Projects": "#8b949e",
}

NAVY = "#080b12"
PANEL = "#0d1424"
BLUE = "#1f6feb"
CYAN = "#39c5ff"
SKY = "#79c0ff"
ICE = "#e6f1ff"
SLATE = "#8b949e"
FONT = "'Segoe UI', Roboto, system-ui, sans-serif"
MONO = "'Courier New', Courier, monospace"
DISPLAY = "Impact, 'Bahnschrift Condensed', 'Arial Narrow Bold', sans-serif"

README_START = "<!-- PROJECT_DISCOVERY:START -->"
README_END = "<!-- PROJECT_DISCOVERY:END -->"

_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


# ---------------------------------------------------------------------------
# Normalization and filtering
# ---------------------------------------------------------------------------

def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _clean_text(value, limit: int | None = None) -> str:
    if not isinstance(value, str):
        return ""
    text = " ".join(value.split())
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def _as_int(value) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return max(0, value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return None


def _safe_http_url(value) -> str:
    if not isinstance(value, str):
        return ""
    url = value.strip()
    if url.lower().startswith(("https://", "http://")):
        return url
    return ""


def _clean_topics(value) -> list[str]:
    if not isinstance(value, list):
        return []
    seen: set[str] = set()
    topics: list[str] = []
    for item in value:
        if not isinstance(item, str):
            continue
        topic = item.strip().lower()
        if not topic or len(topic) > 50 or topic in seen:
            continue
        seen.add(topic)
        topics.append(topic)
        if len(topics) >= 20:
            break
    return topics


def normalize_repo(raw: dict, owner: str = OWNER) -> dict | None:
    """Return a safe, normalized repository record or None if unusable.

    Accepts both raw GitHub REST payloads and already-normalized snapshot
    records, so it is safe to call on cached snapshot data.
    """
    if not isinstance(raw, dict):
        return None
    name = raw.get("name")
    if not isinstance(name, str):
        return None
    name = name.strip()
    if not name or len(name) > 100 or not _NAME_RE.match(name):
        return None
    # Never expose or catalog the profile repository itself.
    if name.casefold() == owner.casefold():
        return None

    private = raw.get("private") is True or raw.get("visibility") in ("private", "internal")
    repo_id = raw.get("id")
    if isinstance(repo_id, bool) or not isinstance(repo_id, int):
        repo_id = None

    stars = _as_int(raw.get("stars", raw.get("stargazers_count")))
    forks = _as_int(raw.get("forks", raw.get("forks_count")))
    open_issues = _as_int(raw.get("open_issues", raw.get("open_issues_count")))
    updated_at = raw.get("updated_at") if isinstance(raw.get("updated_at"), str) else ""
    pushed_at = raw.get("pushed_at") if isinstance(raw.get("pushed_at"), str) else ""
    created_at = raw.get("created_at") if isinstance(raw.get("created_at"), str) else ""
    language = _clean_text(raw.get("language"), 40) or None
    default_branch = _clean_text(raw.get("default_branch"), 80) or "main"

    return {
        "id": repo_id,
        "name": name,
        "full_name": f"{owner}/{name}",
        "url": f"https://github.com/{owner}/{name}",
        "description": _clean_text(raw.get("description"), 500),
        "language": language,
        "topics": _clean_topics(raw.get("topics")),
        "created_at": created_at,
        "pushed_at": pushed_at,
        "updated_at": updated_at or pushed_at or created_at,
        "stars": stars,
        "forks": forks,
        "open_issues": open_issues,
        "homepage": _safe_http_url(raw.get("homepage")),
        "archived": bool(raw.get("archived")),
        "fork": bool(raw.get("fork")),
        "private": bool(private),
        "default_branch": default_branch,
    }


def is_public_project(repo: dict) -> bool:
    """Eligibility for the main featured project catalog."""
    return not repo.get("private") and not repo.get("fork") and not repo.get("archived")


def discover_repositories(raw_items, owner: str = OWNER) -> list[dict] | None:
    """Filter and deduplicate public repositories.

    Returns None when the payload itself is not a list (API failure), otherwise
    a deterministically name-sorted list excluding the profile repo, private /
    internal repos, forks and archived repos. Duplicate names are collapsed,
    keeping the most recently pushed record.
    """
    if not isinstance(raw_items, list):
        return None
    by_name: dict[str, dict] = {}
    for item in raw_items:
        repo = normalize_repo(item, owner)
        if repo is None or not is_public_project(repo):
            continue
        key = repo["name"].casefold()
        existing = by_name.get(key)
        if existing is None or (repo.get("pushed_at") or "") > (existing.get("pushed_at") or ""):
            by_name[key] = repo
    return sorted(by_name.values(), key=lambda r: r["name"].casefold())


# ---------------------------------------------------------------------------
# Deterministic classification
# ---------------------------------------------------------------------------

def _norm_text(value) -> str:
    return re.sub(r"[\s_\-/]+", " ", str(value or "").lower()).strip()


def _has_keyword(haystack: str, keyword: str) -> bool:
    needle = _norm_text(keyword)
    if not haystack or not needle:
        return False
    return re.search(r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])", haystack) is not None


def _strip_repo_heading(readme_text: str, repo_name) -> str:
    """Drop a leading Markdown heading that only repeats the repository name.

    A README such as ``# simple-webapp-docker`` carries no evidence beyond the
    name, so it must not raise classification confidence.
    """
    lines = str(readme_text or "").splitlines()
    for idx, line in enumerate(lines[:5]):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            title = _norm_text(stripped.lstrip("#").strip())
            if title and title in (_norm_text(repo_name), _readable_name(repo_name)):
                return "\n".join(lines[:idx] + lines[idx + 1:])
        break
    return str(readme_text or "")


def _readable_name(name) -> str:
    """Split camelCase and digit boundaries so Pemweb2 / ResponsiPBO25 match."""
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(name or ""))
    text = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", text)
    text = re.sub(r"(?<=\d)(?=[A-Za-z])", " ", text)
    return _norm_text(text)


def classify_repository(repo: dict, readme_text: str = "") -> dict:
    """Classify a repository from topics, description, name, language, README.

    Returns {category, confidence, score}. Unknown/low-signal repositories fall
    back to ``Other Projects`` instead of a fabricated category.
    """
    topics_text = " ".join(_norm_text(t) for t in (repo.get("topics") or []))
    raw_name = _norm_text(repo.get("name"))
    readable_name = _readable_name(repo.get("name"))
    name_text = raw_name if readable_name == raw_name else f"{raw_name} {readable_name}"
    description_text = _norm_text(repo.get("description"))
    readme_normalized = _norm_text(_strip_repo_heading(readme_text, repo.get("name")))[:4000]
    language = repo.get("language") or ""

    scores: dict[str, float] = {category: 0.0 for category in CATEGORIES}
    for category, rule in RULES.items():
        score = 0.0
        for keyword in rule.get("topics", ()):
            if _has_keyword(topics_text, keyword):
                score += 3.0
        for keyword in rule.get("text", ()):
            normalized = _norm_text(keyword)
            if _has_keyword(name_text, normalized):
                score += 2.0
            if _has_keyword(description_text, normalized):
                score += 2.0
            if readme_normalized and _has_keyword(readme_normalized, normalized):
                score += 1.0
        language_weight = rule.get("languages", {}).get(language)
        if language_weight:
            score += float(language_weight)
        scores[category] = score

    best_category = FALLBACK_CATEGORY
    best_score = 0.0
    for category in CATEGORIES:  # ordered: deterministic first-wins tie-break
        score = scores[category]
        if score > best_score:
            best_score = score
            best_category = category

    if best_score < MIN_CLASSIFICATION_SCORE:
        return {"category": FALLBACK_CATEGORY, "confidence": 0.0, "score": round(best_score, 2)}
    confidence = round(min(1.0, best_score / 6.0), 2)
    if best_category != "Experiments & Learning" and confidence < MIN_TECHNICAL_CONFIDENCE:
        return {"category": FALLBACK_CATEGORY, "confidence": confidence, "score": round(best_score, 2)}
    return {"category": best_category, "confidence": confidence, "score": round(best_score, 2)}


# ---------------------------------------------------------------------------
# Catalog construction, diffing and persistence
# ---------------------------------------------------------------------------

def normalize_overrides(raw) -> dict:
    """Validate optional manual overrides from data/project-overrides.json."""
    if not isinstance(raw, dict):
        return {"featured": [], "overrides": {}}
    featured = []
    for item in raw.get("featured") or []:
        if isinstance(item, str) and item.strip() and item.strip() not in featured:
            featured.append(item.strip())
    overrides: dict[str, dict] = {}
    raw_overrides = raw.get("overrides")
    if isinstance(raw_overrides, dict):
        for name, rule in raw_overrides.items():
            if not isinstance(name, str) or not isinstance(rule, dict):
                continue
            cleaned: dict[str, str] = {}
            category = rule.get("category")
            if isinstance(category, str) and category in CATEGORY_ORDER:
                cleaned["category"] = category
            description = rule.get("description")
            if isinstance(description, str) and description.strip():
                cleaned["description"] = _clean_text(description, 500)
            if cleaned:
                overrides[name.casefold()] = cleaned
    return {"featured": featured, "overrides": overrides}


def load_overrides(path: Path) -> dict:
    try:
        return normalize_overrides(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return normalize_overrides(None)


def _find_rule(mapping: dict, name: str):
    key = name.casefold()
    if key in mapping:
        return mapping[key]
    for candidate, value in mapping.items():
        if candidate.casefold() == key:
            return value
    return None


def build_catalog(
    repos,
    *,
    previous: dict | None = None,
    overrides: dict | None = None,
    readme_cache: dict | None = None,
    owner: str = OWNER,
    now: str | None = None,
) -> dict:
    """Build the deterministic catalog from normalized or raw repositories.

    ``repos`` is an iterable of repository records. An empty list is a valid
    empty catalog; use None at the caller level to mean "API failure".
    """
    overrides = normalize_overrides(overrides if isinstance(overrides, dict) else None)
    readme_cache = readme_cache if isinstance(readme_cache, dict) else {}
    eligible = discover_repositories(list(repos or []), owner) or []

    featured_names = [name.casefold() for name in overrides["featured"]]
    featured_rank = {name: i for i, name in enumerate(featured_names)}

    projects: list[dict] = []
    for repo in eligible:
        name_key = repo["name"].casefold()
        rule = _find_rule(overrides["overrides"], repo["name"]) or {}
        cache_entry = _find_rule(readme_cache, repo["name"]) or {}
        readme_text = ""
        if isinstance(cache_entry, dict) and cache_entry.get("pushed_at") == repo.get("pushed_at"):
            readme_text = cache_entry.get("excerpt") or ""

        classification = classify_repository(repo, readme_text)
        method = "metadata+readme" if readme_text else "metadata"
        category = rule.get("category", classification["category"])
        confidence = classification["confidence"]
        if "category" in rule:
            method = "manual"
            confidence = 1.0
        description = rule.get("description", repo.get("description") or "")
        featured = name_key in featured_rank

        projects.append(
            {
                "id": repo.get("id"),
                "name": repo["name"],
                "full_name": repo["full_name"],
                "url": repo["url"],
                "description": description,
                "language": repo.get("language"),
                "topics": repo.get("topics") or [],
                "category": category,
                "confidence": confidence,
                "classification_method": method,
                "featured": featured,
                "created_at": repo.get("created_at") or "",
                "pushed_at": repo.get("pushed_at") or "",
                "updated_at": repo.get("updated_at") or repo.get("pushed_at") or "",
                "stars": repo.get("stars"),
                "forks": repo.get("forks"),
                "open_issues": repo.get("open_issues"),
                "homepage": repo.get("homepage") or "",
                "default_branch": repo.get("default_branch") or "main",
            }
        )

    # Stable ordering: featured (in curated order) first, then category order,
    # then most recently pushed, then name. Each pass is stable.
    category_index = {name: i for i, name in enumerate(CATEGORY_ORDER)}
    projects.sort(key=lambda p: p["name"].casefold())
    projects.sort(key=lambda p: p["pushed_at"], reverse=True)
    projects.sort(key=lambda p: category_index.get(p["category"], len(CATEGORY_ORDER)))
    featured_projects = sorted(
        (p for p in projects if p["name"].casefold() in featured_rank),
        key=lambda p: featured_rank[p["name"].casefold()],
    )
    featured_set = {p["name"].casefold() for p in featured_projects}
    ordered = featured_projects + [p for p in projects if p["name"].casefold() not in featured_set]

    counts: dict[str, int] = {}
    for project in ordered:
        counts[project["category"]] = counts.get(project["category"], 0) + 1

    catalog = {
        "schema_version": CATALOG_SCHEMA,
        "owner": owner,
        "generated_at": now or (previous or {}).get("generated_at") or "",
        "source": "GitHub REST API — public repositories only",
        "policy": (
            "Auto-generated. Excludes private, internal, fork, archived and profile "
            "repositories. Do not edit generated/projects.json by hand."
        ),
        "counts": {
            "projects": len(ordered),
            "categories": len(counts),
            "featured": len(featured_projects),
        },
        "categories": [
            {"name": category, "count": counts[category]}
            for category in CATEGORY_ORDER
            if counts.get(category)
        ],
        "projects": ordered,
        "readme_cache": readme_cache,
    }
    return catalog


def catalog_fingerprint(catalog: dict) -> str:
    """Data-only hash; excludes generated_at so no-op runs stay no-op."""
    payload = {k: v for k, v in catalog.items() if k != "generated_at"}
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def diff_catalogs(previous: dict | None, current: dict) -> dict:
    """Detect added, updated, renamed and removed public repositories."""
    prev_projects = (previous or {}).get("projects") or []
    cur_projects = current.get("projects") or []
    result = {"added": [], "updated": [], "renamed": [], "removed": []}
    if previous is None:
        result["added"] = [p["name"] for p in cur_projects]
        return result

    COMPARE_FIELDS = (
        "description", "language", "topics", "category", "featured",
        "stars", "forks", "open_issues", "pushed_at", "updated_at",
        "created_at", "homepage", "default_branch",
    )
    prev_by_name = {p["name"].casefold(): p for p in prev_projects}
    prev_by_id = {p.get("id"): p for p in prev_projects if p.get("id") is not None}
    cur_names = {p["name"].casefold() for p in cur_projects}
    cur_ids = {p.get("id") for p in cur_projects if p.get("id") is not None}
    renamed_ids: set = set()

    for project in cur_projects:
        name_key = project["name"].casefold()
        project_id = project.get("id")
        old = prev_by_name.get(name_key)
        if old is None and project_id is not None:
            old = prev_by_id.get(project_id)
            if old is not None and old["name"].casefold() != name_key:
                result["renamed"].append({"from": old["name"], "to": project["name"]})
                renamed_ids.add(project_id)
        if old is None:
            result["added"].append(project["name"])
        elif old.get("id") == project_id or old["name"].casefold() == name_key:
            if any(old.get(f) != project.get(f) for f in COMPARE_FIELDS):
                result["updated"].append(project["name"])

    for old in prev_projects:
        old_id = old.get("id")
        if old_id is not None and old_id in renamed_ids:
            continue
        if old["name"].casefold() not in cur_names and (old_id is None or old_id not in cur_ids):
            result["removed"].append(old["name"])
    return result


def write_if_changed(path: Path, content: str) -> bool:
    """Atomically write content only when it differs. Returns True if changed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            return False
    except OSError:
        pass
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)
    return True


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------------------
# README metadata fetch + cache
# ---------------------------------------------------------------------------

def fetch_readme_excerpt(owner: str, repo: str, token: str | None = None, timeout: int = 15) -> str | None:
    """Fetch a bounded plain-text README excerpt.

    Returns "" when the repository has no README (cacheable, avoids repeat
    calls until the next push), and None on transient/network failure.
    """
    url = f"{API}/repos/{owner}/{repo}/readme"
    headers = {
        "User-Agent": "MRaihan-XXL-project-discovery",
        "Accept": "application/vnd.github.raw",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, headers=headers), timeout=timeout) as resp:
            raw = resp.read(16384)
    except HTTPError as exc:
        if exc.code == 404:
            return ""
        return None
    except (URLError, TimeoutError, OSError, ValueError):
        return None
    return _clean_text(raw.decode("utf-8", errors="ignore"), 8000)


def collect_readme_cache(
    repos: list[dict],
    previous: dict | None,
    fetcher,
    *,
    max_fetches: int = 5,
    excerpt_limit: int = 8000,
) -> dict:
    """Enrich only low-confidence repositories with cached README excerpts.

    ``fetcher(repo_name) -> str | None`` is injected so tests never touch the
    network. At most ``max_fetches`` requests are made per run.
    """
    old_cache = (previous or {}).get("readme_cache") if previous else {}
    old_cache = old_cache if isinstance(old_cache, dict) else {}
    cache: dict[str, dict] = {}
    budget = max(0, max_fetches)
    for repo in sorted(repos, key=lambda r: r.get("name", "").casefold()):
        if not isinstance(repo, dict) or not repo.get("name") or not is_public_project(repo):
            continue
        name = repo["name"]
        pushed_at = repo.get("pushed_at") or ""
        needs_readme = classify_repository(repo)["category"] == FALLBACK_CATEGORY
        existing = _find_rule(old_cache, name)
        if (
            isinstance(existing, dict)
            and existing.get("pushed_at") == pushed_at
            and isinstance(existing.get("excerpt"), str)
        ):
            if needs_readme:
                cache[name] = {
                    "pushed_at": pushed_at,
                    "excerpt": existing["excerpt"][:excerpt_limit],
                }
            continue
        if not needs_readme:
            continue
        if fetcher is None or budget <= 0:
            continue
        excerpt = fetcher(name)
        budget -= 1
        if excerpt is None:
            continue
        cache[name] = {
            "pushed_at": pushed_at,
            "excerpt": _clean_text(excerpt, excerpt_limit),
        }
    return cache


# ---------------------------------------------------------------------------
# Rendering: SVG catalog + README block
# ---------------------------------------------------------------------------

def _short_date(value) -> str:
    if not isinstance(value, str) or not value:
        return "—"
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%b %d, %Y")
    except ValueError:
        return value[:10]


def _truncate(text: str, limit: int) -> str:
    text = str(text or "")
    return text if len(text) <= limit else text[: max(0, limit - 1)].rstrip() + "…"


def _wrap(text: str, width: int, max_lines: int) -> list[str]:
    words = str(text or "").split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    if lines and len(" ".join(lines)) < len(" ".join(words)):
        lines[-1] = _truncate(lines[-1], max(1, width - 1)) if len(lines[-1]) >= width else lines[-1] + "…"
    return lines


def render_catalog_svg(catalog: dict, *, max_projects: int = 40) -> str:
    """Render a compact, accessible SVG catalog with clickable repo links."""
    projects = (catalog.get("projects") or [])[:max_projects]
    total = (catalog.get("counts") or {}).get("projects", len(projects))
    categories = (catalog.get("counts") or {}).get("categories", 0)
    generated = _short_date(catalog.get("generated_at"))
    width = 1000
    cols = 2
    gap_x = 18
    gap_y = 14
    margin_x = 28
    card_w = (width - margin_x * 2 - gap_x) // cols
    card_h = 132
    header_h = 128
    rows = max(1, (len(projects) + cols - 1) // cols)
    height = header_h + rows * (card_h + gap_y) + 54

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        f'aria-label="Automatically updated project catalog of {total} public repositories">',
        "<defs>",
        '<pattern id="pd-halftone" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.3" fill="#39c5ff" opacity="0.16"/></pattern>',
        '<linearGradient id="pd-fade" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#1f6feb" stop-opacity="0.32"/>'
        '<stop offset="100%" stop-color="#1f6feb" stop-opacity="0"/></linearGradient>',
        "</defs>",
        "<style><![CDATA[",
        "@keyframes pdPulse{0%,100%{opacity:.45}50%{opacity:1}}",
        ".pd-dot{animation:pdPulse 2.8s ease-in-out infinite}",
        ".pd-card{transition:stroke-opacity .2s ease}",
        "@media(prefers-reduced-motion:reduce){.pd-dot{animation:none}}",
        "]]></style>",
        f'<rect width="{width}" height="{height}" fill="{NAVY}"/>',
        f'<rect width="{width}" height="{height}" fill="url(#pd-halftone)"/>',
        f'<rect width="{width}" height="118" fill="url(#pd-fade)"/>',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="none" '
        f'stroke="{CYAN}" stroke-opacity="0.4" stroke-width="2"/>',
        f'<circle class="pd-dot" cx="{margin_x + 10}" cy="32" r="5" fill="{CYAN}"/>',
        f'<text x="{margin_x + 24}" y="37" font-family="{MONO}" font-size="11" '
        f'letter-spacing="2" fill="{CYAN}">LIVE · AUTO-DISCOVERED</text>',
        f'<text x="{margin_x}" y="76" font-family="{DISPLAY}" font-size="34" fill="{ICE}">'
        f'PROJECT DISCOVERY</text>',
        f'<text x="{margin_x}" y="101" font-family="{MONO}" font-size="11" fill="{SLATE}">'
        f'{total} PUBLIC REPOSITORIES · {categories} CATEGORIES · UPDATED {esc(generated)} · '
        f'PRIVATE / FORK / ARCHIVED EXCLUDED</text>',
        f'<line x1="{margin_x}" y1="116" x2="{width - margin_x}" y2="116" '
        f'stroke="{BLUE}" stroke-width="2"/>',
    ]

    if not projects:
        parts.append(
            f'<text x="{width / 2}" y="{header_h + 70}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="15" fill="{SLATE}">'
            f'No public projects discovered yet — the next sync will retry.</text>'
        )

    for i, project in enumerate(projects):
        col = i % cols
        row = i // cols
        x = margin_x + col * (card_w + gap_x)
        y = header_h + row * (card_h + gap_y)
        color = CATEGORY_COLORS.get(project.get("category"), BLUE)
        lang = project.get("language") or "Not specified"
        lang_color = LANG_COLORS.get(project.get("language") or "", SLATE)
        name = _truncate(project.get("name") or "", 30)
        description = project.get("description") or ""
        desc_lines = _wrap(description, 58, 2) if description else ["No description provided."]
        desc_fill = ICE if description else SLATE
        topics = project.get("topics") or []
        topic_text = " · ".join(f"#{t}" for t in topics[:3])
        if len(topics) > 3:
            topic_text += f" +{len(topics) - 3}"
        topic_text = _truncate(topic_text, 58)
        stars = project.get("stars")
        stars_text = f"★ {stars}" if isinstance(stars, int) else "★ —"
        featured_badge = "FEATURED · " if project.get("featured") else ""

        parts.append(f'<a href="{esc(project.get("url"))}" target="_blank" rel="noopener">')
        parts.append(f'<title>{esc(project.get("full_name"))} — {esc(project.get("category"))}</title>')
        parts.append(
            f'<rect class="pd-card" x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="10" '
            f'fill="{PANEL}" stroke="{BLUE}" stroke-opacity="0.55" stroke-width="1.5"/>'
        )
        parts.append(
            f'<rect x="{x}" y="{y}" width="5" height="{card_h}" rx="2.5" fill="{color}"/>'
        )
        parts.append(
            f'<text x="{x + 20}" y="{y + 27}" font-family="{FONT}" font-size="17" '
            f'font-weight="700" fill="{ICE}">{esc(name)}</text>'
        )
        parts.append(
            f'<text x="{x + card_w - 14}" y="{y + 26}" text-anchor="end" '
            f'font-family="{MONO}" font-size="10" fill="{SLATE}">{esc(_short_date(project.get("updated_at")))}</text>'
        )
        parts.append(
            f'<text x="{x + 20}" y="{y + 46}" font-family="{MONO}" font-size="10.5" fill="{color}">'
            f'{esc(featured_badge)}{esc(project.get("category"))}</text>'
        )
        parts.append(
            f'<circle cx="{x + 21}" cy="{y + 60}" r="4" fill="{lang_color}"/>'
        )
        parts.append(
            f'<text x="{x + 31}" y="{y + 64}" font-family="{MONO}" font-size="10.5" fill="{SKY}">'
            f'{esc(lang)}</text>'
        )
        parts.append(
            f'<text x="{x + 150}" y="{y + 64}" font-family="{MONO}" font-size="10.5" fill="{SLATE}">'
            f'{esc(stars_text)}</text>'
        )
        parts.append(
            f'<text x="{x + card_w - 14}" y="{y + 64}" text-anchor="end" font-family="{MONO}" '
            f'font-size="9" fill="{BLUE}">github ↗</text>'
        )
        for j, line in enumerate(desc_lines):
            parts.append(
                f'<text x="{x + 20}" y="{y + 86 + j * 17}" font-family="{FONT}" font-size="12" '
                f'fill="{desc_fill}">{esc(line)}</text>'
            )
        if topic_text:
            parts.append(
                f'<text x="{x + 20}" y="{y + card_h - 10}" font-family="{MONO}" font-size="9" '
                f'fill="{SLATE}">{esc(topic_text)}</text>'
            )
        parts.append("</a>")

    footer = (
        "auto-generated from GitHub public repositories · classification is deterministic · "
        "do not edit manually"
    )
    if total > len(projects):
        footer = (
            f"showing {len(projects)} of {total} projects · newest and featured first · "
            "see generated/projects.json for the complete catalog"
        )
    parts.append(
        f'<text x="{width / 2}" y="{height - 20}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="9.5" fill="{SLATE}">{esc(footer)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _md_escape(text: str) -> str:
    return str(text or "").replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("|", "\\|")


def render_readme_block(catalog: dict, svg_path: str = "assets/project-catalog.svg") -> str:
    """Render the auto-maintained README section (SVG + clickable index)."""
    projects = catalog.get("projects") or []
    counts = catalog.get("counts") or {}
    generated = _short_date(catalog.get("generated_at"))
    lines = [
        README_START,
        f'<p align="center"><a href="{svg_path}"><img src="{svg_path}" width="100%" '
        f'alt="Automatically updated project catalog: {counts.get("projects", len(projects))} public '
        f'repositories classified by topic, language and README metadata" /></a></p>',
        "",
        "<details>",
        f"<summary>Project index — clickable repository links ({len(projects)} public projects, auto-updated)</summary>",
        "",
        "| Project | Category | Language | Updated |",
        "| --- | --- | --- | --- |",
    ]
    for project in projects:
        name = _md_escape(project.get("name") or "")
        url = project.get("url") or ""
        category = _md_escape(project.get("category") or "")
        language = _md_escape(project.get("language") or "Not specified")
        updated = _short_date(project.get("updated_at"))
        lines.append(f"| [{name}]({url}) | {category} | {language} | {updated} |")
    if not projects:
        lines.append("| — | — | — | — |")
    lines += [
        "",
        f"<sub>Generated {generated} from public GitHub data. "
        "Edit `data/project-overrides.json`, not this block. "
        "Full data: [`generated/projects.json`](generated/projects.json).</sub>",
        "</details>",
        README_END,
    ]
    return "\n".join(lines)


def update_readme_block(readme_text: str, block: str) -> str:
    """Replace the marker-delimited project catalog block in README text."""
    pattern = re.compile(
        re.escape(README_START) + r"[\s\S]*?" + re.escape(README_END)
    )
    if not pattern.search(readme_text):
        raise ValueError(
            "README.md is missing the PROJECT_DISCOVERY markers; add "
            f"{README_START} ... {README_END} before running the catalog renderer."
        )
    return pattern.sub(lambda _match: block, readme_text, count=1)
