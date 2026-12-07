"""Security regression tests for the AWS SSO token cache."""

import json
import os

import pytest

from sso import aws_sso


def test_save_token_creates_private_cache_file(tmp_path, monkeypatch):
    """The persisted token cache is owner-only on POSIX."""
    cache_path = tmp_path / ".sso_token_cache.json"
    monkeypatch.setattr(aws_sso, "_SCRIPT_DIR", str(tmp_path))
    monkeypatch.setattr(aws_sso, "_TOKEN_CACHE", str(cache_path))

    token = {"accessToken": "test-token", "expiresAt": 1234567890}
    aws_sso._save_token(token)

    assert json.loads(cache_path.read_text()) == token
    if os.name == "posix":
        assert cache_path.stat().st_mode & 0o777 == 0o600


def test_save_token_replaces_cache_only_after_complete_write(tmp_path, monkeypatch):
    """The previous cache remains intact until the complete temp file is ready."""
    cache_path = tmp_path / ".sso_token_cache.json"
    cache_path.write_text(json.dumps({"accessToken": "old-token"}))
    monkeypatch.setattr(aws_sso, "_SCRIPT_DIR", str(tmp_path))
    monkeypatch.setattr(aws_sso, "_TOKEN_CACHE", str(cache_path))

    real_replace = aws_sso.os.replace
    observed = {}

    def check_then_replace(source, destination):
        assert destination == str(cache_path)
        assert json.loads(cache_path.read_text()) == {"accessToken": "old-token"}
        with open(source, encoding="utf-8") as temp_file:
            observed["token"] = json.load(temp_file)
        real_replace(source, destination)

    monkeypatch.setattr(aws_sso.os, "replace", check_then_replace)
    token = {"accessToken": "new-token", "expiresAt": 1234567890}
    aws_sso._save_token(token)

    assert observed["token"] == token
    assert json.loads(cache_path.read_text()) == token
