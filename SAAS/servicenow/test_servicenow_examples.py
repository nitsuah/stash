"""Smoke tests for ServiceNow REST API examples using mocked HTTP responses."""

# ruff: noqa: E402

import importlib.util
import os
import sys

import pytest
import requests
import responses

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

# Load by path: service module named "examples", so avoid sys.modules clashes.
_spec = importlib.util.spec_from_file_location(
    "servicenow_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

ServiceNowClient = ex.ServiceNowClient
BASE = "https://dev12345.service-now.com/api/now"

@pytest.fixture
def client():
    return ServiceNowClient("dev12345.service-now.com", "admin", "test-password")

@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rsps:
        yield rsps

def test_auth_header(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/table/incident", json={"result": []})
    ex.list_incidents(client)
    assert mock_responses.calls[0].request.headers["Authorization"].startswith("Basic ")
    assert mock_responses.calls[0].request.headers["Accept"] == "application/json"
    assert mock_responses.calls[0].request.headers["Content-Type"] == "application/json"

def test_list_incidents(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/incident", json={
        "result": [
            {"sys_id": "INC1", "number": "INC0010001", "short_description": "Test incident 1",
             "state": {"value": "1", "display_value": "New"}, "priority": {"value": "3"},
             "assigned_to": {"display_value": "User One"}},
            {"sys_id": "INC2", "number": "INC0010002", "short_description": "Test incident 2",
             "state": {"value": "2", "display_value": "In Progress"}, "priority": {"value": "2"},
             "assigned_to": {"display_value": "User Two"}},
        ]
    })
    incidents = ex.list_incidents(client)
    assert len(incidents) == 2
    assert incidents[0]["number"] == "INC0010001"
    out = capsys.readouterr().out
    assert "INC0010001" in out

def test_list_incidents_with_state(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/incident", json={"result": []})
    ex.list_incidents(client, state="1")
    called_url = mock_responses.calls[0].request.url
    assert "state%3D1" in called_url

def test_get_incident(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/incident/INC1", json={
        "result": {"sys_id": "INC1", "number": "INC0010001", "short_description": "Test incident",
                   "state": {"display_value": "New"}, "priority": {"display_value": "Moderate"}}
    })
    incident = ex.get_incident(client, "INC1")
    assert incident["number"] == "INC0010001"
    out = capsys.readouterr().out
    assert "INC0010001" in out

def test_create_incident(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/table/incident", json={
        "result": {"sys_id": "NEW1", "number": "INC0010003", "short_description": "New incident"}
    })
    incident = ex.create_incident(client, "New incident", "Description", priority=3)
    assert incident["number"] == "INC0010003"
    import json
    body = json.loads(mock_responses.calls[0].request.body)
    assert body["short_description"] == "New incident"
    assert body["priority"] == "3"
    assert body["category"] == "software"

def test_update_incident(mock_responses, client):
    mock_responses.add(responses.PATCH, f"{BASE}/table/incident/INC1", json={
        "result": {"sys_id": "INC1", "number": "INC0010001", "short_description": "Updated"}
    })
    incident = ex.update_incident(client, "INC1", {"short_description": "Updated"})
    assert incident["number"] == "INC0010001"

def test_resolve_incident(mock_responses, client):
    mock_responses.add(responses.PATCH, f"{BASE}/table/incident/INC1", json={
        "result": {"sys_id": "INC1", "number": "INC0010001", "state": {"display_value": "Resolved"}}
    })
    incident = ex.resolve_incident(client, "INC1", "Fixed")
    assert incident["number"] == "INC0010001"

def test_list_changes(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/change_request", json={
        "result": [
            {"sys_id": "CHG1", "number": "CHG0010001", "short_description": "Change 1",
             "type": {"value": "normal"}, "state": {"value": "1"}}
        ]
    })
    changes = ex.list_changes(client)
    assert len(changes) == 1
    assert changes[0]["number"] == "CHG0010001"
    out = capsys.readouterr().out
    assert "CHG0010001" in out

def test_create_change(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/table/change_request", json={
        "result": {"sys_id": "NEWCHG", "number": "CHG0010002", "short_description": "New change"}
    })
    change = ex.create_change(client, "New change", description="Desc", change_type="normal")
    assert change["number"] == "CHG0010002"
    import json
    body = json.loads(mock_responses.calls[0].request.body)
    assert body["type"] == "normal"
    assert body["risk"] == "moderate"

def test_list_cis(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/cmdb_ci_server", json={
        "result": [
            {"sys_id": "CI1", "name": "server-01", "ip_address": "10.0.0.1",
             "os": "Linux", "operational_status": {"display_value": "Operational"}}
        ]
    })
    cis = ex.list_cis(client, ci_class="cmdb_ci_server")
    assert len(cis) == 1
    assert cis[0]["name"] == "server-01"
    out = capsys.readouterr().out
    assert "server-01" in out

def test_list_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/sys_user", json={
        "result": [
            {"sys_id": "USER1", "user_name": "user1", "name": "User One",
             "email": "user1@example.com", "department": {"display_value": "IT"}}
        ]
    })
    users = ex.list_users(client)
    assert len(users) == 1
    assert users[0]["user_name"] == "user1"
    out = capsys.readouterr().out
    assert "user1" in out

def test_get_user(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/sys_user", json={
        "result": [{"sys_id": "USER1", "user_name": "admin", "name": "Admin User",
                    "email": "admin@example.com", "department": {"display_value": "IT"}}]
    })
    user = ex.get_user(client, "admin")
    assert user["user_name"] == "admin"
    out = capsys.readouterr().out
    assert "admin" in out

def test_list_catalog_items(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/sc_cat_item", json={
        "result": [
            {"sys_id": "CAT1", "name": "Laptop Request", "category": {"display_value": "Hardware"}}
        ]
    })
    items = ex.list_catalog_items(client)
    assert len(items) == 1
    assert items[0]["name"] == "Laptop Request"
    out = capsys.readouterr().out
    assert "Laptop Request" in out

def test_list_kb_articles(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/table/kb_knowledge", json={
        "result": [
            {"sys_id": "KB1", "number": "KB0010001", "short_description": "How to reset password",
             "category": {"display_value": "IT"}, "view_count": "42"}
        ]
    })
    articles = ex.list_kb_articles(client)
    assert len(articles) == 1
    assert articles[0]["number"] == "KB0010001"
    out = capsys.readouterr().out
    assert "KB0010001" in out

def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/table/incident/MISSING", json={}, status=404)
    with pytest.raises(requests.HTTPError):
        ex.get_incident(client, "MISSING")

def test_client_from_env(monkeypatch):
    monkeypatch.setenv("SERVICENOW_INSTANCE", "test.service-now.com")
    monkeypatch.setenv("SERVICENOW_USER", "admin")
    monkeypatch.setenv("SERVICENOW_PASSWORD", "password")
    client = ServiceNowClient.from_env(env_file="/nonexistent/.env")
    assert client.base == "https://test.service-now.com/api/now"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
