"""Autenticação local, sessão e comandos de conta."""

import pytest

from app import _load_secret_key, create_app
from app.db import get_db
from app.repositories import user_repo
from app.services import auth_service


@pytest.fixture
def auth_app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "auth-test-secret",
            "DATABASE": str(tmp_path / "auth.sqlite"),
            "AUTH_REQUIRED": True,
        }
    )
    with application.app_context():
        auth_service.create_user(get_db(), "Eliseu", "senha-segura-123")
    return application


@pytest.fixture
def auth_client(auth_app):
    return auth_app.test_client()


@pytest.fixture
def csrf(auth_client):
    with auth_client.session_transaction() as session:
        session["_csrf_token"] = "test-csrf-token"
    return "test-csrf-token"


def _login(client, csrf, username="eliseu", password="senha-segura-123", next_url=""):
    return client.post(
        "/auth/login",
        data={
            "_csrf_token": csrf,
            "username": username,
            "password": password,
            "next": next_url,
        },
    )


def test_protected_route_redirects_to_login(auth_client):
    response = auth_client.get("/questions")
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/auth/login?next=")


def test_login_page_is_available(auth_client):
    response = auth_client.get("/auth/login")
    assert response.status_code == 200
    assert "Entrar no MathLab".encode() in response.data


def test_valid_login_creates_session_and_redirects(auth_client, csrf):
    response = _login(auth_client, csrf, next_url="/history")
    assert response.status_code == 302
    assert response.headers["Location"] == "/history"
    with auth_client.session_transaction() as session:
        assert session["user_id"] == 1
        assert session["username"] == "eliseu"


def test_invalid_login_returns_401(auth_client, csrf):
    response = _login(auth_client, csrf, password="errada")
    assert response.status_code == 401
    assert "Usuário ou senha inválidos.".encode() in response.data


def test_login_requires_csrf(auth_client):
    response = auth_client.post(
        "/auth/login", data={"username": "eliseu", "password": "senha-segura-123"}
    )
    assert response.status_code == 400


@pytest.mark.parametrize(
    "target",
    ["https://example.com", "/\\evil.com", "//evil.com", "/%2f%2fevil.com"],
)
def test_external_next_is_not_used(auth_client, csrf, target):
    response = _login(auth_client, csrf, next_url=target)
    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_logout_clears_session(auth_client, csrf):
    assert _login(auth_client, csrf).status_code == 302
    with auth_client.session_transaction() as session:
        session["_csrf_token"] = "logout-token"
    response = auth_client.post(
        "/auth/logout", data={"_csrf_token": "logout-token"}
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/auth/login")
    with auth_client.session_transaction() as session:
        assert "user_id" not in session


def test_password_is_hashed(auth_app):
    with auth_app.app_context():
        user = user_repo.get_by_username(get_db(), "eliseu")
        assert user["password_hash"] != "senha-segura-123"
        assert user["password_hash"].startswith(("scrypt:", "pbkdf2:"))


def test_create_user_cli_and_set_password(auth_app):
    runner = auth_app.test_cli_runner()
    result = runner.invoke(
        auth_app.cli.commands["create-user"],
        ["maria"],
        input="outra-senha-123\noutra-senha-123\n",
    )
    assert result.exit_code == 0, result.output
    result = runner.invoke(
        auth_app.cli.commands["set-password"],
        ["maria"],
        input="nova-senha-456\nnova-senha-456\n",
    )
    assert result.exit_code == 0, result.output
    with auth_app.app_context():
        db = get_db()
        assert auth_service.authenticate(db, "maria", "nova-senha-456")["username"] == "maria"
        with pytest.raises(auth_service.InvalidCredentials):
            auth_service.authenticate(db, "maria", "outra-senha-123")


def test_short_password_is_rejected(auth_app):
    with auth_app.app_context(), pytest.raises(auth_service.AccountError):
        auth_service.create_user(get_db(), "curto", "123")


def test_local_secret_key_is_random_and_persistent(tmp_path):
    first = _load_secret_key(str(tmp_path))
    second = _load_secret_key(str(tmp_path))
    assert len(first) == 64
    assert first == second
    assert (tmp_path / ".secret_key").exists()
