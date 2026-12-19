"""Smoke tests for Datadog API examples using mocked HTTP responses."""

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
    "datadog_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

DatadogClient = ex.DatadogClient
BASE = "https://api.datadoghq.com/api/v1"
BASE_V2 = "https://api.datadoghq.com/api/v2"


@pytest.fixture
def client():
    return DatadogClient("test-api-key", "test-app-key", site="datadoghq.com")


@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock() as rsps:
        yield rsps


def test_auth_headers(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/hosts/totals", json={"total_active": 5, "total_up": 3})
    ex.get_host_totals(client)
    req = mock_responses.calls[0].request
    assert req.headers["DD-API-KEY"] == "test-api-key"
    assert req.headers["DD-APPLICATION-KEY"] == "test-app-key"
    assert req.headers["Content-Type"] == "application/json"


def test_get_host_totals(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/hosts/totals", json={"total_active": 10, "total_up": 8})
    totals = ex.get_host_totals(client)
    assert totals["total_active"] == 10
    assert totals["total_up"] == 8
    out = capsys.readouterr().out
    assert "total=10" in out
    assert "up=8" in out


def test_list_hosts(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/hosts", json={
        "host_list": [
            {"host_name": "host-1", "apps": ["nginx", "postgres"]},
            {"host_name": "host-2", "apps": ["redis"]},
        ]
    })
    hosts = ex.list_hosts(client)
    assert len(hosts) == 2
    assert hosts[0]["host_name"] == "host-1"
    out = capsys.readouterr().out
    assert "host-1" in out
    assert "nginx" in out


def test_list_monitors(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/monitor", json=[
        {"id": 123, "name": "CPU High", "type": "metric alert", "overall_state": "Alert"},
        {"id": 456, "name": "Memory Low", "type": "metric alert", "overall_state": "OK"},
    ])
    monitors = ex.list_monitors(client)
    assert len(monitors) == 2
    assert monitors[0]["id"] == 123
    out = capsys.readouterr().out
    assert "CPU High" in out
    assert "Alert" in out


def test_get_monitor(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/monitor/123", json={
        "id": 123, "name": "CPU High", "type": "metric alert",
        "overall_state": "Alert", "query": "avg(last_5m):avg:system.cpu.user{*} > 90"
    })
    monitor = ex.get_monitor(client, 123)
    assert monitor["id"] == 123
    assert monitor["name"] == "CPU High"
    out = capsys.readouterr().out
    assert "CPU High" in out
    assert "system.cpu.user" in out


def test_create_monitor(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/monitor", json={
        "id": 789, "name": "Test Monitor", "type": "metric alert",
        "query": "avg:system.cpu.user{*} > 90"
    })
    monitor = ex.create_monitor(client, "Test Monitor", "avg:system.cpu.user{*} > 90")
    assert monitor["id"] == 789
    assert monitor["name"] == "Test Monitor"
    req = mock_responses.calls[0].request
    assert b'"name": "Test Monitor"' in req.body


def test_mute_monitor(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/monitor/123/mute", json={"id": 123})
    ex.mute_monitor(client, 123, end_ts=1700000000)
    out = capsys.readouterr().out
    assert "Muted Monitor" in out
    assert "123" in out


def test_delete_monitor(mock_responses, client, capsys):
    mock_responses.add(responses.DELETE, f"{BASE}/monitor/123", status=204)
    ex.delete_monitor(client, 123)
    out = capsys.readouterr().out
    assert "Deleted Monitor" in out
    assert "123" in out


def test_list_dashboards(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/dashboard", json={
        "dashboards": [
            {"id": "abc-123", "title": "System Overview", "layout_type": "ordered"},
            {"id": "def-456", "title": "App Metrics", "layout_type": "free"},
        ]
    })
    dashboards = ex.list_dashboards(client)
    assert len(dashboards) == 2
    assert dashboards[0]["id"] == "abc-123"
    out = capsys.readouterr().out
    assert "System Overview" in out


def test_get_dashboard(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/dashboard/abc-123", json={
        "id": "abc-123", "title": "System Overview", "layout_type": "ordered",
        "widgets": [{"id": 1}, {"id": 2}]
    })
    dashboard = ex.get_dashboard(client, "abc-123")
    assert dashboard["id"] == "abc-123"
    assert dashboard["title"] == "System Overview"
    out = capsys.readouterr().out
    assert "System Overview" in out
    assert "Widgets: 2" in out


def test_list_downtimes(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/downtime", json=[
        {"id": 100, "message": "Maintenance", "scope": ["host:server-1"]},
        {"id": 101, "message": "Upgrade", "scope": ["*"]},
    ])
    downtimes = ex.list_downtimes(client)
    assert len(downtimes) == 2
    assert downtimes[0]["id"] == 100
    out = capsys.readouterr().out
    assert "Maintenance" in out


def test_create_downtime(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/downtime", json={
        "id": 200, "scope": ["host:test-host"], "message": "Test downtime",
        "start": 1700000000, "end": 1700003600
    })
    dt = ex.create_downtime(client, "host:test-host", "Test downtime", 3600)
    assert dt["id"] == 200
    assert dt["scope"] == ["host:test-host"]


def test_cancel_downtime(mock_responses, client, capsys):
    mock_responses.add(responses.DELETE, f"{BASE}/downtime/200", status=204)
    ex.cancel_downtime(client, 200)
    out = capsys.readouterr().out
    assert "Cancelled Downtime" in out
    assert "200" in out


def test_list_events(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/events", json={
        "events": [
            {"date_happened": 1700000000, "alert_type": "error", "title": "Disk full"},
            {"date_happened": 1700001000, "alert_type": "info", "title": "Deploy done"},
        ]
    })
    events = ex.list_events(client)
    assert len(events) == 2
    assert events[0]["title"] == "Disk full"
    out = capsys.readouterr().out
    assert "Disk full" in out
    assert "Deploy done" in out


def test_post_event(mock_responses, client):
    mock_responses.add(responses.POST, f"{BASE}/events", json={
        "event": {"id": 500, "title": "Test Event"}
    })
    event = ex.post_event(client, "Test Event", "Test description", tags=["env:test"], alert_type="info")
    assert event["id"] == 500
    assert event["title"] == "Test Event"
    req = mock_responses.calls[0].request
    assert b'"title": "Test Event"' in req.body


def test_list_active_metrics(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/metrics", json={
        "metrics": ["system.cpu.user", "system.mem.used", "nginx.requests"]
    })
    metrics = ex.list_active_metrics(client)
    assert len(metrics) == 3
    assert "system.cpu.user" in metrics
    out = capsys.readouterr().out
    assert "system.cpu.user" in out


def test_query_metrics(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/query", json={
        "series": [
            {"metric": "system.cpu.user", "scope": "host:server-1", "pointlist": [[1700000000, 45.5]]},
            {"metric": "system.cpu.user", "scope": "host:server-2", "pointlist": [[1700000000, 52.3]]},
        ]
    })
    data = ex.query_metrics(client, "avg:system.cpu.user{*}")
    assert len(data["series"]) == 2
    out = capsys.readouterr().out
    assert "system.cpu.user" in out
    assert "45.5000" in out


def test_submit_metric(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/series", json={"status": "ok"})
    ex.submit_metric(client, "test.metric", 1.0, tags=["env:test"], metric_type="gauge")
    out = capsys.readouterr().out
    assert "test.metric" in out
    assert "1.0" in out
    req = mock_responses.calls[0].request
    assert b'"metric": "test.metric"' in req.body


def test_search_logs_v2(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE_V2}/logs/events/search", json={
        "data": [
            {"id": "log-1", "attributes": {"service": "web", "message": "Error: connection refused"}},
            {"id": "log-2", "attributes": {"service": "api", "message": "Timeout after 30s"}},
        ]
    })
    logs = ex.search_logs(client, query="status:error")
    assert len(logs) == 2
    assert logs[0]["attributes"]["service"] == "web"
    out = capsys.readouterr().out
    assert "web" in out
    assert "connection refused" in out


def test_list_incidents_v2(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE_V2}/incidents", json={
        "data": [
            {"id": "inc-1", "attributes": {"title": "DB Outage", "status": "active", "severity": "sev-1"}},
            {"id": "inc-2", "attributes": {"title": "API Latency", "status": "resolved", "severity": "sev-2"}},
        ]
    })
    incidents = ex.list_incidents(client)
    assert len(incidents) == 2
    assert incidents[0]["id"] == "inc-1"
    out = capsys.readouterr().out
    assert "DB Outage" in out
    assert "sev-1" in out


def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/monitor/999", json={"errors": ["Not found"]}, status=404)
    with pytest.raises(requests.HTTPError):
        ex.get_monitor(client, 999)


def test_from_env_requires_keys(monkeypatch):
    monkeypatch.delenv("DATADOG_API_KEY", raising=False)
    monkeypatch.delenv("DATADOG_APP_KEY", raising=False)
    with pytest.raises(SystemExit):
        DatadogClient.from_env()
