#!/usr/bin/env python3

# Copyright (c) 2025-2026 Enternovate.
# MIT License -- See LICENSE file for full terms.
# Built by Enternovate -- Open source. Private. Local.

"""Build the Xavani Skills Index — a centralized JSON catalog of all skills.

This script crawls every skill source (skills.sh, GitHub taps, official,
clawhub, lobehub, claude-marketplace) and writes a JSON index with resolved
GitHub paths. The index is served as a static file on the docs site so that
`xavani skills search/install` can use it without hitting the GitHub API.

Usage:
    # Local (uses gh CLI or GITHUB_TOKEN for auth)
    python scripts/build_skills_index.py

    # CI (set GITHUB_TOKEN as secret)
    GITHUB_TOKEN=ghp_... python scripts/build_skills_index.py

Output: website/static/api/skills-index.json
"""

import json
import os
import sys
import tempfile
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

# Allow importing from repo root
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

# Ensure XAVANI_HOME is set (needed by tools/skills_hub.py imports)
os.environ.setdefault("XAVANI_HOME", os.path.join(os.path.expanduser("~"), ".xavani"))

# tools/skills_hub may be unavailable in stripped/forked builds. If so, emit a
# minimal valid index so the docs site still builds and `xavani skills` falls
# back to live API calls at runtime.
_SKILLS_HUB_AVAILABLE = False
_HUB_ERROR = ""
try:
    from tools.skills_hub import (
        GitHubAuth,
        GitHubSource,
        SkillsShSource,
        OptionalSkillSource,
        WellKnownSkillSource,
        ClawHubSource,
        ClaudeMarketplaceSource,
        LobeHubSource,
        SkillMeta,
    )

    _SKILLS_HUB_AVAILABLE = True
except ImportError as _hub_exc:  # pragma: no cover — fork-time path
    _HUB_ERROR = str(_hub_exc)
import httpx

OUTPUT_PATH = os.path.join(REPO_ROOT, "website", "static", "api", "skills-index.json")
INDEX_VERSION = 1
OAG_SKILLS_DIR = os.path.join(REPO_ROOT, "oag_skills")
OAG_MANIFEST_PATH = os.path.join(OAG_SKILLS_DIR, "MANIFEST.json")
LOCAL_SOURCE = "oag-skills"


def _parse_frontmatter(skill_md_path: str) -> dict:
    """Parse SKILL.md YAML frontmatter into a dict (empty on any failure)."""
    try:
        with open(skill_md_path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    frontmatter = text[4:end]
    try:
        import yaml

        meta = yaml.safe_load(frontmatter)
        return meta if isinstance(meta, dict) else {}
    except ImportError:
        pass
    except Exception:
        return {}
    meta = {}
    for line in frontmatter.splitlines():
        if ":" in line and not line.startswith((" ", "-", "\t")):
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip("\"'")
    return meta


def scan_local_oag_skills() -> list:
    """Scan oag_skills/ for built-in skills (depth-1 and depth-2 SKILL.md).

    Depth-1 (oag_skills/<skill>/SKILL.md) and depth-2
    (oag_skills/<category>/<skill>/SKILL.md) layouts are both supported; the
    category is the top-level directory name.
    """
    if not os.path.isdir(OAG_SKILLS_DIR):
        return []
    skills = []
    seen_dirs = set()
    for dirpath, dirnames, filenames in os.walk(OAG_SKILLS_DIR):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__",)]
        if "SKILL.md" not in filenames:
            continue
        rel = os.path.relpath(dirpath, OAG_SKILLS_DIR)
        if rel in seen_dirs:
            continue
        seen_dirs.add(rel)
        parts = rel.split(os.sep)
        category = parts[0]
        meta = _parse_frontmatter(os.path.join(dirpath, "SKILL.md"))
        name = str(meta.get("name") or parts[-1]).strip()
        if not name:
            continue
        description = " ".join(str(meta.get("description") or "").split())
        tags = []
        xavani_meta = (meta.get("metadata") or {}).get("xavani") or {}
        if isinstance(xavani_meta.get("tags"), list):
            tags = [str(t) for t in xavani_meta["tags"]]
        skills.append({
            "name": name,
            "description": description,
            "source": LOCAL_SOURCE,
            "identifier": f"{LOCAL_SOURCE}/{category}/{name}",
            "trust_level": "built-in",
            "repo": "DietrichGebert/ponytail" if category == "ponytail" else "",
            "path": os.path.relpath(dirpath, REPO_ROOT),
            "tags": tags,
            "extra": {"category": category},
        })
    return skills


def regenerate_oag_manifest(local_skills: list) -> None:
    """Regenerate oag_skills/MANIFEST.json as an append-only journal.

    Existing entries are preserved verbatim (the manifest is consumed by
    xavani_learner/ and guarded by tests/test_manifest_journal.py); only
    skills found on disk that are not yet listed get appended.
    """
    existing: dict = {"schema_version": "1.0", "total_skills": 0, "skills": []}
    if os.path.exists(OAG_MANIFEST_PATH):
        try:
            with open(OAG_MANIFEST_PATH, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                existing = loaded
        except (OSError, ValueError) as exc:
            print(
                f"  Warning: could not read {OAG_MANIFEST_PATH}: {exc}", file=sys.stderr
            )
    by_name = {entry["name"]: entry for entry in existing.get("skills", [])}
    added = 0
    for skill in local_skills:
        if skill["name"] not in by_name:
            by_name[skill["name"]] = {
                "name": skill["name"],
                "description": skill["description"],
                "category": skill["extra"].get("category", ""),
            }
            added += 1
    skills = sorted(by_name.values(), key=lambda e: (e.get("category", ""), e["name"]))
    manifest = {
        "schema_version": existing.get("schema_version", "1.0"),
        "total_skills": len(skills),
        "skills": skills,
    }
    had_trailing_newline = False
    if os.path.exists(OAG_MANIFEST_PATH):
        with open(OAG_MANIFEST_PATH, "rb") as fh:
            head = fh.read(1)
            fh.seek(-1, 2)
            had_trailing_newline = head == b"" or fh.read(1) == b"\n"
    with open(OAG_MANIFEST_PATH, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
        if had_trailing_newline:
            fh.write("\n")
    print(
        f"Regenerated {OAG_MANIFEST_PATH}: {len(skills)} skills "
        f"({added} newly appended)",
        flush=True,
    )


def _meta_to_dict(meta: SkillMeta) -> dict:
    """Convert a SkillMeta to a serializable dict."""
    return {
        "name": meta.name,
        "description": meta.description,
        "source": meta.source,
        "identifier": meta.identifier,
        "trust_level": meta.trust_level,
        "repo": meta.repo or "",
        "path": meta.path or "",
        "tags": meta.tags or [],
        "extra": meta.extra or {},
    }


def crawl_source(source, source_name: str, limit: int) -> list:
    """Crawl a single source and return skill dicts."""
    print(f"  Crawling {source_name}...", flush=True)
    start = time.time()
    try:
        results = source.search("", limit=limit)
    except Exception as e:
        print(f"  Error crawling {source_name}: {e}", file=sys.stderr)
        return []
    skills = [_meta_to_dict(m) for m in results]
    elapsed = time.time() - start
    print(f"  {source_name}: {len(skills)} skills ({elapsed:.1f}s)", flush=True)
    return skills


def crawl_skills_sh(source: SkillsShSource) -> list:
    """Crawl skills.sh using popular queries for broad coverage."""
    print("  Crawling skills.sh (popular queries)...", flush=True)
    start = time.time()

    queries = [
        "",  # featured
        "react",
        "python",
        "web",
        "api",
        "database",
        "docker",
        "testing",
        "scraping",
        "design",
        "typescript",
        "git",
        "aws",
        "security",
        "data",
        "ml",
        "ai",
        "devops",
        "frontend",
        "backend",
        "mobile",
        "cli",
        "documentation",
        "kubernetes",
        "terraform",
        "rust",
        "go",
        "java",
    ]

    all_skills: dict[str, dict] = {}
    for query in queries:
        try:
            results = source.search(query, limit=50)
            for meta in results:
                entry = _meta_to_dict(meta)
                if entry["identifier"] not in all_skills:
                    all_skills[entry["identifier"]] = entry
        except Exception as e:
            print(
                f"    Warning: skills.sh search '{query}' failed: {e}", file=sys.stderr
            )

    elapsed = time.time() - start
    print(f"  skills.sh: {len(all_skills)} unique skills ({elapsed:.1f}s)", flush=True)
    return list(all_skills.values())


def _fetch_repo_tree(repo: str, auth: GitHubAuth) -> list:
    """Fetch the recursive tree for a repo. Returns list of tree entries."""
    headers = auth.get_headers()
    try:
        resp = httpx.get(
            f"https://api.github.com/repos/{repo}",
            headers=headers,
            timeout=15,
            follow_redirects=True,
        )
        if resp.status_code != 200:
            return []
        branch = resp.json().get("default_branch", "main")

        resp = httpx.get(
            f"https://api.github.com/repos/{repo}/git/trees/{branch}",
            params={"recursive": "1"},
            headers=headers,
            timeout=30,
            follow_redirects=True,
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        if data.get("truncated"):
            return []
        return data.get("tree", [])
    except Exception:
        return []


def batch_resolve_paths(skills: list, auth: GitHubAuth) -> list:
    """Resolve GitHub paths for skills.sh entries using batch tree lookups.

    Instead of resolving each skill individually (N×M API calls), we:
    1. Group skills by repo
    2. Fetch one tree per repo (2 API calls per repo)
    3. Find all SKILL.md files in the tree
    4. Match skills to their resolved paths
    """
    # Filter to skills.sh entries that need resolution
    skills_sh = [s for s in skills if s["source"] in {"skills.sh", "skills-sh"}]
    if not skills_sh:
        return skills

    print(f"  Resolving paths for {len(skills_sh)} skills.sh entries...", flush=True)
    start = time.time()

    # Group by repo
    by_repo: dict[str, list] = defaultdict(list)
    for s in skills_sh:
        repo = s.get("repo", "")
        if repo:
            by_repo[repo].append(s)

    print(f"    {len(by_repo)} unique repos to scan", flush=True)

    resolved_count = 0

    # Fetch trees in parallel (up to 6 concurrent)
    def _resolve_repo(repo: str, entries: list):
        tree = _fetch_repo_tree(repo, auth)
        if not tree:
            return 0

        # Find all SKILL.md paths in this repo
        skill_paths = {}  # skill_dir_name -> full_path
        for item in tree:
            if item.get("type") != "blob":
                continue
            path = item.get("path", "")
            if path.endswith("/SKILL.md"):
                skill_dir = path[: -len("/SKILL.md")]
                dir_name = skill_dir.split("/")[-1]
                skill_paths[dir_name.lower()] = f"{repo}/{skill_dir}"

                # Also check SKILL.md frontmatter name if we can match by path
                # For now, just index by directory name
            elif path == "SKILL.md":
                # Root-level SKILL.md
                skill_paths["_root_"] = f"{repo}"

        count = 0
        for entry in entries:
            # Try to match the skill's name/path to a tree entry
            skill_name = entry.get("name", "").lower()
            skill_path = entry.get("path", "").lower()
            identifier = entry.get("identifier", "")

            # Extract the skill token from the identifier
            # e.g. "skills-sh/d4vinci/scrapling/scrapling-official" -> "scrapling-official"
            parts = identifier.replace("skills-sh/", "").replace("skills.sh/", "")
            skill_token = parts.split("/")[-1].lower() if "/" in parts else ""

            # Try matching in order of likelihood
            for candidate in [skill_token, skill_name, skill_path]:
                if not candidate:
                    continue
                matched = skill_paths.get(candidate)
                if matched:
                    entry["resolved_github_id"] = matched
                    count += 1
                    break
            else:
                # Try fuzzy: skill_token with common transformations
                for tree_name, tree_path in skill_paths.items():
                    if skill_token and (
                        tree_name.replace("-", "") == skill_token.replace("-", "")
                        or skill_token in tree_name
                        or tree_name in skill_token
                    ):
                        entry["resolved_github_id"] = tree_path
                        count += 1
                        break

        return count

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {
            pool.submit(_resolve_repo, repo, entries): repo
            for repo, entries in by_repo.items()
        }
        for future in as_completed(futures):
            try:
                resolved_count += future.result()
            except Exception as e:
                repo = futures[future]
                print(f"    Warning: {repo}: {e}", file=sys.stderr)

    elapsed = time.time() - start
    print(
        f"  Resolved {resolved_count}/{len(skills_sh)} paths ({elapsed:.1f}s)",
        flush=True,
    )
    return skills


def _write_json_atomic(payload: dict) -> None:
    """Write the index via a temp file in the same directory + os.replace.

    A crashed or rate-limited crawl must never leave a truncated index
    behind for the freshness watchdog to choke on.
    """
    directory = os.path.dirname(OUTPUT_PATH)
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=directory, prefix=".skills-index-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, separators=(",", ":"), ensure_ascii=False)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _write_empty_index(reason: str) -> None:
    """Write a minimal valid index so the docs site keeps building."""
    index = {
        "version": INDEX_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "skill_count": 0,
        "skills": [],
        "note": f"Index empty: {reason}. Runtime falls back to live API.",
    }
    _write_json_atomic(index)
    print(f"Wrote placeholder index ({reason}): {OUTPUT_PATH}", flush=True)


def main():
    print("Building Xavani Skills Index...", flush=True)
    overall_start = time.time()

    if not _SKILLS_HUB_AVAILABLE:
        _write_empty_index(f"tools.skills_hub unavailable ({_HUB_ERROR})")
        return

    auth = GitHubAuth()
    print(f"GitHub auth: {auth.auth_method()}")
    if auth.auth_method() == "anonymous":
        print(
            "WARNING: No GitHub authentication — rate limit is 60/hr. "
            "Set GITHUB_TOKEN for better results.",
            file=sys.stderr,
        )

    skills_sh_source = SkillsShSource(auth=auth)
    sources = {
        "official": OptionalSkillSource(),
        "well-known": WellKnownSkillSource(),
        "github": GitHubSource(auth=auth),
        "clawhub": ClawHubSource(),
        "claude-marketplace": ClaudeMarketplaceSource(auth=auth),
        "lobehub": LobeHubSource(),
    }

    all_skills: list[dict] = []

    # Crawl skills.sh
    all_skills.extend(crawl_skills_sh(skills_sh_source))

    # Built-in oag_skills/ entries (local, no network)
    local_skills = scan_local_oag_skills()
    print(f"  oag-skills: {len(local_skills)} built-in skills", flush=True)
    all_skills.extend(local_skills)

    # Crawl other sources in parallel
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {}
        for name, source in sources.items():
            futures[pool.submit(crawl_source, source, name, 500)] = name
        for future in as_completed(futures):
            try:
                all_skills.extend(future.result())
            except Exception as e:
                print(f"  Error: {e}", file=sys.stderr)

    # Batch resolve GitHub paths for skills.sh entries
    all_skills = batch_resolve_paths(all_skills, auth)

    # Deduplicate by identifier
    seen: dict[str, dict] = {}
    for skill in all_skills:
        key = skill["identifier"]
        if key not in seen:
            seen[key] = skill
    deduped = list(seen.values())

    # Sort
    source_order = {
        "oag-skills": 0,
        "official": 0,
        "skills-sh": 1,
        "skills.sh": 1,
        "github": 2,
        "well-known": 3,
        "clawhub": 4,
        "claude-marketplace": 5,
        "lobehub": 6,
    }
    deduped.sort(key=lambda s: (source_order.get(s["source"], 99), s["name"]))

    regenerate_oag_manifest(local_skills)

    # Build index
    index = {
        "version": INDEX_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "skill_count": len(deduped),
        "skills": deduped,
    }

    _write_json_atomic(index)

    elapsed = time.time() - overall_start
    file_size = os.path.getsize(OUTPUT_PATH)
    print(f"\nDone! {len(deduped)} skills indexed in {elapsed:.0f}s")
    print(f"Output: {OUTPUT_PATH} ({file_size / 1024:.0f} KB)")

    from collections import Counter

    by_source = Counter(s["source"] for s in deduped)
    for src, count in sorted(by_source.items(), key=lambda x: -x[1]):
        resolved = sum(
            1 for s in deduped if s["source"] == src and s.get("resolved_github_id")
        )
        extra = f" ({resolved} resolved)" if resolved else ""
        print(f"  {src}: {count}{extra}")


if __name__ == "__main__":
    main()
