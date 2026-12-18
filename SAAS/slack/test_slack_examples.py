"""Smoke tests for Slack API examples using mocked HTTP responses."""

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
    "slack_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

SlackClient = ex.SlackClient
BASE = "https://slack.com/api"


@pytest.fixture
def client():
    return SlackClient("xoxb_test-token")


@pytest.fixture(autouse=True)
def mock_responses():
    with responses.RequestsMock() as rsps:
        yield rsps


def test_auth_header(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/conversations.info", json={
        "ok": True,
        "channel": {"id": "C123", "name": "test", "num_members": 1, "is_archived": False, "topic": {"value": ""}}
    })
    ex.get_channel(client, "C123")
    assert mock_responses.calls[0].request.headers["Authorization"] == "Bearer xoxb_test-token"
    assert mock_responses.calls[0].request.headers["Content-Type"] == "application/json; charset=utf-8"


def test_list_channels(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/conversations.list", json={
        "ok": True,
        "channels": [
            {"id": "C123", "name": "general", "num_members": 5},
            {"id": "C456", "name": "random", "num_members": 10},
        ]
    })
    channels = ex.list_channels(client)
    assert len(channels) == 2
    assert channels[0]["id"] == "C123"
    out = capsys.readouterr().out
    assert "general" in out
    assert "random" in out


def test_get_channel(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/conversations.info", json={
        "ok": True,
        "channel": {
            "id": "C123",
            "name": "general",
            "num_members": 5,
            "is_archived": False,
            "topic": {"value": "General discussion"}
        }
    })
    channel = ex.get_channel(client, "C123")
    assert channel["id"] == "C123"
    assert channel["name"] == "general"
    out = capsys.readouterr().out
    assert "general" in out
    assert "General discussion" in out


def test_list_channel_members(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/conversations.members", json={
        "ok": True,
        "members": ["U123", "U456", "U789"]
    })
    members = ex.list_channel_members(client, "C123")
    assert len(members) == 3
    assert members[0] == "U123"
    out = capsys.readouterr().out
    assert "U123" in out


def test_create_channel(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/conversations.create", json={
        "ok": True,
        "channel": {"id": "C789", "name": "new-channel"}
    })
    channel = ex.create_channel(client, "new-channel")
    assert channel["id"] == "C789"
    assert channel["name"] == "new-channel"
    out = capsys.readouterr().out
    assert "Created Channel" in out
    assert "new-channel" in out


def test_archive_channel(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/conversations.archive", json={"ok": True})
    ex.archive_channel(client, "C123")
    out = capsys.readouterr().out
    assert "Archived Channel" in out
    assert "C123" in out


def test_join_channel(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/conversations.join", json={
        "ok": True,
        "channel": {"id": "C123", "name": "general"}
    })
    result = ex.join_channel(client, "C123")
    assert result["id"] == "C123"
    out = capsys.readouterr().out
    assert "Joined Channel" in out


def test_send_message(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/chat.postMessage", json={
        "ok": True,
        "message": {"ts": "1234567890.123456", "channel": "C123", "text": "Hello world"}
    })
    msg = ex.send_message(client, "C123", "Hello world")
    assert msg["ts"] == "1234567890.123456"
    assert msg["channel"] == "C123"
    out = capsys.readouterr().out
    assert "Message sent" in out
    assert "Hello world" in out


def test_update_message(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/chat.update", json={
        "ok": True,
        "message": {"ts": "1234567890.123456", "channel": "C123", "text": "Updated message"}
    })
    msg = ex.update_message(client, "C123", "1234567890.123456", "Updated message")
    assert msg["text"] == "Updated message"
    out = capsys.readouterr().out
    assert "Message updated" in out


def test_delete_message(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/chat.delete", json={"ok": True})
    ex.delete_message(client, "C123", "1234567890.123456")
    out = capsys.readouterr().out
    assert "Message deleted" in out


def test_get_permalink(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/chat.getPermalink", json={
        "ok": True,
        "permalink": "https://workspace.slack.com/archives/C123/p1234567890123456"
    })
    link = ex.get_permalink(client, "C123", "1234567890.123456")
    assert "slack.com/archives" in link
    out = capsys.readouterr().out
    assert "Permalink" in out


def test_list_messages(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/conversations.history", json={
        "ok": True,
        "messages": [
            {"ts": "1234567890.123456", "user": "U123", "text": "First message"},
            {"ts": "1234567890.123457", "bot_id": "B456", "text": "Bot message"},
        ]
    })
    messages = ex.list_messages(client, "C123", max_results=5)
    assert len(messages) == 2
    assert messages[0]["ts"] == "1234567890.123456"
    out = capsys.readouterr().out
    assert "First message" in out


def test_post_webhook(mock_responses, client, capsys):
    mock_responses.add(responses.POST, "https://hooks.slack.com/services/T123/B456/XXX", status=200)
    ex.post_webhook("https://hooks.slack.com/services/T123/B456/XXX", "Webhook test")
    out = capsys.readouterr().out
    assert "Webhook posted" in out


def test_add_reaction(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/reactions.add", json={"ok": True})
    ex.add_reaction(client, "C123", "1234567890.123456", "thumbsup")
    out = capsys.readouterr().out
    assert "Reaction added" in out
    assert "thumbsup" in out


def test_remove_reaction(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/reactions.remove", json={"ok": True})
    ex.remove_reaction(client, "C123", "1234567890.123456", "thumbsup")
    out = capsys.readouterr().out
    assert "Reaction removed" in out


def test_pin_message(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/pins.add", json={"ok": True})
    ex.pin_message(client, "C123", "1234567890.123456")
    out = capsys.readouterr().out
    assert "Pinned" in out


def test_list_pins(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/pins.list", json={
        "ok": True,
        "items": [
            {"message": {"ts": "1234567890.123456", "text": "Pinned message"}}
        ]
    })
    pins = ex.list_pins(client, "C123")
    assert len(pins) == 1
    out = capsys.readouterr().out
    assert "Pinned message" in out


def test_list_users(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users.list", json={
        "ok": True,
        "members": [
            {"id": "U123", "real_name": "John Doe", "name": "john", "deleted": False, "is_bot": False},
            {"id": "U456", "real_name": "Jane Smith", "name": "jane", "deleted": False, "is_bot": False},
            {"id": "U789", "real_name": "Bot", "name": "bot", "deleted": False, "is_bot": True},
        ]
    })
    users = ex.list_users(client)
    assert len(users) == 2  # bots filtered out
    assert users[0]["id"] == "U123"
    out = capsys.readouterr().out
    assert "John Doe" in out
    assert "jane" in out


def test_get_user(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users.info", json={
        "ok": True,
        "user": {
            "id": "U123",
            "name": "john",
            "real_name": "John Doe",
            "profile": {"email": "john@example.com"}
        }
    })
    user = ex.get_user(client, "U123")
    assert user["id"] == "U123"
    assert user["name"] == "john"
    out = capsys.readouterr().out
    assert "John Doe" in out
    assert "john@example.com" in out


def test_lookup_user_by_email(mock_responses, client, capsys):
    mock_responses.add(responses.GET, f"{BASE}/users.lookupByEmail", json={
        "ok": True,
        "user": {"id": "U123", "name": "john", "real_name": "John Doe"}
    })
    user = ex.lookup_user_by_email(client, "john@example.com")
    assert user["id"] == "U123"
    out = capsys.readouterr().out
    assert "john@example.com" in out


def test_upload_file(mock_responses, client, capsys):
    mock_responses.add(responses.POST, f"{BASE}/files.upload", json={
        "ok": True,
        "file": {"id": "F123", "name": "test.txt"}
    })
    file = ex.upload_file(client, "C123", "Test content", "test.txt", "Test File")
    assert file["id"] == "F123"
    assert file["name"] == "test.txt"
    out = capsys.readouterr().out
    assert "File uploaded" in out
    assert "F123" in out


def test_http_error_raises(mock_responses, client):
    mock_responses.add(responses.GET, f"{BASE}/conversations.info", json={"ok": False, "error": "channel_not_found"}, )
    with pytest.raises(RuntimeError):
        ex.get_channel(client, "C999")


def test_client_from_env(monkeypatch):
    monkeypatch.setenv("SLACK_BOT_TOKEN", "xoxb_env-token")
    # Use a temp file that doesn't exist
    client = SlackClient.from_env(env_file="/nonexistent/.env")
    assert client.headers["Authorization"] == "Bearer xoxb_env-token"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])