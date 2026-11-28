"""Segurança: SQL injection, XSS e CSRF (T043, CA-14)."""

from app.repositories import question_repo


def test_sql_injection_payload_is_stored_safely(db, make_question):
    payload = "4'); DROP TABLE question;--"
    question_id = make_question(statement=payload)

    assert question_repo.get(db, question_id)["statement"] == payload
    assert question_repo.count(db) == 1
    # A tabela continua existindo e consultável.
    assert db.execute("SELECT COUNT(*) FROM question").fetchone()[0] == 1


def test_sql_injection_in_filters_does_not_break_query(client):
    response = client.get("/questions?subject=1%20OR%201=1&difficulty=F%C3%A1cil")
    assert response.status_code == 200


def test_stored_xss_is_escaped_in_list_and_view(client, db, make_question):
    payload = "<script>alert('xss')</script>"
    question_id = make_question(
        statement=payload,
        alternatives=[("<img src=x onerror=alert(1)>", True), ("ok", False)],
    )

    listing = client.get("/questions")
    detail = client.get(f"/questions/{question_id}")

    assert b"<script>alert" not in listing.data
    assert b"&lt;script&gt;" in listing.data
    assert b"<img src=x" not in detail.data
    assert b"&lt;img src=x" in detail.data


def test_stored_xss_is_escaped_on_answer_page(client, db, make_question):
    payload = "<b onmouseover=alert(1)>alternativa</b>"
    question_id = make_question(
        statement="Questão segura?",
        alternatives=[(payload, True), ("outra", False)],
    )

    response = client.get(f"/questions/{question_id}/answer")

    assert b"<b onmouseover" not in response.data
    assert b"&lt;b onmouseover" in response.data


def test_invalid_csrf_token_is_rejected(client, db):
    subject_id = db.execute("SELECT id FROM subject LIMIT 1").fetchone()["id"]
    response = client.post(
        "/questions",
        data={
            "_csrf_token": "errado",
            "statement": "Questão?",
            "subject_id": str(subject_id),
            "difficulty": "Fácil",
            "alternative_text": ["4", "5"],
            "correct_alternative": "0",
        },
    )

    assert response.status_code == 400
    assert question_repo.count(db) == 0


def test_non_ascii_csrf_token_returns_400_instead_of_500(client, db):
    with client.session_transaction() as session:
        session["_csrf_token"] = "token-válido"
    response = client.post(
        "/questions",
        data={"_csrf_token": "inválido"},
    )
    assert response.status_code == 400


def test_invalid_subject_filters_do_not_raise(client):
    for route in ("/questions", "/history", "/history/errors", "/history/export"):
        for value in ("²", "999999999999999999999999999999"):
            response = client.get(route, query_string={"subject": value})
            assert response.status_code == 200


def test_subject_injection_is_rejected(client, db, csrf):
    response = client.post(
        "/questions",
        data={
            "_csrf_token": csrf,
            "statement": "Questão?",
            "subject_id": "1 OR 1=1",
            "difficulty": "Fácil",
            "alternative_text": ["4", "5"],
            "correct_alternative": "0",
        },
    )

    assert response.status_code == 400
    assert "Assunto inválido".encode() in response.data
    assert question_repo.count(db) == 0