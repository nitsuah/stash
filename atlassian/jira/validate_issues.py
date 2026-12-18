"""Issue-level helpers shared by the validator suites."""

import time
from typing import Any

try:
    from .validate_client import JiraClient
    from .validate_models import SYMBOL, Result, Status, Suite
except ImportError:  # script mode
    from validate_client import JiraClient
    from validate_models import SYMBOL, Result, Status, Suite


# ---------------------------------------------------------------------------
# Issue helpers
# ---------------------------------------------------------------------------


def get_transitions(client: JiraClient, issue_key: str) -> list[dict]:
    r = client.get(f"/rest/api/3/issue/{issue_key}/transitions")
    r.raise_for_status()
    return r.json().get("transitions", [])


def transition_issue(client: JiraClient, issue_key: str, target_status: str,
                     resolution_name: str | None = None) -> tuple[bool, str]:
    transitions = get_transitions(client, issue_key)
    match = next((t for t in transitions if t["to"]["name"].lower() == target_status.lower()), None)
    if not match:
        available = [t["to"]["name"] for t in transitions]
        return False, f"No transition to '{target_status}' found. Available: {available}"
    body: dict[str, Any] = {"transition": {"id": match["id"]}}
    if resolution_name:
        body["fields"] = {"resolution": {"name": resolution_name}}
    r = client.post(f"/rest/api/3/issue/{issue_key}/transitions", body)
    if r.status_code in (200, 204):
        return True, f"Transitioned to '{target_status}'"
    return False, f"HTTP {r.status_code}: {r.text[:200]}"


def get_issue(client: JiraClient, issue_key: str) -> dict:
    r = client.get(f"/rest/api/3/issue/{issue_key}")
    r.raise_for_status()
    return r.json()


def add_comment(client: JiraClient, issue_key: str, body_text: str) -> dict:
    body = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [{"type": "paragraph", "content": [{"type": "text", "text": body_text}]}],
        }
    }
    r = client.post(f"/rest/api/3/issue/{issue_key}/comment", body)
    r.raise_for_status()
    return r.json()


def delete_issue(client: JiraClient, issue_key: str) -> bool:
    r = client.delete(f"/rest/api/3/issue/{issue_key}")
    return r.status_code == 204


def comment_failures(client: JiraClient, issue_key: str, suite: Suite,
                     label: str = "") -> None:
    """Post one comment listing all FAILs — only when failures exist.

    Skipped on a clean run so a passing execution never comments on test
    tickets and inadvertently triggers the reporter-reopen automation.
    """
    failures = [r for r in suite.results if r.status == Status.FAIL]
    if not failures:
        return
    prefix = f"[{label}] " if label else ""
    lines = [f"{prefix}VALIDATOR FAILURES on {issue_key}:"]
    for r in failures:
        lines.append(f"  {SYMBOL[Status.FAIL]}{r.name}: {r.message}")
        if r.details:
            lines.append(f"      → {r.details}")
    add_comment(client, issue_key, "\n".join(lines))


def assert_resolution_cleared(client: JiraClient, issue_key: str,
                               context: str, suite: Suite) -> None:
    """Fetch the issue and fail if resolution is not null."""
    issue = get_issue(client, issue_key)
    res = issue["fields"].get("resolution")
    if res is None:
        suite.add(Result(f"Resolution cleared ({context})", Status.PASS, "null as expected"))
    else:
        suite.add(Result(f"Resolution cleared ({context})", Status.FAIL,
                         f"still '{res['name']}'"))


def check_reporter_reopen(client: JiraClient, issue_key: str, suite: Suite,
                          label: str, pause: int = 5) -> None:
    """Comment as reporter, wait, verify status moved to Reopened."""
    add_comment(client, issue_key, f"[{label}] Reopening for validation — automated test.")
    suite.add(Result(f"{label}: Reporter-comment posted", Status.PASS,
                     f"pausing {pause}s for automation…"))
    time.sleep(pause)
    issue = get_issue(client, issue_key)
    status_now = issue["fields"]["status"]["name"]
    if status_now.lower() == "reopened":
        suite.add(Result(f"{label}: Reporter-comment → Reopened", Status.PASS,
                         f"status is '{status_now}'"))
        assert_resolution_cleared(client, issue_key, f"{label} reopen", suite)
    else:
        suite.add(Result(f"{label}: Reporter-comment → Reopened", Status.WARN,
                         f"status is '{status_now}' — automation may not have fired"))
