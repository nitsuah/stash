"""What changed since the previous sotu-data.json."""
from __future__ import annotations


def _item_key(t: dict) -> str:
    return f"{t.get('repo')}|{t.get('title') or t.get('finding') or t.get('id')}"


def _brief(t: dict) -> dict:
    return {"repo": t.get("repo"), "title": t.get("title") or t.get("finding"), "priority": t.get("priority")}


def _same_item(old: dict, new: dict) -> bool:
    """The same task under a reworded display title: same repo, and the same acceptance criteria
    or an old title that was cut off with "...". `ref` carries a line number, so it is not used."""
    if old.get("repo") != new.get("repo"):
        return False
    if old.get("criteria") and old.get("criteria") == new.get("criteria"):
        return True
    a, b = old.get("title") or "", new.get("title") or ""
    short, full = sorted((a, b), key=len)
    return short.endswith("...") and len(short) > 40 and full.startswith(short[:-3])


def _diff(prev: list[dict], cur: list[dict], moved_fields: tuple[str, ...] = ()) -> dict:
    p = {_item_key(t): t for t in prev}
    c = {_item_key(t): t for t in cur}
    gone = [k for k in p if k not in c]
    added = [k for k in c if k not in p]
    for old in gone:
        hits = [k for k in added if _same_item(p[old], c[k])]
        # Pair only an unambiguous match (criteria text can be shared by several tasks).
        if len(hits) == 1 and sum(_same_item(p[g], c[hits[0]]) for g in gone if g in p) == 1:
            p = {(hits[0] if k == old else k): v for k, v in p.items()}
            added.remove(hits[0])
    out = {"new": [_brief(c[k]) for k in c if k not in p], "closed": [_brief(p[k]) for k in p if k not in c]}
    if moved_fields:
        out["moved"] = [{**_brief(c[k]), "from": {f: p[k].get(f) for f in moved_fields},
                         "to": {f: c[k].get(f) for f in moved_fields}}
                        for k in c if k in p and any(p[k].get(f) != c[k].get(f) for f in moved_fields)]
    return out


def compute_delta(prev: dict | None, cur: dict) -> dict:
    """Changes against the previous run's JSON. `empty` is False when there is no baseline."""
    if not prev:
        return {"previous": None, "empty": False, "note": "no previous sotu-data.json"}
    d = {"previous": prev.get("generated_at"),
         "tasks": _diff(prev.get("tasks", []), cur.get("tasks", []), ("priority", "status")),
         "needs_you": _diff(prev.get("needs_you", []), cur.get("needs_you", [])),
         "kickoff": _diff(prev.get("kickoff", []), cur.get("kickoff", []))}
    current_repos = set((cur.get("scope") or {}).get("repos") or [])
    if current_repos:
        d["tasks"]["out_of_scope"] = [item for item in d["tasks"]["closed"] if item.get("repo") not in current_repos]
        d["tasks"]["closed"] = [item for item in d["tasks"]["closed"] if item.get("repo") in current_repos]
    d["kickoff"]["removed"] = d["kickoff"].pop("closed", [])
    d["empty"] = not any(d[s][k] for s in ("tasks", "needs_you", "kickoff") for k in d[s])
    return d


def delta_markdown(d: dict, cap: int = 8) -> list[str]:
    L = ["## Changes since last run\n"]
    if d.get("previous") is None:
        return L + ["- no previous run to compare\n"]
    if d["empty"]:
        return L + ["- nothing changed\n"]
    for section, label in (("needs_you", "Needs you"), ("kickoff", "Kickoff"), ("tasks", "Tasks")):
        for kind, items in d[section].items():
            if not items:
                continue
            shown = [f"{i['repo']}: {i['title']}" + (f" ({i['from']} -> {i['to']})" if kind == "moved" else "")
                     for i in items[:cap]]
            more = f" (+{len(items) - cap} more)" if len(items) > cap else ""
            names = {("kickoff", "removed"): "Kickoff removed from queue", ("tasks", "new"): "Tasks added",
                     ("tasks", "closed"): "Tasks closed", ("tasks", "moved"): "Tasks moved",
                     ("tasks", "out_of_scope"): "Tasks out of scope"}
            display_label = names.get((section, kind), label)
            L.append(f"- {display_label} ({len(items)}): " + "; ".join(shown) + more)
    return L + [""]
