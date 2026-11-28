import pytest

from app import create_app
from app.db import get_db


@pytest.fixture
def app(tmp_path):
    db_path = tmp_path / "test.sqlite"
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "DATABASE": str(db_path),
            "AUTH_REQUIRED": False,
        }
    )
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    with app.app_context():
        yield get_db()


@pytest.fixture
def csrf(client):
    with client.session_transaction() as session:
        session["_csrf_token"] = "test-csrf-token"
    return "test-csrf-token"


@pytest.fixture
def make_question(db):
    """Cria uma questão válida (e devolve o id) para uso nos testes."""
    from app.repositories import subject_repo
    from app.services import question_service

    counter = {"n": 0}

    def _make(statement=None, subject_id=None, difficulty="Fácil",
              alternatives=None, explanation=""):
        counter["n"] += 1
        if statement is None:
            statement = f"Questão de teste {counter['n']}?"
        if subject_id is None:
            subject_id = subject_repo.list_all(db)[0]["id"]
        if alternatives is None:
            alternatives = [("4", True), ("5", False)]
        return question_service.create(
            db,
            {
                "statement": statement,
                "explanation": explanation,
                "subject_id": subject_id,
                "difficulty": difficulty,
                "alternatives": [
                    {"text": text, "is_correct": correct}
                    for text, correct in alternatives
                ],
            },
        )

    return _make