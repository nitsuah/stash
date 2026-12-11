"""stash is public: what may be published about private repos."""
from __future__ import annotations

import re


def public_view(t: dict, private: set[str]) -> dict:
    """stash is public: private repos keep title, ref and priority only."""
    if t["repo"] not in private:
        return t
    # ref keeps only a file:line locator; anything else (e.g. a section name) is dropped.
    ref = t.get("ref") or ""
    safe_ref = ref if re.fullmatch(r"(docs/)?TASKS\.md(:\d+)?", ref) else "TASKS.md"
    return {**t, "ref": safe_ref, "criteria": None, "owner": None, "section": None}


def private_names(repos: list[dict]) -> set[str]:
    """Every name a private scope.md repo goes by, in or out of SOTU scope."""
    return {n for r in repos if r["private"] for n in (r["repo"], r["full_name"])}


def mentions_private(text: str, private: set[str]) -> bool:
    return any(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text or "", re.IGNORECASE) for n in private)


def public_findings(items: list[dict], private: set[str]) -> list[dict]:
    """stash is public: drop a findings-ledger row or priority that names a private repo anywhere,
    including rows shared with a public repo. Redacting part of free text can't be trusted."""
    return [i for i in items if not mentions_private(" ".join(str(v) for v in i.values()), private)]


def public_lines(text: str | None, private: set[str]) -> str | None:
    """Free text from outside (vigil's digest): drop each line that names a private repo."""
    if text is None:
        return None
    return "\n".join(line for line in text.splitlines() if not mentions_private(line, private))


def public_baseline(prev: dict | None, private: set[str]) -> dict | None:
    """Filter ledger rows from the previous run too, or the delta would list them again as "closed"."""
    if not prev:
        return prev
    return {**prev, "needs_you": [i for i in prev.get("needs_you", [])
                                  if i.get("kind") != "ledger" or public_findings([i], private)]}
