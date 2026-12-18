#!/usr/bin/env python3
"""State of the Union data builder for the week-sotu routine (see agent/prompts/SOTU.md).

Deterministic: gathers open work and routine health into one JSON file plus a
Markdown summary, so the routine only has to add a short "focus" note instead of
hand-writing a report. Standard library only.

Scope: tier 1 and 2 repos only. Tiers come from vigil's live `repos[].tier`
(GET /api/context) when VIGIL_MCP_KEY is set, else from scope.md's Tier column;
disagreements are reported as drift so scope.md can be corrected.

Sources, in order:
  1. Each in-scope repo's TASKS.md (root or docs/), read from the local clone's
     origin default branch right after a fetch, parsed with vigil's rules. This is
     the default because vigil's task cache lags same-day merges by hours.
  2. vigil MCP `get_open_tasks` instead, only with --vigil-tasks.
  3. Open rows in agent/reports/findings-ledger.md.
  4. Routine health: by default (`--routines auto`) built here from the local scheduled-task
     SKILL.md files, `gh run list` for the obn-health and repo-health workflows, and the open
     `bot:repo-health` issue count per repo. Anything it can't determine is "unknown", never
     guessed. `--routines path.json` still takes a routine-written JSON (e.g. to add quota);
     `--routines none` skips routine health.

stash is public: routine health counts public repos only, and ledger rows, priorities and digest
lines that name a private repo are left out. Private repos' tasks keep title, ref and priority.

Also: a `delta` block against the previous sotu-data.json (new / closed / moved items), and
with --verify-hints a sidecar sotu-verify.json of merged-PR and path evidence per item.

Usage:
  python agent/scripts/sotu.py [--routines auto|none|path.json] [--verify-hints] [--no-vigil]
                               [--vigil-tasks] [--all-tiers]
Writes agent/reports/sotu/sotu-data.json and agent/reports/sotu/sotu-<YYYY>-W<ww>.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os  # noqa: F401
import re  # noqa: F401
import subprocess  # noqa: F401  (check-tasks-format.py uses sotu.subprocess)
import sys
import urllib.request  # noqa: F401
from pathlib import Path

# The pieces live in sotu_lib/ beside this file. Callers load sotu.py by path, so say where.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sotu_lib.sotu_delta import (  # noqa: E402
    _brief,
    _diff,
    _item_key,
    _same_item,
    compute_delta,
    delta_markdown,
)
from sotu_lib.sotu_gh import (  # noqa: E402
    GH_TIMEOUT,
    gh_json,
    run_gh,
)
from sotu_lib.sotu_markdown import (  # noqa: E402
    to_markdown,
)
from sotu_lib.sotu_paths import (  # noqa: E402
    LEDGER,
    OUT_DIR,
    SCOPE,
    STASH,
)
from sotu_lib.sotu_privacy import (  # noqa: E402
    mentions_private,
    private_names,
    public_baseline,
    public_findings,
    public_lines,
    public_view,
)
from sotu_lib.sotu_rank import (  # noqa: E402
    HUMAN_OWNER,
    INITIATIVE,
    PRIO_RANK,
    PRIO_SCORE,
    ROUTINE_CANDIDATE,
    classify,
    kickoff_prompt,
)
from sotu_lib.sotu_routines import (  # noqa: E402
    GH_REPO,
    HEALTH_OWNERS,
    HEALTH_WORKFLOWS,
    LOCAL_TASKS_DIR,
    actions_row,
    auto_routines,
    is_public_repo,
    local_task_rows,
    repo_health_counts,
)
from sotu_lib.sotu_scope import (  # noqa: E402
    GIT_TIMEOUT,
    SCOPE_TIERS,
    apply_tiers,
    fetch_all,
    git,
    git_show,
    norm_tier,
    tracked_repos,
)
from sotu_lib.sotu_tasks import (  # noqa: E402
    PARKED,
    ledger_items,
    local_tasks,
    parse_tasks,
)
from sotu_lib.sotu_verify import (  # noqa: E402
    STOPWORDS,
    _backtick_paths,
    _keywords,
    _since,
    build_verify,
    verify_items,
)
from sotu_lib.sotu_vigil import (  # noqa: E402
    _CONTEXT_FAILED,
    VIGIL_CONTEXT_URL,
    VIGIL_URL,
    vigil_context,
    vigil_metrics_digest,
    vigil_tasks,
    vigil_tiers,
)

# The names this module has always offered, wherever they live now.
__all__ = [
    "GH_REPO",
    "GH_TIMEOUT",
    "GIT_TIMEOUT",
    "HEALTH_OWNERS",
    "HEALTH_WORKFLOWS",
    "HUMAN_OWNER",
    "INITIATIVE",
    "LEDGER",
    "LOCAL_TASKS_DIR",
    "OUT_DIR",
    "PARKED",
    "PRIO_RANK",
    "PRIO_SCORE",
    "ROUTINE_CANDIDATE",
    "SCOPE",
    "SCOPE_TIERS",
    "STASH",
    "STOPWORDS",
    "VIGIL_CONTEXT_URL",
    "VIGIL_URL",
    "_CONTEXT_FAILED",
    "_backtick_paths",
    "_brief",
    "_diff",
    "_item_key",
    "_keywords",
    "_same_item",
    "_since",
    "actions_row",
    "apply_tiers",
    "auto_routines",
    "build",
    "build_verify",
    "classify",
    "compute_delta",
    "delta_markdown",
    "fetch_all",
    "gh_json",
    "git",
    "git_show",
    "is_public_repo",
    "kickoff_prompt",
    "ledger_items",
    "local_task_rows",
    "local_tasks",
    "main",
    "mentions_private",
    "norm_tier",
    "parse_tasks",
    "private_names",
    "public_baseline",
    "public_findings",
    "public_lines",
    "public_view",
    "repo_health_counts",
    "run_gh",
    "to_markdown",
    "tracked_repos",
    "verify_items",
    "vigil_context",
    "vigil_metrics_digest",
    "vigil_tasks",
    "vigil_tiers",
]


def build(routines_path: str | None, use_vigil: bool, fetch: bool = True, all_tiers: bool = False,
          vigil_task_source: bool = False) -> dict:
    all_repos = tracked_repos()
    live = vigil_tiers() if use_vigil else None
    drift = apply_tiers(all_repos, live)
    repos = all_repos if all_tiers else [r for r in all_repos if r["tier"] in SCOPE_TIERS]
    if not repos:
        raise SystemExit("build: no tier 1/2 repos in scope (vigil tiers unreadable and scope.md Tier column empty?)")
    in_scope = {r["repo"] for r in repos}
    out_of_scope = {r["repo"] for r in all_repos} - in_scope
    tier_by = {r["repo"]: r["tier"] for r in all_repos}
    by_name = {r["repo"]: r for r in repos}
    private = {r["repo"] for r in repos if r["private"]}
    closed = private_names(all_repos)
    stale = fetch_all(repos) if fetch else []
    tasks = vigil_tasks(repos) if use_vigil and vigil_task_source else None
    source, missing = ("vigil", [])
    if tasks is None:
        tasks, missing = local_tasks(repos)
        source = "local TASKS.md"
    else:
        # vigil doesn't index every tracked repo; fill the gaps from TASKS.md so none silently drop out.
        covered = {t["repo"] for t in tasks}
        gaps = [r for r in repos if r["repo"] not in covered]
        if gaps:
            extra, missing = local_tasks(gaps)
            tasks += extra
            filled = sorted({t["repo"] for t in extra})
            if filled:
                source = f"vigil + local TASKS.md ({', '.join(filled)})"
    tasks = [classify({**public_view(t, private), "tier": tier_by.get(t["repo"], "-")})
             for t in tasks if t["repo"] in in_scope]
    tasks.sort(key=lambda t: (PRIO_RANK.get(t["priority"], 4), t["status"] != "in-progress", t["repo"]))
    # Ledger rows for out-of-scope repos drop out; cross-cutting rows (e.g. "cloud routines") stay.
    ledger = public_findings([i for i in ledger_items() if i["repo"] not in out_of_scope], closed)

    needs_you = [dict(kind="task", **t) for t in tasks
                 if (t.get("owner") and HUMAN_OWNER.search(t["owner"])) or t["title"].lower().startswith("manual step")]
    needs_you += [dict(kind="ledger", **i) for i in ledger if i["class"] == "human"]

    human_refs = {(i["repo"], i.get("ref")) for i in needs_you}
    kickoff, seen, n_init = [], set(), 0
    for t in sorted(tasks, key=lambda t: -t["score"]):
        if t["score"] < 30 or (t["repo"], t["ref"]) in human_refs or t.get("parked") or PARKED.search(t["title"]):
            continue
        # One app item per repo; up to 2 initiatives so cross-repo work competes without crowding out apps.
        if t["initiative"]:
            if n_init >= 2:
                continue
            n_init += 1
        elif t["repo"] in seen:
            continue
        seen.add(t["repo"])
        kickoff.append({**t, "prompt": kickoff_prompt(t, by_name)})
        if len(kickoff) == 5:
            break
    initiatives = [t for t in tasks if t["initiative"] and not t.get("parked")]

    today = dt.date.today()
    aging = [i for i in ledger if i["seen"] >= 3 or (today - dt.date.fromisoformat(i["first_seen"])).days > 21]
    if routines_path == "auto":
        routines = auto_routines([r["repo"] for r in all_repos], private=closed)
    elif routines_path and routines_path != "none":
        routines = json.loads(Path(routines_path).read_text(encoding="utf-8"))
    else:
        routines = {}
    prio_path = OUT_DIR / "priorities.json"  # curated top initiatives + WSJF top 5 (SOTU.md step 5)
    priorities = json.loads(prio_path.read_text(encoding="utf-8")) if prio_path.exists() else {}
    # Same rule as ledger rows: repo-specific entries for out-of-scope repos drop out of the
    # output (the source file is left for SOTU.md step 7); cross-cutting entries stay.
    for key in ("initiatives", "top5"):
        if isinstance(priorities.get(key), list):
            priorities[key] = public_findings(
                [p for p in priorities[key] if p.get("repo") not in out_of_scope], closed)
    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "source": source, "missing_tasks_file": missing, "stale_refs": stale,
        "counts": {p or "none": sum(1 for t in tasks if t["priority"] == p) for p in ("P0", "P1", "P2", "P3", None)},
        "needs_you": needs_you, "kickoff": kickoff, "aging": aging, "initiatives": initiatives,
        "tasks": tasks,
        "scope": {"tiers": "all" if all_tiers else sorted(SCOPE_TIERS), "repos": sorted(in_scope),
                  "excluded": sorted(out_of_scope), "tier_source": "vigil" if live is not None else "scope.md"},
        "tier_drift": drift,
        "ledger_open": ledger,
        "routines": routines.get("routines", []), "quota": routines.get("quota"),
        "repo_health_issues": routines.get("repo_health_issues"),
        "repo_health_issue_links": routines.get("repo_health_issue_links", []),
        "priorities": priorities,
        "metrics_digest": public_lines(vigil_metrics_digest() if use_vigil else None, closed),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--routines", default="auto",
                    help="'auto' (default): build routine health here; 'none': skip; or a JSON path with "
                         "{routines: [...], quota: {...}} written by the routine")
    ap.add_argument("--verify-hints", action="store_true",
                    help="also write sotu-verify.json: merged-PR and path evidence for Needs-you, kickoff, P0/P1 items")
    ap.add_argument("--no-vigil", action="store_true", help="skip vigil (tiers fall back to scope.md)")
    ap.add_argument("--vigil-tasks", action="store_true", help="read tasks from vigil's cache instead of TASKS.md")
    ap.add_argument("--no-fetch", action="store_true", help="don't git fetch the tracked repos first")
    ap.add_argument("--all-tiers", action="store_true", help="include tier 3/4 and unregistered repos")
    args = ap.parse_args()
    data = build(args.routines, not args.no_vigil, not args.no_fetch, args.all_tiers, args.vigil_tasks)
    prev_path = OUT_DIR / "sotu-data.json"
    try:
        prev = json.loads(prev_path.read_text(encoding="utf-8")) if prev_path.exists() else None
    except ValueError:
        prev = None
    data["delta"] = compute_delta(public_baseline(prev, private_names(tracked_repos())), data)
    data["tasks"].sort(key=lambda t: (t["tier"], t["repo"], PRIO_RANK.get(t["priority"], 4)))
    y, w, _ = dt.date.today().isocalendar()
    week = f"{y}-W{w:02d}"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "sotu-data.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    (OUT_DIR / f"sotu-{week}.md").write_text(to_markdown(data, week), encoding="utf-8")
    if args.verify_hints:
        repos = {r["repo"]: r for r in tracked_repos()}
        verify = build_verify(data, repos)
        (OUT_DIR / "sotu-verify.json").write_text(json.dumps(verify, indent=1), encoding="utf-8")
        print(f"sotu: verify hints for {len(verify['items'])} items, "
              f"{sum(1 for i in verify['items'] if i['skip_model'])} skip_model, all_skip={verify['all_skip']}")
    print(f"sotu: {len(data['tasks'])} tasks ({data['source']}), {len(data['needs_you'])} need you, "
          f"{len(data['kickoff'])} kickoff, {len(data['aging'])} aging -> agent/reports/sotu/sotu-{week}.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
