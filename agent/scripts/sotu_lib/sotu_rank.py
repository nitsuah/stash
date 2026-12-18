"""Priority weights, initiative detection and kickoff prompts."""
from __future__ import annotations

import re

PRIO_RANK = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, None: 4}
HUMAN_OWNER = re.compile(r"\b(you|austin|human|manual|owner)\b", re.IGNORECASE)
# Portfolio initiatives: work that applies across repos (often filed in stash, e.g. "diagrams and
# screenshots for app repos"). They are weighted against single-app items in the kickoff queue.
INITIATIVE = re.compile(r"\b(every|each|all|app|tracked) repos?\b|cross-repo|portfolio|best practice|"
                        r"README|agent PR|TASKS\.md everywhere|routines?\b|PMO|DAILY|TIRE|CI-generated", re.IGNORECASE)
# Initiatives that act on other routines' output (reports, ledger, notes, runs) are candidates for a routine.
ROUTINE_CANDIDATE = re.compile(r"\b(routines?|DAILY|PMO|TIRE|audit|report|ledger|generator|runs?|checks?|lists?|reads?)\b", re.IGNORECASE)
PRIO_SCORE = {"P0": 100, "P1": 60, "P2": 30, "P3": 10, None: 5}


def kickoff_prompt(t: dict, repos: dict) -> str:
    path = repos.get(t["repo"], {}).get("path", t["repo"])
    crit = f" Acceptance criteria: {t['criteria']}" if t.get("criteria") else ""
    return (f"Kick off {t['repo']} ({path}): \"{t['title']}\" ({t['ref']}, {t['priority'] or 'unprioritized'}). "
            f"Read the item and its sub-bullets in TASKS.md, confirm scope with me in 3 bullets, then work on a "
            f"feature branch with a PR; run tests in Docker.{crit}")


def classify(t: dict) -> dict:
    text = f"{t['title']} {t.get('section') or ''}"
    initiative = (t["repo"] == "stash" and bool(INITIATIVE.search(text))) or bool(
        re.search(r"\b(every|all|each) repos?\b", t["title"], re.IGNORECASE))
    t["initiative"] = initiative
    t["routine_candidate"] = initiative and bool(ROUTINE_CANDIDATE.search(t["title"]))
    # Initiatives reach every tracked repo, so they get 1.5x; single-app items keep their own priority
    # weight, plus a small bump for tier 1 apps. A P1 app item still outranks a P2 initiative.
    score = PRIO_SCORE.get(t["priority"], 5) * (1.5 if initiative else 1.0)
    if not initiative and t.get("tier") == "1":
        score += 5
    t["score"] = round(score, 1)
    return t
