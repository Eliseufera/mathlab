"""Melhorias do banco de questões: busca, ordem, paginação e prévia."""

import pytest

from app.repositories import question_repo
from app.services import question_service


def _form_data(statement="Qual é a soma?", explanation="Some os valores."):
    return {
        "statement": statement,
        "explanation": explanation,
        "subject_id": "1",
        "difficulty": "Fácil",
        "alternative_text": ["4", "5", ""],
        "correct_alternative": "0",
    }


def test_search_matches_statement_and_alternative(db, make_question):
    first = make_question(statement="Soma de dois números", alternatives=[("7", True), ("8", False)])
    make_question(statement="Outra questão", alternatives=[("nove", True), ("dez", False)])
    rows = question_repo.list_all(db, search="números")
    assert [row["id"] for row in rows] == [first]
    rows = question_repo.list_all(db, search="nove")
    assert len(rows) == 1


def test_search_treats_wildcards_as_text(db, make_question):
    literal = make_question(statement="Quanto vale 50%?")
    make_question(statement="Questão sem símbolo")
    rows = question_repo.list_all(db, search="50%")
    assert [row["id"] for row in rows] == [literal]


def test_list_supports_sort_limit_and_offset(db, make_question):
    ids = [make_question(statement=f"Questão {index}") for index in range(5)]
    rows = question_repo.list_all(db, sort="oldest", limit=2, offset=1)
    assert [row["id"] for row in rows] == ids[1:3]
    assert question_repo.count_filtered(db) == 5


def test_route_search_and_pagination(client, db, make_question):
    for index in range(13):
        make_question(statement=f"Questão {index}")
    response = client.get("/questions?page=2")
    assert response.status_code == 200
    assert "Página 2 de 2".encode() in response.data
    response = client.get("/questions?q=Quest%C3%A3o%2012")
    assert "Questão 12".encode() in response.data
    assert "Questão 0".encode() not in response.data


def test_form_has_explanation_and_live_preview(client):
    response = client.get("/questions/new")
    assert response.status_code == 200
    assert 'name="explanation"'.encode() in response.data
    assert b"data-question-form" in response.data
    assert b"data-preview-statement-label" in response.data


def test_create_persists_explanation(client, db, csrf):
    response = client.post(
        "/questions", data={"_csrf_token": csrf, **_form_data()}
    )
    assert response.status_code == 302
    question = question_repo.list_all(db)[0]
    assert question["explanation"] == "Some os valores."
    page = client.get(f"/questions/{question['id']}")
    assert "Some os valores.".encode() in page.data


def test_duplicate_creates_an_editable_copy(client, db, csrf, make_question):
    original = make_question(
        statement="Questão para copiar",
        explanation="Comentário copiado.",
        alternatives=[("A", True), ("B", False)],
    )
    response = client.post(
        f"/questions/{original}/duplicate", data={"_csrf_token": csrf}
    )
    assert response.status_code == 302
    assert response.headers["Location"].startswith(f"/questions/")
    rows = question_repo.list_all(db)
    assert len(rows) == 2
    copied = next(row for row in rows if row["id"] != original)
    assert copied["statement"] == "Questão para copiar"
    assert copied["explanation"] == "Comentário copiado."
    alternatives = question_repo.list_alternatives(db, copied["id"])
    assert [(alt["text"], alt["is_correct"]) for alt in alternatives] == [
        ("A", 1), ("B", 0)
    ]


def test_duplicate_missing_question_returns_404(client, csrf):
    response = client.post(
        "/questions/999/duplicate", data={"_csrf_token": csrf}
    )
    assert response.status_code == 404


def test_duplicate_service_missing_question_raises(db):
    with pytest.raises(question_service.QuestionNotFound):
        question_service.duplicate(db, 999)
