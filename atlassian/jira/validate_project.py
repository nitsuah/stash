"""
Jira Project Configuration Validator
Validates that an Atlassian Jira project has been configured per specification.

Credentials are read from environment variables (never pass secrets as CLI args):
    JIRA_HOST     https://yourorg.atlassian.net
    JIRA_EMAIL    you@example.com
    JIRA_TOKEN    your Atlassian API token

Usage:
    # Option 1: env vars
    export JIRA_HOST=https://yourorg.atlassian.net
    export JIRA_EMAIL=you@example.com
    export JIRA_TOKEN=YOUR_API_TOKEN
    python validate_project.py --project MYPROJECT

    # Option 2 (recommended): copy .env.example → .env, fill in values.
    # A .env in the same directory as this script is loaded automatically.
    cp atlassian/jira/.env.example atlassian/jira/.env
    # edit .env, then:
    python validate_project.py --project MYPROJECT

    # Point at a .env elsewhere:
    python validate_project.py --project MYPROJECT --env-file /path/to/.env

Output:
    Results are printed to stdout and written to validator_<PROJECT>_<timestamp>.log
    (*.log is git-ignored).

Requirements:
    pip install requests
    pip install python-dotenv  # optional, for .env file support
"""

import argparse
import os
import sys

# Force UTF-8 output on Windows so symbols render correctly
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore


# The pieces live in the validate_*.py modules beside this file.
try:
    from .validate_client import (
        JiraClient,
    )
    from .validate_env import (
        _load_env_file,
        _require_env,
    )
    from .validate_fetchers import (
        _cache,
        get_fields,
        get_issue_types,
        get_resolutions,
        get_statuses_for_project,
    )
    from .validate_issues import (
        add_comment,
        assert_resolution_cleared,
        check_reporter_reopen,
        comment_failures,
        delete_issue,
        get_issue,
        get_transitions,
        transition_issue,
    )
    from .validate_models import (
        SYMBOL,
        Result,
        Status,
        Suite,
    )
    from .validate_report import (
        print_summary,
        write_report,
    )
    from .validate_suites_config import (
        EXPECTED_STATUSES,
        REQUIRED_CUSTOM_FIELDS,
        suite_custom_fields,
        suite_issue_types,
        suite_resolutions,
        suite_workflows,
    )
    from .validate_suites_gates import (
        _check_parent_link,
        suite_parent_link_on_resolve,
        suite_subtask_resolution_gate,
    )
    from .validate_suites_lifecycle import (
        suite_ap_lifecycle,
        suite_story_lifecycle,
        suite_task_lifecycle,
    )
except ImportError:  # script mode
    from validate_client import (
        JiraClient,
    )
    from validate_env import (
        _load_env_file,
        _require_env,
    )
    from validate_fetchers import (
        _cache,
        get_fields,
        get_issue_types,
        get_resolutions,
        get_statuses_for_project,
    )
    from validate_issues import (
        add_comment,
        assert_resolution_cleared,
        check_reporter_reopen,
        comment_failures,
        delete_issue,
        get_issue,
        get_transitions,
        transition_issue,
    )
    from validate_models import (
        SYMBOL,
        Result,
        Status,
        Suite,
    )
    from validate_report import (
        print_summary,
        write_report,
    )
    from validate_suites_config import (
        EXPECTED_STATUSES,
        REQUIRED_CUSTOM_FIELDS,
        suite_custom_fields,
        suite_issue_types,
        suite_resolutions,
        suite_workflows,
    )
    from validate_suites_gates import (
        _check_parent_link,
        suite_parent_link_on_resolve,
        suite_subtask_resolution_gate,
    )
    from validate_suites_lifecycle import (
        suite_ap_lifecycle,
        suite_story_lifecycle,
        suite_task_lifecycle,
    )


# The names this module has always offered, wherever they live now.
__all__ = [
    "EXPECTED_STATUSES",
    "JiraClient",
    "REQUIRED_CUSTOM_FIELDS",
    "Result",
    "SYMBOL",
    "Status",
    "Suite",
    "_cache",
    "_check_parent_link",
    "_load_env_file",
    "_require_env",
    "add_comment",
    "assert_resolution_cleared",
    "check_reporter_reopen",
    "comment_failures",
    "delete_issue",
    "get_fields",
    "get_issue",
    "get_issue_types",
    "get_resolutions",
    "get_statuses_for_project",
    "get_transitions",
    "print_summary",
    "suite_ap_lifecycle",
    "suite_custom_fields",
    "suite_issue_types",
    "suite_parent_link_on_resolve",
    "suite_resolutions",
    "suite_story_lifecycle",
    "suite_subtask_resolution_gate",
    "suite_task_lifecycle",
    "suite_workflows",
    "transition_issue",
    "write_report",
    "main",
]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Jira project configuration",
        epilog="Credentials come from env vars JIRA_HOST / JIRA_EMAIL / JIRA_TOKEN.",
    )
    parser.add_argument("--project", required=True,  help="Project key, e.g. MYPROJECT")
    parser.add_argument("--roi-parent", default="PARENT-1",
                        help="Parent issue key for resolution link check (default: PARENT-1)")
    parser.add_argument("--skip-lifecycle", action="store_true",
                        help="Skip tests that create/delete real issues (structural checks only)")
    parser.add_argument("--env-file", metavar="FILE", default=None,
                        help="Path to a .env file (default: jira/.env then atlassian/.env)")
    parser.add_argument("--report-dir", metavar="DIR", default=None,
                        help="Directory for log reports (default: atlassian/logs/)")
    args = parser.parse_args()

    _script_dir = os.path.dirname(os.path.abspath(__file__))
    _atlassian_dir = os.path.dirname(_script_dir)
    env_file = args.env_file or next(
        (p for p in [
            os.path.join(_script_dir, ".env"),
            os.path.join(_atlassian_dir, ".env"),
        ] if os.path.exists(p)),
        None,
    )
    if env_file:
        _load_env_file(env_file)

    host  = _require_env("JIRA_HOST")
    email = _require_env("JIRA_EMAIL")
    token = _require_env("JIRA_TOKEN")

    client = JiraClient(host, email, token)
    project = args.project.upper()
    default_logs = os.path.join(_atlassian_dir, "logs")
    os.makedirs(default_logs, exist_ok=True)
    report_dir = args.report_dir or default_logs

    print("\nJira Config Validator")
    print(f"Host:    {host}")
    print(f"Project: {project}")

    suites: list[Suite] = [
        suite_issue_types(client, project),
        suite_workflows(client, project),
        suite_resolutions(client),
        suite_custom_fields(client),
    ]

    if not args.skip_lifecycle:
        suites += [
            suite_story_lifecycle(client, project),
            suite_ap_lifecycle(client, project),
            suite_task_lifecycle(client, project),
            suite_subtask_resolution_gate(client, project),
            suite_parent_link_on_resolve(client, project, args.roi_parent),
        ]
    else:
        print("\n[--skip-lifecycle] Skipping issue-creation tests.")

    rc = print_summary(suites)

    report_path = write_report(suites, project, host, report_dir)
    print(f"\nReport written → {report_path}")

    return rc


if __name__ == "__main__":
    sys.exit(main())
