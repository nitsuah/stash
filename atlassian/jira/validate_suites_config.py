"""Suites 1-4: read-only structural checks (issue types, statuses, resolutions, fields)."""

try:
    from .validate_client import JiraClient
    from .validate_fetchers import (
        get_fields,
        get_issue_types,
        get_resolutions,
        get_statuses_for_project,
    )
    from .validate_models import Result, Status, Suite
except ImportError:  # script mode
    from validate_client import JiraClient
    from validate_fetchers import (
        get_fields,
        get_issue_types,
        get_resolutions,
        get_statuses_for_project,
    )
    from validate_models import Result, Status, Suite


# ---------------------------------------------------------------------------
# Suite 1 — Project exists & issue types
# ---------------------------------------------------------------------------

def suite_issue_types(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Issue Types")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    r = client.get(f"/rest/api/3/project/{project_key}")
    if r.status_code != 200:
        s.add(Result("Project accessible", Status.FAIL, f"HTTP {r.status_code}"))
        return s
    s.add(Result("Project accessible", Status.PASS, r.json().get("name", project_key)))

    issue_types = get_issue_types(client, project_key)
    type_names = {it["name"].lower() for it in issue_types}

    for required in ["Story", "Accounts Payable", "Task", "Sub-task"]:
        if required.lower() in type_names:
            s.add(Result(f"Issue type '{required}'", Status.PASS, "exists"))
        else:
            s.add(Result(f"Issue type '{required}'", Status.FAIL, "NOT FOUND",
                         details=f"Found: {sorted(type_names)}"))
    return s


# ---------------------------------------------------------------------------
# Suite 2 — Workflows / statuses
# ---------------------------------------------------------------------------

EXPECTED_STATUSES: dict[str, list[str]] = {
    "Task":             ["To Do", "In Progress", "Blocked", "Reopened", "Done"],
    "Sub-task":         ["To Do", "In Progress", "Blocked", "Reopened", "Done"],
    "Story":            ["New", "In Progress", "In Testing", "Done", "Reopened"],
    "Accounts Payable": ["New", "Approved", "Denied", "Reopened"],
}


def suite_workflows(client: JiraClient, project_key: str) -> Suite:
    s = Suite("Workflows & Statuses")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    all_statuses = get_statuses_for_project(client, project_key)
    status_map: dict[str, set[str]] = {}
    for entry in all_statuses:
        it_name = entry.get("name", "")
        status_map[it_name] = {s_["name"] for s_ in entry.get("statuses", [])}

    for it_name, expected in EXPECTED_STATUSES.items():
        actual = status_map.get(it_name, set())
        missing = [e for e in expected if e not in actual]
        if not missing:
            s.add(Result(f"{it_name} workflow statuses", Status.PASS,
                         f"all {len(expected)} statuses present"))
        else:
            s.add(Result(f"{it_name} workflow statuses", Status.FAIL,
                         f"missing: {missing}", details=f"found: {sorted(actual)}"))
    return s


# ---------------------------------------------------------------------------
# Suite 3 — Resolutions
# ---------------------------------------------------------------------------

def suite_resolutions(client: JiraClient) -> Suite:
    s = Suite("Resolutions")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    resolutions = get_resolutions(client)
    res_names = {r["name"].lower() for r in resolutions}

    for required in ["Approved", "Denied", "Done", "Won't Do", "Duplicate"]:
        if required.lower() in res_names:
            s.add(Result(f"Resolution '{required}'", Status.PASS, "exists"))
        else:
            s.add(Result(f"Resolution '{required}'", Status.WARN,
                         "not found (may be named differently)",
                         details=f"Available: {sorted(res_names)}"))
    return s


# ---------------------------------------------------------------------------
# Suite 4 — Custom fields
# ---------------------------------------------------------------------------

REQUIRED_CUSTOM_FIELDS = [
    "Payment Amount",
    "Payment Approval Date",
    "Payment Denied Date",
]


def suite_custom_fields(client: JiraClient) -> Suite:
    s = Suite("Custom Fields")
    print(f"\n{'='*60}\n{s.name}\n{'='*60}")

    fields = get_fields(client)
    field_map = {f["name"].lower(): f for f in fields}

    for name in REQUIRED_CUSTOM_FIELDS:
        if name.lower() in field_map:
            f = field_map[name.lower()]
            schema = f.get("schema", {})
            s.add(Result(f"Field '{name}'", Status.PASS,
                         f"id={f['id']} type={schema.get('type','?')}"))
        else:
            s.add(Result(f"Field '{name}'", Status.FAIL, "NOT FOUND"))

    pa = field_map.get("payment amount")
    if pa:
        t = pa.get("schema", {}).get("type", "")
        if t == "number":
            s.add(Result("Payment Amount type", Status.PASS, "numeric"))
        else:
            s.add(Result("Payment Amount type", Status.FAIL, f"expected 'number', got '{t}'"))
    return s
