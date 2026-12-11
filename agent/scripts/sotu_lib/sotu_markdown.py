"""The weekly Markdown report."""
from __future__ import annotations

from sotu_lib.sotu_delta import delta_markdown


def to_markdown(d: dict, week: str) -> str:
    L = [f"---\nkind: sotu\nweek: {week}\n---\n", f"# State of the Union — {week}\n",
         f"Generated {d['generated_at']} from {d['source']}. "
         f"Open tasks: " + ", ".join(f"{k} {v}" for k, v in d["counts"].items()) + ".\n",
         f"Scope: tier {', '.join(d['scope']['tiers']) if d['scope']['tiers'] != 'all' else 'all'} repos "
         f"per {d['scope']['tier_source']} ({', '.join(d['scope']['repos'])}). "
         f"Left out: {', '.join(d['scope']['excluded']) or 'none'}.\n",
         "<!-- focus -->\n"]
    if d.get("delta"):
        L += delta_markdown(d["delta"])
    if d.get("quota"):
        q = d["quota"]
        L.append(f"Quota: weekly {q.get('weekly')}%, 5-hour {q.get('five_hour')}% (resets {q.get('weekly_resets')}).\n")
    if d.get("metrics_digest"):
        L.append(d["metrics_digest"] + "\n")
    L.append("## Needs you\n")
    L += [f"- **{i['repo']}**: {i.get('title') or i.get('finding')} ({i.get('ref') or i.get('id')})" for i in d["needs_you"]] or ["- nothing"]
    L.append("\n## Kickoff queue\n")
    L += [f"{n}. **{t['repo']}** {t['priority']}{' (initiative)' if t['initiative'] else ''}: {t['title']} ({t['ref']})\n   > {t['prompt']}"
          for n, t in enumerate(d["kickoff"], 1)] or ["- nothing ready"]
    L.append("\n## Portfolio initiatives\n\nCross-repo work. A routine candidate acts on other routines' output.\n")
    L += [f"- {t['priority'] or '-'} {'[routine candidate] ' if t['routine_candidate'] else ''}{t['title']} ({t['repo']} {t['ref']})"
          for t in d["initiatives"]] or ["- none"]
    if d["routines"]:
        L.append("\n## Routine health\n\n| Routine | Last run | Status | Next | Notes / locations |\n|---|---|---|---|---|")
        for r in d["routines"]:
            note = r.get("note", "")
            if r.get("name") == "repo-health issues":
                links = d.get("repo_health_issue_links") or []
                locations = ", ".join(f"[{x['repo']}#{x['number']}]({x['url']})" if x.get("number") else f"[{x['repo']}]({x['url']})" for x in links)
                if locations:
                    note = f"{note}; issues: {locations}"
            L.append(f"| {r.get('name')} | {r.get('last_run', '')} | {r.get('status', '')} | {r.get('next_run', '')} | {note} |")
    L.append("\n## Findings aging (seen 3+ times or older than 21 days)\n")
    L += [f"- {i['id']} {i['repo']}: {i['finding']} ({i['class']}, {i['status']})" for i in d["aging"]] or ["- none"]
    L.append("\n## Open work by repo\n")
    repo = None
    low: dict[str, int] = {}
    for t in d["tasks"]:
        if t["priority"] in ("P3", None):
            low[t["repo"]] = low.get(t["repo"], 0) + 1
            continue
        if t["repo"] != repo:
            repo = t["repo"]
            L.append(f"\n### {repo} (tier {t['tier']})")
        L.append(f"- {t['priority']} {t['title']} ({t['ref']})")
    if low:
        L.append("\nP3 / unprioritized, counts only (full list in sotu-data.json): "
                 + ", ".join(f"{r} {n}" for r, n in sorted(low.items())) + ".")
    if d.get("tier_drift"):
        L.append("\nscope.md Tier column differs from vigil (update scope.md): "
                 + ", ".join(f"{x['repo']} vigil {x['vigil']} vs scope.md {x['scope_md']}" for x in d["tier_drift"]) + ".")
    if d.get("stale_refs"):
        L.append(f"\nFetch failed, tasks may be stale: {', '.join(d['stale_refs'])}.")
    if d["missing_tasks_file"]:
        L.append(f"\nNo TASKS.md found: {', '.join(d['missing_tasks_file'])}.")
    return "\n".join(L) + "\n"
