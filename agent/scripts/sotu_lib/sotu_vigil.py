"""Everything read from vigil: live tiers, the metrics digest and its task cache."""
from __future__ import annotations

import json
import os
import re  # noqa: F401
import sys
import urllib.request

from sotu_lib.sotu_scope import norm_tier
from sotu_lib.sotu_tasks import PARKED

VIGIL_URL = os.environ.get("VIGIL_MCP_URL", "https://vigil.nitsuah.io/api/mcp")
VIGIL_CONTEXT_URL = os.environ.get("VIGIL_CONTEXT_URL", "https://vigil.nitsuah.io/api/context")


_CONTEXT_FAILED: dict = {}  # sentinel: a failed read is cached by identity, so an empty-but-valid response is not mistaken for it
_CONTEXT_CACHE: dict | None = None


def vigil_context() -> dict | None:
    """Vigil's portfolio /api/context, read once per run. None when vigil can't be read."""
    global _CONTEXT_CACHE
    if _CONTEXT_CACHE is not None:
        return None if _CONTEXT_CACHE is _CONTEXT_FAILED else _CONTEXT_CACHE
    key = os.environ.get("VIGIL_MCP_KEY")
    if not key or not VIGIL_CONTEXT_URL.startswith("https://"):
        return None
    req = urllib.request.Request(VIGIL_CONTEXT_URL, headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            _CONTEXT_CACHE = json.load(resp)
    except Exception as exc:  # fall back to scope.md, but say why
        print(f"vigil context unavailable ({exc}); using scope.md's Tier column, no metrics digest", file=sys.stderr)
        _CONTEXT_CACHE = _CONTEXT_FAILED
        return None
    return _CONTEXT_CACHE


def vigil_tiers() -> dict[str, str] | None:
    """Live tiers from vigil's /api/context, keyed by repo name. None when vigil can't be read."""
    ctx = vigil_context()
    if ctx is None:
        return None
    return {r["name"]: norm_tier(r.get("tier")) for r in ctx.get("repos", []) if r.get("name")}


def vigil_metrics_digest() -> str | None:
    """The weekly delivery-metrics section vigil renders (vigil#456): the same numbers as its /metrics page."""
    ctx = vigil_context()
    digest = ((ctx or {}).get("metrics") or {}).get("digest")
    return digest if isinstance(digest, str) and digest.strip() else None


def vigil_tasks(repos: list[dict]) -> list[dict] | None:
    key = os.environ.get("VIGIL_MCP_KEY")
    if not key:
        return None
    if not VIGIL_URL.startswith("https://"):
        print("VIGIL_MCP_URL must be https; not sending the key. Using local TASKS.md", file=sys.stderr)
        return None
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": "get_open_tasks", "arguments": {"limit": 500}}}).encode()
    req = urllib.request.Request(VIGIL_URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.load(resp)
        rollup = json.loads(payload["result"]["content"][0]["text"])
    except Exception as exc:  # fall back to local parsing, but say why
        print(f"vigil unavailable ({exc}); using local TASKS.md", file=sys.stderr)
        return None
    names = {r["full_name"].lower(): r["repo"] for r in repos}
    out = []
    for t in rollup.get("tasks", []):
        repo = names.get((t.get("full_name") or "").lower(), t.get("repo"))
        out.append({"repo": repo, "title": t["title"].replace("**", ""), "ref": "TASKS.md",
                    "priority": t.get("priority"), "status": t.get("status"),
                    "owner": t.get("owner"), "section": t.get("section"), "criteria": None,
                    # vigil's rollup has no sub-bullets, so honor its own flag and the title/status text
                    "parked": bool(t.get("parked")) or bool(PARKED.search(f"{t['title']} {t.get('status') or ''}"))})
    return out
