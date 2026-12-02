from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .validate_project import JiraClient

# Module-level cache - shared with validate_project.py
_cache: dict[str, Any] = {}


def get_issue_types(client: JiraClient, project_key: str) -> list[dict]:
    if "issue_types" not in _cache:
        r = client.get(f"/rest/api/3/project/{project_key}")
        r.raise_for_status()
        _cache["issue_types"] = r.json().get("issueTypes", [])
    return _cache["issue_types"]


def get_statuses_for_project(client: JiraClient, project_key: str) -> list[dict]:
    if "statuses" not in _cache:
        r = client.get(f"/rest/api/3/project/{project_key}/statuses")
        r.raise_for_status()
        _cache["statuses"] = r.json()
    return _cache["statuses"]


def get_fields(client: JiraClient) -> list[dict]:
    if "fields" not in _cache:
        r = client.get("/rest/api/3/field")
        r.raise_for_status()
        _cache["fields"] = r.json()
    return _cache["fields"]


def get_resolutions(client: JiraClient) -> list[dict]:
    if "resolutions" not in _cache:
        r = client.get("/rest/api/3/resolution")
        r.raise_for_status()
        _cache["resolutions"] = r.json()
    return _cache["resolutions"]
