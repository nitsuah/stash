"""Calls to the GitHub CLI."""
from __future__ import annotations

import json
import subprocess

GH_TIMEOUT = 60


def run_gh(args: list[str]) -> tuple[int, str, str]:
    """Run `gh`; returns (returncode, stdout, stderr). returncode -1 when gh is missing or times out."""
    try:
        p = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=GH_TIMEOUT)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return -1, "", "gh unavailable"
    return p.returncode, p.stdout, p.stderr


def gh_json(args: list[str]):
    """Parsed JSON from `gh`, or None when the call fails (callers then report 'unknown')."""
    rc, out, _ = run_gh(args)
    if rc != 0:
        return None
    try:
        return json.loads(out)
    except ValueError:
        return None
