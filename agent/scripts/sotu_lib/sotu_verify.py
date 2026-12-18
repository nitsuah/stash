"""Merged-PR and path evidence per item (sotu-verify.json)."""
from __future__ import annotations

import datetime as dt
import re

from sotu_lib.sotu_delta import _item_key
from sotu_lib.sotu_gh import gh_json, run_gh

STOPWORDS = {"about", "after", "again", "also", "build", "check", "every", "first", "from", "into", "item",
             "make", "move", "needs", "other", "should", "some", "than", "that", "their", "them", "then",
             "there", "these", "this", "update", "using", "when", "which", "with", "work", "write"}


def _keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z0-9-]{4,}", text.lower()) if w not in STOPWORDS}


def _backtick_paths(text: str) -> list[str]:
    out = []
    for tok in re.findall(r"`([^`\s]+)`", text or ""):
        if tok.startswith("./"):
            tok = tok[2:]
        if re.fullmatch(r"[\w.@-]+(/[\w.@-]+)+/?|[\w-]+\.[A-Za-z0-9]{1,5}", tok) and ".." not in tok and tok not in out:
            out.append(tok)
    return out


def _since(t: dict, today: dt.date) -> tuple[str, str]:
    m = re.search(r"20\d\d-\d\d-\d\d", f"{t.get('first_seen') or ''} {t.get('title') or ''}")
    if m:
        return m.group(0), "item"
    return (today - dt.timedelta(days=28)).isoformat(), "default-28d"


def verify_items(data: dict) -> list[dict]:
    """Needs-you, kickoff and open P0/P1 items, deduped by repo+title."""
    seen, items = set(), []
    pools = [("needs_you", data.get("needs_you", [])), ("kickoff", data.get("kickoff", [])),
             ("p0p1", [t for t in data.get("tasks", []) if t.get("priority") in ("P0", "P1")])]
    for kind, pool in pools:
        for t in pool:
            k = _item_key(t)
            if k not in seen:
                seen.add(k)
                items.append({**t, "_kind": kind})
    return items


def build_verify(data: dict, repos: dict[str, dict], today: dt.date | None = None, max_path_checks: int = 15) -> dict:
    """Evidence per item. One `gh pr list` per repo. Private repos expose PR numbers/dates only."""
    today = today or dt.date.today()
    items = verify_items(data)
    delta = data.get("delta") or {}
    changed = set()
    for sec in ("needs_you", "kickoff", "tasks"):
        for kind in ("new", "moved"):
            changed |= {f"{i['repo']}|{i['title']}" for i in (delta.get(sec) or {}).get(kind, [])}
    no_baseline = delta.get("previous") is None
    since = {_item_key(t): _since(t, today) for t in items}
    by_repo: dict[str, list[dict]] = {}
    for t in items:
        by_repo.setdefault(t["repo"], []).append(t)
    prs: dict[str, list[dict] | None] = {}
    for repo, its in by_repo.items():
        meta = repos.get(repo)
        if not meta:
            prs[repo] = None
            continue
        earliest = min(since[_item_key(t)][0] for t in its)
        prs[repo] = gh_json(["pr", "list", "-R", meta["full_name"], "--state", "merged", "--search",
                             f"merged:>={earliest}", "--json", "number,title,body,mergedAt", "--limit", "100"])
    checks_left = max_path_checks
    out = []
    for t in items:
        repo, meta = t["repo"], repos.get(t["repo"], {})
        key = _item_key(t)
        since_date, src = since[key]
        kws = _keywords(t.get("title") or t.get("finding") or "")
        need = 1 if len(kws) <= 2 else 2
        hints, lookup_failed = [], prs.get(repo) is None
        for pr in prs.get(repo) or []:
            if (pr.get("mergedAt") or "")[:10] < since_date:
                continue
            hit = _keywords(f"{pr.get('title') or ''} {pr.get('body') or ''}") & kws
            if len(hit) >= need:
                h = {"number": pr["number"], "mergedAt": pr.get("mergedAt"), "matched": sorted(hit)}
                if not meta.get("private"):
                    h["title"] = pr.get("title")
                hints.append(h)
        path_checks = []
        if not meta.get("private") and meta.get("full_name"):
            for path in _backtick_paths(f"{t.get('title') or ''} {t.get('criteria') or ''}")[:3]:
                if checks_left <= 0:
                    path_checks.append({"path": path, "exists": None})
                    continue
                checks_left -= 1
                rc, _, err = run_gh(["api", f"repos/{meta['full_name']}/contents/{path}", "--silent"])
                path_checks.append({"path": path, "exists": True if rc == 0 else (False if "404" in err else None)})
        is_changed = no_baseline or key in changed
        no_evidence = not hints and all(c["exists"] is None for c in path_checks)
        out.append({"key": key, "kind": t["_kind"], "repo": repo, "title": t.get("title") or t.get("finding"),
                    "priority": t.get("priority"), "since": since_date, "since_source": src,
                    "pr_hints": hints, "path_checks": path_checks, "lookup_failed": lookup_failed,
                    "changed": is_changed, "skip_model": bool(no_evidence and not is_changed and not lookup_failed)})
    return {"generated_at": data.get("generated_at"), "items": out,
            "all_skip": all(i["skip_model"] for i in out), "delta_empty": bool(delta.get("empty"))}
