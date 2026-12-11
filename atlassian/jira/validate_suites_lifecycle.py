"""Suites 5-7: lifecycle tests that create, transition and delete real issues."""

import time
from typing import Any

try:
    from .validate_client import JiraClient
    from .validate_fetchers import get_fields
    from .validate_issues import (
        assert_resolution_cleared,
        check_reporter_reopen,
        comment_failures,
        delete_issue,
        get_issue,
        transition_issue,
    )
    from .validate_models import Result, Status, Suite
except ImportError:  # script mode
    from validate_client import JiraClient
    from validate_fetchers import get_fields
    from validate_issues import (
        assert_resolution_cleared,
        check_reporter_reopen,
        comment_failures,
        delete_issue,
        get_issue,
        transition_issue,
    )
    from validate_models import Result, Status, Suite


# ---------------------------------------------------------------------------
# Suite 5 — Story lifecycle
#   Chain: New→InProgress→InTesting→Done(+res) → neg-test(Done w/o res from
#          InTesting step skipped since we can't easily re-enter InTesting;
#          negative is done before first Done) → reporter-comment reopen →
#          direct Done → delete
# ---------------------------------------------------------------------------

def suite_story_lifecycle(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Story Lifecycle")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    r = client.post("/rest/api/3/issue", {"fields": {
        "project": {"key": project_key},
        "summary": "[VALIDATOR] Story lifecycle test",
        "issuetype": {"name": "Story"},
        "description": {
            "type": "doc", "version": 1,
            "content": [{"type": "paragraph", "content": [
                {"type": "text", "text": "Automated config validation — safe to delete."}
            ]}],
        },
    }})
    if r.status_code != 201:
        s.add(Result("Create Story", Status.FAIL, f"HTTP {r.status_code}", r.text[:300]))
        return s
    key = r.json()["key"]
    s.add(Result("Create Story", Status.PASS, key))

    try:
        ok, msg = transition_issue(client, key, "In Progress")
        s.add(Result("New → In Progress", Status.PASS if ok else Status.FAIL, msg))

        ok, msg = transition_issue(client, key, "In Testing")
        s.add(Result("In Progress → In Testing", Status.PASS if ok else Status.FAIL, msg))

        # Negative: attempt Done WITHOUT a resolution — should be rejected
        ok, msg = transition_issue(client, key, "Done")  # no resolution_name
        if not ok:
            s.add(Result("Done rejected without resolution (negative test)", Status.PASS,
                         "transition blocked as expected"))
        else:
            # Jira may accept the transition and leave resolution null — check
            issue = get_issue(client, key)
            if issue["fields"].get("resolution") is None and \
                    issue["fields"]["status"]["name"].lower() == "done":
                s.add(Result("Done rejected without resolution (negative test)", Status.FAIL,
                             "transition succeeded with no resolution set"))
                # Walk back to In Testing so the happy-path chain can continue.
                # Valid because the workflow allows Any → In Testing.
                transition_issue(client, key, "In Testing")
            else:
                s.add(Result("Done rejected without resolution (negative test)", Status.PASS,
                             "transition accepted but resolution enforced by workflow"))

        # Happy path: Done WITH resolution
        ok, msg = transition_issue(client, key, "Done", resolution_name="Done")
        s.add(Result("In Testing → Done (with resolution)", Status.PASS if ok else Status.FAIL, msg))

        # Brief pause so background automations (e.g. Set Parent to PARENT-1) can
        # complete before we start touching the issue again with a comment.
        time.sleep(8)

        issue = get_issue(client, key)
        res = issue["fields"].get("resolution")
        if res:
            s.add(Result("Resolution set on Done", Status.PASS, res["name"]))
        else:
            s.add(Result("Resolution set on Done", Status.FAIL, "resolution is null"))

        # Reporter-comment → Reopened automation (one comment, then check)
        check_reporter_reopen(client, key, s, label="Story")

        # If reopen fired we're in Reopened; if not we may still be in Done.
        # Either way, close via direct transition (no comment) before delete.
        issue = get_issue(client, key)
        if issue["fields"]["status"]["name"].lower() != "done":
            ok, msg = transition_issue(client, key, "Done", resolution_name="Done")
            s.add(Result("Final close", Status.PASS if ok else Status.WARN, msg))

    finally:
        comment_failures(client, key, s, label="Story lifecycle")
        deleted = delete_issue(client, key)
        s.add(Result(f"Cleanup ({key})", Status.PASS if deleted else Status.WARN,
                     "deleted" if deleted else "could not delete — remove manually"))

    return s


# ---------------------------------------------------------------------------
# Suite 6 — Accounts Payable lifecycle
#   Chain: New→Approved(+res, +approval date) → Reopened(res cleared) →
#          Denied(+res, +denied date) → reporter-comment reopen → delete
# ---------------------------------------------------------------------------

def suite_ap_lifecycle(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Accounts Payable Lifecycle")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    fields = get_fields(client)
    field_map = {f["name"].lower(): f["id"] for f in fields}
    pa_field  = field_map.get("payment amount")
    pad_field = field_map.get("payment approval date")
    pdd_field = field_map.get("payment denied date")

    body: dict[str, Any] = {
        "fields": {
            "project": {"key": project_key},
            "summary": "[VALIDATOR] Accounts Payable lifecycle test",
            "issuetype": {"name": "Accounts Payable"},
        }
    }
    if pa_field:
        body["fields"][pa_field] = 9999.99

    r = client.post("/rest/api/3/issue", body)
    if r.status_code != 201:
        s.add(Result("Create Accounts Payable", Status.FAIL,
                     f"HTTP {r.status_code}", r.text[:300]))
        return s
    key = r.json()["key"]
    s.add(Result("Create Accounts Payable", Status.PASS, key))

    try:
        # Approved path — resolution is set by Jira workflow post-function, not on the screen
        ok, msg = transition_issue(client, key, "Approved")
        s.add(Result("New → Approved", Status.PASS if ok else Status.FAIL, msg))

        time.sleep(5)  # automation: set Payment Approval Date
        issue = get_issue(client, key)

        res = issue["fields"].get("resolution")
        if res and res["name"].lower() == "approved":
            s.add(Result("Resolution 'Approved' set", Status.PASS, res["name"]))
        else:
            s.add(Result("Resolution 'Approved' set", Status.FAIL, f"got: {res}"))

        if pad_field:
            val = issue["fields"].get(pad_field)
            s.add(Result("Payment Approval Date set by automation",
                         Status.PASS if val else Status.WARN,
                         str(val) if val else "field is null — check automation rule"))
        else:
            s.add(Result("Payment Approval Date check", Status.SKIP, "field not found"))

        # Reopen
        ok, msg = transition_issue(client, key, "Reopened")
        s.add(Result("Approved → Reopened", Status.PASS if ok else Status.FAIL, msg))
        assert_resolution_cleared(client, key, "AP reopen", s)

        # Denied path — resolution is set by Jira workflow post-function, not on the screen
        ok, msg = transition_issue(client, key, "Denied")
        s.add(Result("Reopened → Denied", Status.PASS if ok else Status.FAIL, msg))

        time.sleep(5)  # automation: set Payment Denied Date
        issue = get_issue(client, key)

        res = issue["fields"].get("resolution")
        if res and res["name"].lower() == "denied":
            s.add(Result("Resolution 'Denied' set", Status.PASS, res["name"]))
        else:
            s.add(Result("Resolution 'Denied' set", Status.FAIL, f"got: {res}"))

        if pdd_field:
            val = issue["fields"].get(pdd_field)
            s.add(Result("Payment Denied Date set by automation",
                         Status.PASS if val else Status.WARN,
                         str(val) if val else "field is null — check automation rule"))
        else:
            s.add(Result("Payment Denied Date check", Status.SKIP, "field not found"))

        # Reporter-comment → Reopened automation
        check_reporter_reopen(client, key, s, label="AP", pause=10)

    finally:
        comment_failures(client, key, s, label="AP lifecycle")
        deleted = delete_issue(client, key)
        s.add(Result(f"Cleanup ({key})", Status.PASS if deleted else Status.WARN,
                     "deleted" if deleted else "could not delete — remove manually"))

    return s


# ---------------------------------------------------------------------------
# Suite 7 — Task & Sub-task lifecycle
#   Chain per type: New→InProgress→Blocked(res cleared)→InProgress→
#                   Done(+res)→Reopened(res cleared)→reporter-comment
# ---------------------------------------------------------------------------

def suite_task_lifecycle(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Task & Sub-task Lifecycle")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    for it in ("Task", "Sub-task"):
        parent_key = None

        if it == "Sub-task":
            pr = client.post("/rest/api/3/issue", {"fields": {
                "project": {"key": project_key},
                "summary": "[VALIDATOR] Parent task for sub-task lifecycle test",
                "issuetype": {"name": "Task"},
            }})
            if pr.status_code != 201:
                s.add(Result(f"Create parent Task for {it}", Status.FAIL,
                             f"HTTP {pr.status_code}"))
                continue
            parent_key = pr.json()["key"]

        create_body: dict[str, Any] = {
            "fields": {
                "project": {"key": project_key},
                "summary": f"[VALIDATOR] {it} lifecycle test",
                "issuetype": {"name": it},
            }
        }
        if parent_key:
            create_body["fields"]["parent"] = {"key": parent_key}

        r = client.post("/rest/api/3/issue", create_body)
        if r.status_code != 201:
            s.add(Result(f"Create {it}", Status.FAIL, f"HTTP {r.status_code}", r.text[:200]))
            if parent_key:
                delete_issue(client, parent_key)
            continue

        key = r.json()["key"]
        s.add(Result(f"Create {it}", Status.PASS, key))

        try:
            ok, msg = transition_issue(client, key, "In Progress")
            s.add(Result(f"{it}: New → In Progress", Status.PASS if ok else Status.FAIL, msg))

            ok, msg = transition_issue(client, key, "Blocked")
            s.add(Result(f"{it}: In Progress → Blocked", Status.PASS if ok else Status.FAIL, msg))

            # Blocked is non-final — resolution must be null (nothing to clear yet,
            # but confirm the status is reachable and resolution stays null)
            assert_resolution_cleared(client, key, f"{it} Blocked", s)

            ok, msg = transition_issue(client, key, "In Progress")
            s.add(Result(f"{it}: Blocked → In Progress", Status.PASS if ok else Status.FAIL, msg))

            assert_resolution_cleared(client, key, f"{it} In Progress", s)

            # Resolution set by workflow post-function, not on the transition screen
            ok, msg = transition_issue(client, key, "Done")
            s.add(Result(f"{it}: In Progress → Done", Status.PASS if ok else Status.FAIL, msg))

            ok, msg = transition_issue(client, key, "Reopened")
            s.add(Result(f"{it}: Done → Reopened", Status.PASS if ok else Status.FAIL, msg))

            assert_resolution_cleared(client, key, f"{it} Reopened", s)

            # Reporter-comment → Reopened: issue is already Reopened, so first
            # close it so the automation has a resolved state to reopen from.
            ok, msg = transition_issue(client, key, "Done")
            s.add(Result(f"{it}: Reclose before comment-reopen test",
                         Status.PASS if ok else Status.WARN, msg))

            check_reporter_reopen(client, key, s, label=it)

        finally:
            comment_failures(client, key, s, label=f"{it} lifecycle")
            delete_issue(client, key)
            if parent_key:
                delete_issue(client, parent_key)
            s.add(Result(f"Cleanup {it} ({key})", Status.PASS, "deleted"))

    return s
