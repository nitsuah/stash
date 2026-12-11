"""Open work from each repo's TASKS.md and from the findings ledger."""
from __future__ import annotations

import re
import sys

from sotu_lib.sotu_paths import LEDGER, STASH
from sotu_lib.sotu_scope import git_show

PARKED = re.compile(r"(20\d\d)[- ]Q[1-4]|\bdeferred\b|\bon hold\b|\bblocked\b", re.IGNORECASE)


def parse_tasks(text: str, repo: str, rel: str) -> list[dict]:
    """vigil's rules: sub-bullet Priority > inline tag > heading; [/] or 'In Progress' = in-progress."""
    tasks, heading_prio, section, current = [], None, None, None
    for n, line in enumerate(text.splitlines(), 1):
        h = re.match(r"^(#{2,4})\s+(.*)", line)
        if h:
            section = h.group(2).strip()
            m = re.search(r"\bP([0-3])\b", section)
            heading_prio = f"P{m.group(1)}" if m else (None if h.group(1) == "##" else heading_prio)
            current = None
            continue
        item = re.match(r"^(\s*)- \[( |/)\]\s+(.*)", line)
        if item and len(item.group(1)) <= 1:
            full = item.group(3).replace("**", "").strip()
            title = full
            inline = re.search(r"[\[(]P([0-3])\b", title)
            current = {
                "repo": repo, "title": title, "ref": f"{rel}:{n}",
                "priority": f"P{inline.group(1)}" if inline else heading_prio,
                "status": "in-progress" if item.group(2) == "/" or (section or "").lower().startswith("in progress") else "todo",
                "owner": None, "section": section, "criteria": None,
                "parked": bool(PARKED.search(full)),
            }
            tasks.append(current)
            continue
        sub = re.match(r"^\s+- (Priority|Owner|Assignee|Acceptance Criteria|Status|Blocker|Blocked on):\s*(.*)", line)
        if current and sub:
            key, val = sub.group(1), sub.group(2).strip()
            if key in ("Status", "Blocker", "Blocked on"):
                # "Status: on hold ..." / "Blocked on: ..." parks the item (kept out of the kickoff queue)
                current["parked"] = current["parked"] or key != "Status" or bool(PARKED.search(val))
            elif key == "Priority":
                m = re.search(r"P([0-3])", val)
                current["priority"] = f"P{m.group(1)}" if m else current["priority"]
            elif key in ("Owner", "Assignee"):
                current["owner"] = val
            else:
                current["criteria"] = val[:300]
        elif line.strip() and not line.startswith(" "):
            current = None
    return tasks


def local_tasks(repos: list[dict]) -> tuple[list[dict], list[str]]:
    tasks, missing = [], []
    for r in repos:
        text = rel = None
        # 1) local clone (freshest after fetch)
        for candidate in ("TASKS.md", "docs/TASKS.md"):
            text = git_show(r["path"], candidate)
            if text:
                rel = candidate
                break
            # empty file doesn't stop the search; try next candidate
        # 2) vault mirror (agent/repos/<repo>/) when clone missing or stale
        if not text:
            mirror = STASH / "agent" / "repos" / r["repo"]
            for candidate in ("TASKS.md", "docs/TASKS.md"):
                p = mirror / candidate
                if p.is_file():
                    try:
                        text = p.read_text(encoding="utf-8")
                    except (OSError, UnicodeDecodeError) as exc:
                        print(f"skipping {p}: {exc}", file=sys.stderr)
                        continue
                    if text:
                        rel = f"vault:{candidate}"
                        break
        if not text:
            missing.append(r["repo"])
            continue
        tasks += parse_tasks(text, r["repo"], rel)
    return tasks, missing


def ledger_items() -> list[dict]:
    items = []
    if not LEDGER.exists():
        return items
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| F-"):
            continue
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) < 10 or c[8] not in ("open", "pr-open", "blocked"):
            continue
        items.append({"id": c[0], "first_seen": c[1], "seen": int(c[3]) if c[3].isdigit() else 1, "repo": c[5],
                      "finding": c[6], "class": c[7], "status": c[8], "link": c[9]})
    return items
