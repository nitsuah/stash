"""Smoke tests for PagerDuty API examples using mocked HTTP responses."""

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
    "pagerduty_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

PagerDutyClient = ex.PagerDutyClient
BASE = "https://api.pagerduty.com"

@pytest.fixture
def client():
    return PagerDutyClient("test-api-token")

@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rsps:
        yield rsps

def test_auth_header(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/services", json={"services": []})
    ex.list_services(client)
    assert mock_responses.calls[0].request.headers["Authorization"] == "Token token=test-api-token"
    assert mock_responses.calls[0].request.headers["Accept"] == "application/vnd.pagerduty+json;version=2"
    assert mock_responses.calls[0].request.headers["Content-Type"] == "application/json"

def test_list_services(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/services", json={
        "services": [
            {"id": "SVC1", "name": "Service One", "type": "service", "status": "active"},
            {"id": "SVC2", "name": "Service Two", "type": "service", "status": "active"},
        ],
        "limit": 2, "offset": 0, "total": 2, "more": False
    })
    services = ex.list_services(client)
    assert len(services) == 2
    assert services[0]["id"] == "SVC1"
    out = capsys.readouterr().out
    assert "Service One" in out

def test_get_service(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/services/SVC1", json={
        "service": {"id": "SVC1", "name": "Service One", "type": "service", "status": "active", "description": "Test service"}
    })
    service = ex.get_service(client, "SVC1")
    assert service["id"] == "SVC1"
    out = capsys.readouterr().out
    assert "Service One" in out

def test_list_incidents(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/incidents", json={
        "incidents": [
            {"id": "INC1", "title": "Incident One", "status": "triggered", "urgency": "high", "service": {"id": "SVC1", "summary": "Service One"}},
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    incidents = ex.list_incidents(client, status="triggered")
    assert len(incidents) == 1
    assert incidents[0]["id"] == "INC1"
    out = capsys.readouterr().out
    assert "Incident One" in out

def test_get_incident(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/incidents/INC1", json={
        "incident": {"id": "INC1", "title": "Incident One", "status": "triggered", "urgency": "high", "service": {"id": "SVC1"}}
    })
    incident = ex.get_incident(client, "INC1")
    assert incident["id"] == "INC1"
    out = capsys.readouterr().out
    assert "Incident One" in out

def test_create_incident(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/incidents", json={
        "incident": {"id": "INC2", "title": "New Incident", "status": "triggered", "urgency": "high", "service": {"id": "SVC1"}}
    })
    incident = ex.create_incident(client, "New Incident", "SVC1", urgency="high")
    assert incident["id"] == "INC2"
    import json
    body = json.loads(mock_responses.calls[0].request.body)
    assert body["incident"]["type"] == "incident"
    assert body["incident"]["title"] == "New Incident"
    assert body["incident"]["service"]["id"] == "SVC1"

def test_update_incident_status_acknowledge(mock_responses, client):
    mock_responses.add(responses.PUT, f"{BASE}/incidents/INC1", json={
        "incident": {"id": "INC1", "title": "Incident One", "status": "acknowledged", "urgency": "high"}
    })
    incident = ex.update_incident_status(client, "INC1", "acknowledged")
    assert incident["status"] == "acknowledged"

def test_update_incident_status_resolve(mock_responses, client):
    mock_responses.add(responses.PUT, f"{BASE}/incidents/INC1", json={
        "incident": {"id": "INC1", "title": "Incident One", "status": "resolved", "urgency": "high"}
    })
    incident = ex.update_incident_status(client, "INC1", "resolved", resolution="Fixed")
    assert incident["status"] == "resolved"

def test_list_escalation_policies(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/escalation_policies", json={
        "escalation_policies": [
            {"id": "EP1", "name": "Policy One", "type": "escalation_policy", "num_loops": 0, "services": [{"id": "SVC1"}]}
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    policies = ex.list_escalation_policies(client)
    assert len(policies) == 1
    assert policies[0]["id"] == "EP1"
    out = capsys.readouterr().out
    assert "Policy One" in out

def test_list_oncall(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/oncalls", json={
        "oncalls": [
            {"escalation_level": 1, "user": {"summary": "User One"}, "schedule": {"summary": "Schedule One"}}
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    oncalls = ex.list_oncall(client)
    assert len(oncalls) == 1
    out = capsys.readouterr().out
    assert "User One" in out

def test_list_schedules(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/schedules", json={
        "schedules": [
            {"id": "SCH1", "name": "Schedule One", "time_zone": "UTC", "schedule_layers": []}
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    schedules = ex.list_schedules(client)
    assert len(schedules) == 1
    assert schedules[0]["id"] == "SCH1"
    out = capsys.readouterr().out
    assert "Schedule One" in out

def test_get_schedule(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/schedules/SCH1", json={
        "schedule": {"id": "SCH1", "name": "Schedule One", "time_zone": "UTC", "schedule_layers": [],
                     "final_schedule": {"rendered_schedule_entries": []}}
    })
    schedule = ex.get_schedule(client, "SCH1")
    assert schedule["id"] == "SCH1"
    out = capsys.readouterr().out
    assert "Schedule One" in out

def test_list_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users", json={
        "users": [
            {"id": "USER1", "name": "User One", "email": "user1@example.com", "type": "user", "role": "admin"}
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    users = ex.list_users(client)
    assert len(users) == 1
    assert users[0]["id"] == "USER1"
    out = capsys.readouterr().out
    assert "User One" in out

def test_list_teams(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/teams", json={
        "teams": [
            {"id": "TEAM1", "name": "Team One", "type": "team", "description": "Test team"}
        ],
        "limit": 1, "offset": 0, "total": 1, "more": False
    })
    teams = ex.list_teams(client)
    assert len(teams) == 1
    assert teams[0]["id"] == "TEAM1"
    out = capsys.readouterr().out
    assert "Team One" in out

def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/services/MISSING", json={}, status=404)
    with pytest.raises(requests.HTTPError):
        ex.get_service(client, "MISSING")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

