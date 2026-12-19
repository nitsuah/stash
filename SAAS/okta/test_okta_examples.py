"""Smoke tests for Okta Management API examples using mocked HTTP responses."""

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
    "okta_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

OktaClient = ex.OktaClient
BASE = "https://example.okta.com/api/v1"


@pytest.fixture
def client():
    return OktaClient("example.okta.com", "test-api-token")


@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock() as rsps:
        yield rsps


def test_auth_header(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/users", json=[])
    ex.list_users(client)
    assert mock_responses.calls[0].request.headers["Authorization"] == "SSWS test-api-token"
    assert mock_responses.calls[0].request.headers["Accept"] == "application/json"
    assert mock_responses.calls[0].request.headers["Content-Type"] == "application/json"


def test_list_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users", json=[
        {"id": "00u1", "status": "ACTIVE", "profile": {"login": "user1@example.com", "displayName": "User One"}},
        {"id": "00u2", "status": "ACTIVE", "profile": {"login": "user2@example.com", "displayName": "User Two"}},
    ])
    users = ex.list_users(client)
    assert len(users) == 2
    assert users[0]["id"] == "00u1"
    out = capsys.readouterr().out
    assert "user1@example.com" in out
    assert "User One" in out


def test_list_users_with_status(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users", match=[responses.matchers.query_param_matcher({"limit": "20", "filter": 'status eq "INACTIVE"'})], json=[])
    ex.list_users(client, status="INACTIVE")
    out = capsys.readouterr().out
    assert "(INACTIVE)" in out


def test_get_user(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users/00u1", json={
        "id": "00u1", "status": "ACTIVE",
        "profile": {"login": "user1@example.com", "firstName": "User", "lastName": "One", "email": "user1@example.com", "department": "Engineering"}
    })
    user = ex.get_user(client, "00u1")
    assert user["id"] == "00u1"
    assert user["profile"]["login"] == "user1@example.com"
    out = capsys.readouterr().out
    assert "user1@example.com" in out
    assert "Engineering" in out


def test_search_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users", match=[responses.matchers.query_param_matcher({"search": "profile.email sw user1", "limit": "20"})], json=[
        {"id": "00u1", "profile": {"login": "user1@example.com", "displayName": "User One"}},
    ])
    users = ex.search_users(client, "profile.email sw user1")
    assert len(users) == 1
    assert users[0]["id"] == "00u1"
    out = capsys.readouterr().out
    assert "profile.email sw user1" in out
    assert "user1@example.com" in out


def test_create_user(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users?activate=false", json={
        "id": "00u3", "status": "STAGED",
        "profile": {"login": "new@example.com", "firstName": "New", "lastName": "User", "email": "new@example.com"}
    })
    user = ex.create_user(client, "New", "User", "new@example.com", activate=False)
    assert user["id"] == "00u3"
    assert user["status"] == "STAGED"
    out = capsys.readouterr().out
    assert "Created User" in out
    assert "new@example.com" in out


def test_update_user(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users/00u1", json={
        "id": "00u1", "status": "ACTIVE",
        "profile": {"login": "user1@example.com", "firstName": "Updated", "lastName": "User", "department": "Engineering"}
    })
    user = ex.update_user(client, "00u1", {"firstName": "Updated", "department": "Engineering"})
    assert user["profile"]["firstName"] == "Updated"
    out = capsys.readouterr().out
    assert "Updated User" in out
    assert "firstName" in out
    assert "department" in out


def test_deactivate_user(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users/00u1/lifecycle/deactivate", status=200)
    ex.deactivate_user(client, "00u1")
    out = capsys.readouterr().out
    assert "Deactivated User" in out
    assert "00u1" in out


def test_activate_user(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users/00u1/lifecycle/activate?sendEmail=true", json={"status": "ACTIVE"})
    result = ex.activate_user(client, "00u1", send_email=True)
    assert result["status"] == "ACTIVE"
    out = capsys.readouterr().out
    assert "Activated User" in out
    assert "send_email=True" in out


def test_suspend_user(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users/00u1/lifecycle/suspend", status=200)
    ex.suspend_user(client, "00u1")
    out = capsys.readouterr().out
    assert "Suspended User" in out
    assert "00u1" in out


def test_reset_password(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/users/00u1/lifecycle/resetPassword?sendEmail=true", json={"resetPasswordUrl": "https://example.okta.com/reset/token"})
    result = ex.reset_password(client, "00u1", send_email=True)
    assert "resetPasswordUrl" in result
    out = capsys.readouterr().out
    assert "Password Reset" in out
    assert "send_email=True" in out


def test_delete_user(mock_responses, client, capsys):
    mock_responses.add(responses.DELETE, f"{BASE}/users/00u1", status=204)
    ex.delete_user(client, "00u1")
    out = capsys.readouterr().out
    assert "Deleted User" in out
    assert "00u1" in out


def test_list_user_groups(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users/00u1/groups", json=[
        {"id": "00g1", "profile": {"name": "Engineering", "description": "Eng team"}},
        {"id": "00g2", "profile": {"name": "Admins", "description": "Admin team"}},
    ])
    groups = ex.list_user_groups(client, "00u1")
    assert len(groups) == 2
    assert groups[0]["id"] == "00g1"
    out = capsys.readouterr().out
    assert "Engineering" in out
    assert "Admins" in out


def test_list_user_apps(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users/00u1/appLinks", json=[
        {"id": "0oa1", "appName": "github", "label": "GitHub"},
        {"id": "0oa2", "appName": "slack", "label": "Slack"},
    ])
    apps = ex.list_user_apps(client, "00u1")
    assert len(apps) == 2
    assert apps[0]["appName"] == "github"
    out = capsys.readouterr().out
    assert "GitHub" in out
    assert "Slack" in out


def test_list_groups(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/groups", json=[
        {"id": "00g1", "profile": {"name": "Engineering", "description": "Engineering team"}},
        {"id": "00g2", "profile": {"name": "Admins", "description": "Admin team"}},
    ])
    groups = ex.list_groups(client)
    assert len(groups) == 2
    assert groups[0]["id"] == "00g1"
    out = capsys.readouterr().out
    assert "Engineering" in out
    assert "Admins" in out


def test_list_groups_with_query(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/groups", match=[responses.matchers.query_param_matcher({"limit": "20", "q": "Engineering"})], json=[])
    ex.list_groups(client, query="Engineering")


def test_get_group(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/groups/00g1", json={
        "id": "00g1", "profile": {"name": "Engineering", "description": "Engineering team"},
        "objectClass": ["okta:user_group"]
    })
    group = ex.get_group(client, "00g1")
    assert group["id"] == "00g1"
    assert group["profile"]["name"] == "Engineering"
    out = capsys.readouterr().out
    assert "Engineering" in out


def test_list_group_members(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/groups/00g1/users", match=[responses.matchers.query_param_matcher({"limit": "20"})], json=[
        {"id": "00u1", "profile": {"login": "user1@example.com", "displayName": "User One"}},
        {"id": "00u2", "profile": {"login": "user2@example.com", "displayName": "User Two"}},
    ])
    members = ex.list_group_members(client, "00g1")
    assert len(members) == 2
    assert members[0]["id"] == "00u1"
    out = capsys.readouterr().out
    assert "user1@example.com" in out
    assert "user2@example.com" in out


def test_create_group(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/groups", json={
        "id": "00g3", "profile": {"name": "NewGroup", "description": "New group"}
    })
    group = ex.create_group(client, "NewGroup", "New group")
    assert group["id"] == "00g3"
    assert group["profile"]["name"] == "NewGroup"
    out = capsys.readouterr().out
    assert "Created Group" in out
    assert "NewGroup" in out


def test_add_user_to_group(mock_responses, client, capsys):
    mock_responses.add(responses.PUT, f"{BASE}/groups/00g1/users/00u1", status=204)
    ex.add_user_to_group(client, "00g1", "00u1")
    out = capsys.readouterr().out
    assert "Added to Group" in out
    assert "user=00u1" in out
    assert "group=00g1" in out


def test_remove_user_from_group(mock_responses, client, capsys):
    mock_responses.add(responses.DELETE, f"{BASE}/groups/00g1/users/00u1", status=204)
    ex.remove_user_from_group(client, "00g1", "00u1")
    out = capsys.readouterr().out
    assert "Removed from Group" in out
    assert "user=00u1" in out
    assert "group=00g1" in out


def test_list_apps(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/apps", match=[responses.matchers.query_param_matcher({"limit": "20", "filter": 'status eq "ACTIVE"'})], json=[
        {"id": "0oa1", "status": "ACTIVE", "name": "github", "label": "GitHub"},
        {"id": "0oa2", "status": "ACTIVE", "name": "slack", "label": "Slack"},
    ])
    apps = ex.list_apps(client)
    assert len(apps) == 2
    assert apps[0]["id"] == "0oa1"
    out = capsys.readouterr().out
    assert "GitHub" in out
    assert "Slack" in out


def test_list_apps_all_status(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/apps", match=[responses.matchers.query_param_matcher({"limit": "20"})], json=[])
    ex.list_apps(client, active_only=False)


def test_get_app(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/apps/0oa1", json={
        "id": "0oa1", "label": "GitHub", "name": "github", "status": "ACTIVE", "signOnMode": "SAML_2_0"
    })
    app = ex.get_app(client, "0oa1")
    assert app["id"] == "0oa1"
    assert app["label"] == "GitHub"
    out = capsys.readouterr().out
    assert "GitHub" in out
    assert "SAML_2_0" in out


def test_list_app_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/apps/0oa1/users", match=[responses.matchers.query_param_matcher({"limit": "20"})], json=[
        {"id": "00u1", "credentials": {"userName": "user1@example.com"}, "scope": "USER"},
        {"id": "00u2", "credentials": {"userName": "user2@example.com"}, "scope": "USER"},
    ])
    users = ex.list_app_users(client, "0oa1")
    assert len(users) == 2
    assert users[0]["id"] == "00u1"
    out = capsys.readouterr().out
    assert "user1@example.com" in out
    assert "USER" in out


def test_list_app_groups(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/apps/0oa1/groups", json=[
        {"id": "00g1", "priority": 1},
        {"id": "00g2", "priority": 2},
    ])
    groups = ex.list_app_groups(client, "0oa1")
    assert len(groups) == 2
    assert groups[0]["id"] == "00g1"
    out = capsys.readouterr().out
    assert "priority=1" in out
    assert "priority=2" in out


def test_list_user_factors(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users/00u1/factors", json=[
        {"id": "opf1", "status": "ACTIVE", "factorType": "token:software:totp", "provider": "OKTA"},
        {"id": "opf2", "status": "ACTIVE", "factorType": "token:software:totp", "provider": "GOOGLE"},
    ])
    factors = ex.list_user_factors(client, "00u1")
    assert len(factors) == 2
    assert factors[0]["id"] == "opf1"
    out = capsys.readouterr().out
    assert "ACTIVE" in out
    assert "OKTA" in out
    assert "GOOGLE" in out


def test_reset_user_factors(mock_responses, client, capsys):
    mock_responses.add(responses.DELETE, f"{BASE}/users/00u1/factors", status=204)
    ex.reset_user_factors(client, "00u1")
    out = capsys.readouterr().out
    assert "Reset MFA" in out
    assert "00u1" in out


def test_list_logs(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/logs", json=[
        {"published": "2026-01-01T12:00:00.000Z", "eventType": "user.session.start", "actor": {"displayName": "User One"}},
        {"published": "2026-01-01T11:00:00.000Z", "eventType": "user.authentication.sso", "actor": {"displayName": "User Two"}},
    ])
    events = ex.list_logs(client, since_minutes=60, limit=20)
    assert len(events) == 2
    assert events[0]["eventType"] == "user.session.start"
    out = capsys.readouterr().out
    assert "user.session.start" in out
    assert "User One" in out


def test_list_logs_with_event_type(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/logs", json=[])
    ex.list_logs(client, event_type="user.session.start")


def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/users/00u999", json={"errorCode": "E0000007", "errorSummary": "Not found"}, status=404)
    with pytest.raises(requests.HTTPError):
        ex.get_user(client, "00u999")


def test_client_from_env(monkeypatch):
    monkeypatch.setenv("OKTA_DOMAIN", "test.okta.com")
    monkeypatch.setenv("OKTA_API_TOKEN", "env-api-token")
    client = OktaClient.from_env(env_file="/nonexistent/.env")
    assert client.base == "https://test.okta.com/api/v1"
    assert client.headers["Authorization"] == "SSWS env-api-token"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
