"""Suites 8-9: sub-task resolution gate and parent-link automation."""

import time

try:
    from .validate_client import JiraClient
    from .validate_issues import comment_failures, delete_issue, get_issue, transition_issue
    from .validate_models import Result, Status, Suite
except ImportError:  # script mode
    from validate_client import JiraClient
    from validate_issues import comment_failures, delete_issue, get_issue, transition_issue
    from validate_models import Result, Status, Suite


# ---------------------------------------------------------------------------
# Suite 8 — Sub-task resolution gate (Task parent AND Story parent)
# ---------------------------------------------------------------------------

def suite_subtask_resolution_gate(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Sub-task Resolution Gate")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    for parent_type in ("Task", "Story"):
        pr = client.post("/rest/api/3/issue", {"fields": {
            "project": {"key": project_key},
            "summary": f"[VALIDATOR] {parent_type} parent — resolution gate test",
            "issuetype": {"name": parent_type},
        }})
        if pr.status_code != 201:
            s.add(Result(f"Create {parent_type} parent", Status.FAIL, f"HTTP {pr.status_code}"))
            continue
        parent_key = pr.json()["key"]

        cr = client.post("/rest/api/3/issue", {"fields": {
            "project": {"key": project_key},
            "summary": f"[VALIDATOR] Open sub-task for {parent_type} gate test",
            "issuetype": {"name": "Sub-task"},
            "parent": {"key": parent_key},
        }})
        if cr.status_code != 201:
            s.add(Result(f"Create open Sub-task under {parent_type}", Status.FAIL,
                         f"HTTP {cr.status_code}"))
            delete_issue(client, parent_key)
            continue
        child_key = cr.json()["key"]
        s.add(Result(f"Setup: {parent_type} + open Sub-task", Status.PASS,
                     f"{parent_key} / {child_key}"))

        try:
            # Walk parent to the point where Done is available
            if parent_type == "Story":
                transition_issue(client, parent_key, "In Progress")
                transition_issue(client, parent_key, "In Testing")
            else:
                transition_issue(client, parent_key, "In Progress")

            # ── Step 1: try to resolve parent while child is still open ──────
            ok, msg = transition_issue(client, parent_key, "Done")
            if ok:
                issue = get_issue(client, parent_key)
                status = issue["fields"]["status"]["name"]
                if status.lower() == "done":
                    s.add(Result(f"{parent_type}: blocked with open sub-task (step 1)",
                                 Status.FAIL,
                                 "transition succeeded — gate automation not configured",
                                 details="Expected rejection or post-transition revert"))
                else:
                    s.add(Result(f"{parent_type}: blocked with open sub-task (step 1)",
                                 Status.WARN,
                                 f"API accepted but status is '{status}' — possible automation revert"))
            else:
                s.add(Result(f"{parent_type}: blocked with open sub-task (step 1)",
                             Status.PASS, "transition rejected as expected"))

            # ── Step 2: close the child sub-task ─────────────────────────────
            ok, msg = transition_issue(client, child_key, "Done")
            s.add(Result(f"{parent_type}: close child sub-task (step 2)",
                         Status.PASS if ok else Status.FAIL, msg))

            # ── Step 3: retry resolving parent — should now succeed ───────────
            # Story requires resolution on its Done screen; Task uses workflow post-function
            res = "Done" if parent_type == "Story" else None
            ok, msg = transition_issue(client, parent_key, "Done", resolution_name=res)
            if ok:
                issue = get_issue(client, parent_key)
                status = issue["fields"]["status"]["name"]
                if status.lower() == "done":
                    s.add(Result(f"{parent_type}: resolves after child closed (step 3)",
                                 Status.PASS, f"status is '{status}'"))
                else:
                    s.add(Result(f"{parent_type}: resolves after child closed (step 3)",
                                 Status.WARN, f"API accepted but status is '{status}'"))
            else:
                s.add(Result(f"{parent_type}: resolves after child closed (step 3)",
                             Status.FAIL, f"transition still rejected — {msg}"))

        finally:
            delete_issue(client, child_key)
            delete_issue(client, parent_key)
            s.add(Result(f"Cleanup {parent_type} gate ({parent_key})", Status.PASS, "deleted"))

    return s


# ---------------------------------------------------------------------------
# Suite 9 — Parent link updated to PARENT-1 on resolution
# ---------------------------------------------------------------------------

def _check_parent_link(client: JiraClient, issue_key: str, roi_parent: str,
                        label: str, suite: Suite, pause: int = 8) -> None:
    """Resolve an issue and verify its parent link was updated to roi_parent."""
    time.sleep(pause)
    issue = get_issue(client, issue_key)
    parent_field = (
        issue["fields"].get("parent") or
        issue["fields"].get("customfield_10014")  # Epic Link (classic projects)
    )
    if parent_field:
        parent_val = parent_field if isinstance(parent_field, str) \
            else parent_field.get("key", "")
        if parent_val == roi_parent:
            suite.add(Result(f"{label}: parent updated to {roi_parent}",
                             Status.PASS, parent_val))
        else:
            suite.add(Result(f"{label}: parent updated to {roi_parent}",
                             Status.FAIL,
                             f"parent is '{parent_val}', expected '{roi_parent}'"))
    else:
        suite.add(Result(f"{label}: parent updated to {roi_parent}",
                         Status.WARN,
                         "no parent/epic link field found — check automation link type"))


def suite_parent_link_on_resolve(client: JiraClient, project_key: str,
                                  roi_parent: str = "PARENT-1") -> Suite:
    s = Suite(f"Parent Link Update on Resolution (→ {roi_parent})")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    r = client.get(f"/rest/api/3/issue/{roi_parent}")
    if r.status_code != 200:
        s.add(Result(f"ROI parent '{roi_parent}' accessible", Status.WARN,
                     f"HTTP {r.status_code} — skipping live check"))
        return s
    s.add(Result(f"ROI parent '{roi_parent}' accessible", Status.PASS,
                 r.json()["fields"]["summary"][:60]))

    # Test with Story
    cr = client.post("/rest/api/3/issue", {"fields": {
        "project": {"key": project_key},
        "summary": "[VALIDATOR] Parent-link update test (Story)",
        "issuetype": {"name": "Story"},
    }})
    if cr.status_code != 201:
        s.add(Result("Create test Story", Status.FAIL, f"HTTP {cr.status_code}"))
    else:
        key = cr.json()["key"]
        s.add(Result("Create test Story", Status.PASS, key))
        try:
            transition_issue(client, key, "In Progress")
            transition_issue(client, key, "In Testing")
            ok, msg = transition_issue(client, key, "Done", resolution_name="Done")
            s.add(Result("Story → Done", Status.PASS if ok else Status.FAIL, msg))
            _check_parent_link(client, key, roi_parent, "Story", s, pause=30)
        finally:
            comment_failures(client, key, s, label="Parent-link Story")
            delete_issue(client, key)
            s.add(Result(f"Cleanup Story ({key})", Status.PASS, "deleted"))

    # Test with Task — requirement says "any work item"
    cr = client.post("/rest/api/3/issue", {"fields": {
        "project": {"key": project_key},
        "summary": "[VALIDATOR] Parent-link update test (Task)",
        "issuetype": {"name": "Task"},
    }})
    if cr.status_code != 201:
        s.add(Result("Create test Task", Status.FAIL, f"HTTP {cr.status_code}"))
    else:
        key = cr.json()["key"]
        s.add(Result("Create test Task", Status.PASS, key))
        try:
            transition_issue(client, key, "In Progress")
            ok, msg = transition_issue(client, key, "Done")
            s.add(Result("Task → Done", Status.PASS if ok else Status.FAIL, msg))
            _check_parent_link(client, key, roi_parent, "Task", s, pause=30)
        finally:
            comment_failures(client, key, s, label="Parent-link Task")
            delete_issue(client, key)
            s.add(Result(f"Cleanup Task ({key})", Status.PASS, "deleted"))

    return s
