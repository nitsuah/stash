"""Routine health: local scheduled tasks, Actions runs and bot:repo-health issues."""
from __future__ import annotations

import os
import re
from pathlib import Path

from sotu_lib.sotu_gh import gh_json

LOCAL_TASKS_DIR = Path(os.environ.get("SOTU_TASKS_DIR", Path.home() / ".claude" / "scheduled-tasks"))
HEALTH_OWNERS = ("nitsuah", "Nitsuah-Labs")
HEALTH_WORKFLOWS = (("obn-health", "obn-health.yml"), ("repo-health", "repo-health.yml"))
GH_REPO = "nitsuah/stash"


def local_task_rows(tasks_dir: Path | None = None) -> list[dict]:
    """One row per local scheduled task from SKILL.md frontmatter. Run state isn't on disk: it stays unknown."""
    d = tasks_dir or LOCAL_TASKS_DIR
    rows = []
    if not d.is_dir():
        return rows
    for skill in sorted(d.glob("*/SKILL.md")):
        if skill.parent.name.startswith("_"):
            continue
        m = re.match(r"---\s*\n(.*?)\n---", skill.read_text(encoding="utf-8", errors="replace"), re.DOTALL)
        name = None
        if m:
            nm = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.MULTILINE)
            name = nm.group(1).strip("'\"") if nm else None
        rows.append({"name": name or skill.parent.name, "last_run": "unknown", "status": "unknown",
                     "next_run": "unknown", "note": "local task; enabled and last run not readable from disk"})
    return rows


def actions_row(name: str, workflow: str, repo: str = GH_REPO) -> dict:
    runs = gh_json(["run", "list", "-R", repo, "--workflow", workflow, "--limit", "1",
                    "--json", "conclusion,status,createdAt"])
    if not runs:
        return {"name": name, "last_run": "unknown", "status": "unknown", "next_run": "unknown",
                "note": f"GitHub Actions {workflow}: no run data"}
    r = runs[0]
    conclusion = r.get("conclusion") or r.get("status") or "unknown"
    status = {"success": "succeeded", "failure": "failed", "in_progress": "running",
              "queued": "running"}.get(conclusion, conclusion)
    return {"name": name, "last_run": (r.get("createdAt") or "unknown")[:10], "status": status,
            "next_run": "unknown", "note": f"GitHub Actions {workflow}"}


def is_public_repo(full_name: str) -> bool | None:
    """True only when GitHub says PUBLIC; None when the lookup fails."""
    found = gh_json(["repo", "view", full_name, "--json", "visibility"])
    if not isinstance(found, dict) or not found.get("visibility"):
        return None
    return found["visibility"] == "PUBLIC"


def repo_health_counts(repos: list[str] | None = None,
                       private: set[str] | None = None) -> tuple[dict[str, int], list[dict]] | None:
    """Open bot:repo-health issue counts and direct issue links, public repos only. The report is
    published in a public repo, so a private repo gets no count, title or link. None (unknown) when
    a search or a visibility check fails: a hidden issue must not read as zero open."""
    closed = {n.lower() for n in private or ()}
    visible: dict[str, bool] = {}
    counts: dict[str, int] = {}
    links: list[dict] = []
    for owner in HEALTH_OWNERS:
        found = gh_json(["search", "issues", "--owner", owner, "--label", "bot:repo-health", "--state", "open",
                         "--json", "repository,number,url,title", "--limit", "200"])
        if found is None:
            return None
        for it in found:
            repository = it.get("repository") or {}
            name = repository.get("name") or "unknown"
            full_name = repository.get("nameWithOwner") or f"{owner}/{name}"
            if name.lower() in closed or full_name.lower() in closed:
                continue
            if full_name not in visible:
                visible[full_name] = is_public_repo(full_name)
            if visible[full_name] is None:
                return None
            if not visible[full_name]:
                continue
            counts[name] = counts.get(name, 0) + 1
            url = it.get("url") or f"https://github.com/{full_name}/issues?q=is%3Aissue+is%3Aopen+label%3Abot%3Arepo-health"
            links.append({"repo": name, "number": it.get("number"), "title": it.get("title"), "url": url})
    for r in repos or []:
        if r.lower() not in closed:
            counts.setdefault(r, 0)
    return counts, links


def auto_routines(repos: list[str] | None = None, tasks_dir: Path | None = None,
                  private: set[str] | None = None) -> dict:
    rows = local_task_rows(tasks_dir)
    rows += [actions_row(n, w) for n, w in HEALTH_WORKFLOWS]
    health = repo_health_counts(repos, private)
    if health is None:
        counts, links = None, []
    else:
        counts, links = health
    if counts is None:
        rows.append({"name": "repo-health issues", "last_run": "unknown", "status": "unknown", "next_run": "unknown",
                     "note": "gh lookup failed; open issue count unknown"})
    else:
        total = sum(counts.values())
        detail = ", ".join(f"{r} {n}" for r, n in sorted(counts.items()) if n) or "none open"
        rows.append({"name": "repo-health issues", "last_run": "unknown", "status": "issues" if total else "clean",
                     "next_run": "unknown", "note": f"{total} open in public repos: {detail}"})
    return {"routines": rows, "quota": None, "repo_health_issues": counts, "repo_health_issue_links": links}
