"""Rota de histórico: métricas, filtros e base vazia (T030/T042)."""

from app.repositories import question_repo, subject_repo
from app.services import attempt_service


def _answer(db, question_id, correct):
    alternatives = question_repo.list_alternatives(db, question_id)
    chosen = next(
        alt for alt in alternatives if bool(alt["is_correct"]) is correct
    )
    attempt_service.submit(db, question_id, chosen["id"])


def _subject(db, name):
    return subject_repo.get_by_name(db, name)["id"]


def test_empty_history_renders_with_message(client):
    response = client.get("/history")
    assert response.status_code == 200
    assert "Nenhuma tentativa registrada".encode() in response.data


def test_history_shows_metrics_from_attempts(client, db, make_question):
    question_id = make_question()
    _answer(db, question_id, correct=True)
    _answer(db, question_id, correct=False)

    response = client.get("/history")

    assert response.status_code == 200
    assert "50.0%".encode() in response.data
    assert "Tentativas".encode() in response.data
    assert "Desempenho por assunto".encode() in response.data


def test_history_filters_by_subject(client, db, make_question):
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")
    algebra_question = make_question(subject_id=algebra)
    geometry_question = make_question(subject_id=geometry)
    _answer(db, algebra_question, correct=True)
    _answer(db, geometry_question, correct=False)

    assert "50.0%".encode() in client.get("/history").data
    assert "100.0%".encode() in client.get(f"/history?subject={algebra}").data


def test_history_filters_by_difficulty(client, db, make_question):
    easy = make_question(difficulty="Fácil")
    hard = make_question(difficulty="Difícil")
    _answer(db, easy, correct=True)
    _answer(db, hard, correct=False)

    response = client.get("/history?difficulty=Dif%C3%ADcil")
    assert response.status_code == 200
    assert "0.0%".encode() in response.data


def test_history_ignores_invalid_filters(client, db, make_question):
    question_id = make_question()
    _answer(db, question_id, correct=True)

    response = client.get(
        "/history?subject=abc&difficulty=Imposs%C3%ADvel&from=31-12-2020&to=x"
    )

    assert response.status_code == 200
    assert "100.0%".encode() in response.data