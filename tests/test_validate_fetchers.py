"""Characterization tests for validate_fetchers module."""

import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, "atlassian/jira")

from atlassian.jira import validate_fetchers, validate_project


def clear_cache():
    """Clear the shared _cache before/after each test for isolation."""
    validate_fetchers._cache.clear()


class StubClient:
    def __init__(self):
        self.get_calls = []
        self.responses = {}

    def get(self, path: str, params: dict | None = None):
        self.get_calls.append(path)
        mock_resp = MagicMock()
        mock_resp.raise_for_status = lambda: None
        mock_resp.json.return_value = self.responses.get(path, {})
        return mock_resp


def test_get_issue_types_caches():
    """get_issue_types calls client once for repeated invocations."""
    clear_cache()
    client = StubClient()
    client.responses["/rest/api/3/project/TEST"] = {"issueTypes": [{"name": "Task"}, {"name": "Story"}]}

    # First call
    result1 = validate_fetchers.get_issue_types(client, "TEST")
    # Second call
    result2 = validate_fetchers.get_issue_types(client, "TEST")

    assert client.get_calls.count("/rest/api/3/project/TEST") == 1
    assert result1 == [{"name": "Task"}, {"name": "Story"}]
    assert result2 == [{"name": "Task"}, {"name": "Story"}]
    assert result1 is result2  # same cached list object


def test_get_statuses_for_project_caches():
    """get_statuses_for_project calls client once for repeated invocations."""
    clear_cache()
    client = StubClient()
    client.responses["/rest/api/3/project/TEST/statuses"] = [{"name": "Task", "statuses": [{"name": "To Do"}]}]

    result1 = validate_fetchers.get_statuses_for_project(client, "TEST")
    result2 = validate_fetchers.get_statuses_for_project(client, "TEST")

    assert client.get_calls.count("/rest/api/3/project/TEST/statuses") == 1
    assert result1 == [{"name": "Task", "statuses": [{"name": "To Do"}]}]
    assert result2 == [{"name": "Task", "statuses": [{"name": "To Do"}]}]
    assert result1 is result2


def test_each_project_gets_its_own_cache_entry():
    """A second project must not be answered with the first one's data."""
    clear_cache()
    client = StubClient()
    for key in ("AAA", "BBB"):
        client.responses[f"/rest/api/3/project/{key}"] = {"issueTypes": [{"name": key}]}
        client.responses[f"/rest/api/3/project/{key}/statuses"] = [{"name": f"{key} status"}]

    assert [validate_fetchers.get_issue_types(client, key) for key in ("AAA", "BBB")] == [[{"name": "AAA"}], [{"name": "BBB"}]]
    statuses = [validate_fetchers.get_statuses_for_project(client, key) for key in ("AAA", "BBB")]
    assert statuses == [[{"name": "AAA status"}], [{"name": "BBB status"}]]


def test_get_fields_caches():
    """get_fields calls client once for repeated invocations."""
    clear_cache()
    client = StubClient()
    client.responses["/rest/api/3/field"] = [{"id": "customfield_123", "name": "Payment Amount"}]

    result1 = validate_fetchers.get_fields(client)
    result2 = validate_fetchers.get_fields(client)

    assert client.get_calls.count("/rest/api/3/field") == 1
    assert result1 == [{"id": "customfield_123", "name": "Payment Amount"}]
    assert result2 == [{"id": "customfield_123", "name": "Payment Amount"}]
    assert result1 is result2


def test_get_resolutions_caches():
    """get_resolutions calls client once for repeated invocations."""
    clear_cache()
    client = StubClient()
    client.responses["/rest/api/3/resolution"] = [{"name": "Done"}, {"name": "Approved"}]

    result1 = validate_fetchers.get_resolutions(client)
    result2 = validate_fetchers.get_resolutions(client)

    assert client.get_calls.count("/rest/api/3/resolution") == 1
    assert result1 == [{"name": "Done"}, {"name": "Approved"}]
    assert result2 == [{"name": "Done"}, {"name": "Approved"}]
    assert result1 is result2


def test_cache_cleared():
    """Clearing _cache forces re-fetch on next call."""
    clear_cache()
    client = StubClient()
    client.responses["/rest/api/3/field"] = [{"id": "f1"}]

    # Ensure clean cache
    validate_fetchers._cache.clear()

    # First call populates cache
    validate_fetchers.get_fields(client)
    assert len(client.get_calls) == 1

    # Clear cache
    validate_fetchers._cache.clear()

    # Second call re-fetches
    validate_fetchers.get_fields(client)
    assert len(client.get_calls) == 2


def test_shared_cache_object():
    """validate_project._cache is validate_fetchers._cache (same object)."""
    clear_cache()
    assert validate_project._cache is validate_fetchers._cache


def test_functions_reexported():
    """The four functions are the same objects when imported from validate_project."""
    clear_cache()
    # After the move, validate_project should import these from validate_fetchers
    assert validate_project.get_issue_types is validate_fetchers.get_issue_types
    assert validate_project.get_statuses_for_project is validate_fetchers.get_statuses_for_project
    assert validate_project.get_fields is validate_fetchers.get_fields
    assert validate_project.get_resolutions is validate_fetchers.get_resolutions
