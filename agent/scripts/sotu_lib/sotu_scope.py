"""The tracked repos: scope.md rows, tiers, and git access to their clones."""
from __future__ import annotations

import re
import subprocess
import sys

from sotu_lib.sotu_paths import SCOPE

# SOTU covers vigil tiers 1 and 2 only (T1 Critical, T2 Important). "-" = not registered in vigil.
SCOPE_TIERS = {"1", "2"}
GIT_TIMEOUT = 60


def norm_tier(raw: str | None) -> str:
    """'T1' / 'Tier 1' / '1' -> '1'; anything else (unregistered, '—') -> '-'."""
    m = re.search(r"([1-4])", raw or "")
    return m.group(1) if m else "-"


def apply_tiers(repos: list[dict], live: dict[str, str] | None) -> list[dict]:
    """Set each repo's tier (vigil wins over scope.md) and return the rows where scope.md disagrees."""
    drift = []
    for r in repos:
        if live is None:
            r["tier"] = r["scope_tier"]
            continue
        r["tier"] = live.get(r["repo"], "-")
        if r["tier"] != r["scope_tier"]:
            drift.append({"repo": r["repo"], "vigil": r["tier"], "scope_md": r["scope_tier"]})
    return drift


def tracked_repos() -> list[dict]:
    """Rows of scope.md's '## Tracked' table: name, local path, owner/repo."""
    # Columns are found by header name, so adding or reordering a column (the Tier
    # column, 2026-10-15) can't silently empty the list.
    repos, in_table, col = [], False, {}
    for line in SCOPE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_table = line.strip() == "## Tracked (active audit/automation scope)"
            continue
        if not in_table or not line.startswith("| ") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] == "Repo":
            col = {name.lower(): i for i, name in enumerate(cells)}
            continue
        if not col:
            continue
        def cell(name: str, cells: list[str] = cells) -> str:
            i = col.get(name)
            return cells[i] if i is not None and i < len(cells) else ""

        path = re.search(r"`([^`]+)`", cell("local path"))
        url = re.search(r"https://github\.com/([\w.-]+/[\w.-]+)", cell("github url"))
        if path and url:
            private = "private" in cell("visibility").lower()
            repos.append({"repo": cells[0], "path": path.group(1), "full_name": url.group(1), "private": private,
                          "scope_tier": norm_tier(cell("tier"))})
    if not repos:
        raise SystemExit(f"tracked_repos: no rows parsed from {SCOPE} (heading or column names changed?)")
    return repos


def git(path: str, *args: str) -> str:
    """Run git with a timeout. Paths come from scope.md (a trusted, version-controlled file)."""
    return subprocess.run(["git", "-C", path, *args], capture_output=True, text=True,
                          encoding="utf-8", check=True, timeout=GIT_TIMEOUT).stdout


def fetch_all(repos: list[dict]) -> list[str]:
    """Refresh origin refs so the report isn't built from stale clones. Returns repos whose fetch failed."""
    stale = []
    for r in repos:
        try:
            git(r["path"], "fetch", "-q", "origin")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as exc:
            print(f"fetch failed for {r['repo']} ({type(exc).__name__}); its tasks may be stale", file=sys.stderr)
            stale.append(r["repo"])
    return stale


def git_show(path: str, rel: str) -> str | None:
    for ref in ("origin/HEAD", "origin/main", "origin/master", "HEAD"):
        try:
            return git(path, "show", f"{ref}:{rel}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
        except subprocess.TimeoutExpired:
            print(f"git show timed out in {path}", file=sys.stderr)
            return None
    return None
