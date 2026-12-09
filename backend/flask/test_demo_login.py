import os
import subprocess
import sys
from pathlib import Path

import app as flask_app
import pytest


class TestConfig(flask_app.Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    JWT_SECRET_KEY = "test-secret-" + "x" * 32


@pytest.fixture()
def client(monkeypatch):
    app = flask_app.create_app(TestConfig)
    with app.app_context():
        flask_app.db.create_all()
        yield app.test_client()


@pytest.fixture()
def user(client):
    """Create a test user with a known password."""
    user = flask_app.User(email="test@example.com", name="testuser")
    user.set_password("secure-password-123")
    flask_app.db.session.add(user)
    flask_app.db.session.commit()
    return user


def login(client, email, password):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_login_with_valid_credentials(client, user):
    r = login(client, "test@example.com", "secure-password-123")
    assert r.status_code == 200
    assert r.get_json()["access_token"]


def test_login_with_wrong_password_rejected(client, user):
    assert login(client, "test@example.com", "wrong-password").status_code == 401


def test_login_nonexistent_user_rejected(client, user):
    assert login(client, "nonexistent@example.com", "secure-password-123").status_code == 401


def test_login_inactive_user_rejected(client):
    user = flask_app.User(email="inactive@example.com", name="inactive", active=False)
    user.set_password("password")
    flask_app.db.session.add(user)
    flask_app.db.session.commit()
    assert login(client, "inactive@example.com", "password").status_code == 403


def test_password_is_hashed_not_stored_plaintext(client, user):
    from sqlalchemy import select
    stored = flask_app.db.session.scalar(
        select(flask_app.User.password_hash).where(flask_app.User.email == "test@example.com")
    )
    assert stored != "secure-password-123"
    assert stored.startswith("scrypt:") or stored.startswith("pbkdf2:") or stored.startswith("bcrypt:")


def test_case_insensitive_email_lookup(client, user):
    # User created as "test@example.com" but login with different case
    r = login(client, "TEST@EXAMPLE.COM", "secure-password-123")
    assert r.status_code == 200
    assert r.get_json()["access_token"]


def test_create_app_fails_without_jwt_secret():
    class NoSecret(TestConfig):
        JWT_SECRET_KEY = None

    with pytest.raises(RuntimeError, match="JWT_SECRET must be set"):
        flask_app.create_app(NoSecret)


def test_default_config_has_no_fallback_secret():
    env = {k: v for k, v in os.environ.items() if k != "JWT_SECRET"}
    env["DATABASE_URL"] = "sqlite://"
    code = "import app; app.create_app()"
    r = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).parent,
                       env=env, capture_output=True, text=True)
    assert r.returncode != 0
    assert "JWT_SECRET must be set" in r.stderr
