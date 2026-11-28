"""Fluxo A via HTTP: CRUD, filtros e códigos de status (T022/T023/T042)."""

from app.repositories import attempt_repo, question_repo, subject_repo


def _form(subject_id, csrf, **overrides):
    data = {
        "_csrf_token": csrf,
        "statement": "Quanto é 2 + 2?",
        "subject_id": str(subject_id),
        "difficulty": "Fácil",
        "alternative_text": ["4", "5", ""],
        "correct_alternative": "0",
    }
    data.update(overrides)
    return data


def _subject(db, name):
    return subject_repo.get_by_name(db, name)["id"]


def test_list_shows_empty_state(client):
    response = client.get("/questions")
    assert response.status_code == 200
    assert "Seu banco ainda está vazio".encode() in response.data


def test_create_question_redirects_and_persists(client, db, csrf):
    subject_id = _subject(db, "Álgebra")
    response = client.post("/questions", data=_form(subject_id, csrf))

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/questions/1")
    assert question_repo.count(db) == 1
    assert question_repo.count_correct(db, 1) == 1

    page = client.get(response.headers["Location"])
    assert page.status_code == 200
    assert "Quanto é 2 + 2?".encode() in page.data


def test_create_without_statement_is_rejected(client, db, csrf):
    subject_id = _subject(db, "Álgebra")
    response = client.post(
        "/questions", data=_form(subject_id, csrf, statement="   ")
    )

    assert response.status_code == 400
    assert "Enunciado obrigatório".encode() in response.data
    assert question_repo.count(db) == 0


def test_create_with_one_alternative_is_rejected(client, db, csrf):
    subject_id = _subject(db, "Álgebra")
    response = client.post(
        "/questions",
        data=_form(
            subject_id,
            csrf,
            alternative_text=["4", "", ""],
            correct_alternative="0",
        ),
    )

    assert response.status_code == 400
    assert "pelo menos 2 alternativas".encode() in response.data
    assert question_repo.count(db) == 0


def test_create_without_correct_answer_is_rejected(client, db, csrf):
    subject_id = _subject(db, "Álgebra")
    response = client.post(
        "/questions", data=_form(subject_id, csrf, correct_alternative="")
    )

    assert response.status_code == 400
    assert "Selecione a alternativa correta".encode() in response.data
    assert question_repo.count(db) == 0


def test_create_without_csrf_is_rejected(client, db):
    subject_id = _subject(db, "Álgebra")
    data = _form(subject_id, "")
    del data["_csrf_token"]
    response = client.post("/questions", data=data)

    assert response.status_code == 400
    assert question_repo.count(db) == 0


def test_view_missing_question_returns_404(client):
    response = client.get("/questions/999")
    assert response.status_code == 404
    assert "Questão não encontrada".encode() in response.data


def test_edit_form_is_prefilled(client, make_question):
    question_id = make_question(statement="Quanto é 10 ÷ 2?")
    response = client.get(f"/questions/{question_id}/edit")

    assert response.status_code == 200
    assert "Quanto é 10 ÷ 2?".encode() in response.data


def test_update_persists_new_values(client, db, csrf, make_question):
    question_id = make_question()
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")

    response = client.post(
        f"/questions/{question_id}",
        data=_form(
            geometry,
            csrf,
            statement="Questão atualizada?",
            difficulty="Difícil",
            alternative_text=["10", "12"],
            correct_alternative="1",
        ),
    )

    assert response.status_code == 302
    question = question_repo.get(db, question_id)
    assert question["statement"] == "Questão atualizada?"
    assert question["subject_id"] == geometry
    assert question["difficulty"] == "Difícil"
    assert question_repo.get_correct_alternative(db, question_id)["text"] == "12"


def test_invalid_update_keeps_original(client, db, csrf, make_question):
    question_id = make_question(statement="Original?")
    subject_id = subject_repo.list_all(db)[0]["id"]

    response = client.post(
        f"/questions/{question_id}",
        data=_form(subject_id, csrf, statement=""),
    )

    assert response.status_code == 400
    assert question_repo.get(db, question_id)["statement"] == "Original?"


def test_update_missing_returns_404(client, db, csrf):
    subject_id = subject_repo.list_all(db)[0]["id"]
    response = client.post("/questions/999", data=_form(subject_id, csrf))
    assert response.status_code == 404


def test_delete_removes_question(client, db, csrf, make_question):
    question_id = make_question()

    response = client.post(
        f"/questions/{question_id}/delete", data={"_csrf_token": csrf}
    )

    assert response.status_code == 302
    assert question_repo.get(db, question_id) is None


def test_delete_with_attempts_returns_409(client, db, csrf, make_question):
    question_id = make_question()
    alternative = question_repo.get_correct_alternative(db, question_id)
    attempt_repo.create(db, question_id, alternative["id"], True)

    response = client.post(
        f"/questions/{question_id}/delete", data={"_csrf_token": csrf}
    )

    assert response.status_code == 409
    assert "não pode ser excluída".encode() in response.data
    assert question_repo.get(db, question_id) is not None


def test_delete_missing_returns_404(client, csrf):
    response = client.post("/questions/999/delete", data={"_csrf_token": csrf})
    assert response.status_code == 404


def test_filters_by_subject_and_difficulty(client, db, make_question):
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")
    algebra_question = make_question(
        statement="Questão de álgebra", subject_id=algebra, difficulty="Fácil"
    )
    geometry_question = make_question(
        statement="Questão de geometria", subject_id=geometry, difficulty="Difícil"
    )

    only_algebra = client.get(f"/questions?subject={algebra}")
    assert "Questão de álgebra".encode() in only_algebra.data
    assert "Questão de geometria".encode() not in only_algebra.data
    assert algebra_question

    only_hard = client.get("/questions?difficulty=Dif%C3%ADcil")
    assert "Questão de geometria".encode() in only_hard.data
    assert "Questão de álgebra".encode() not in only_hard.data

    combined = client.get(f"/questions?subject={algebra}&difficulty=Dif%C3%ADcil")
    assert "Questão de álgebra".encode() not in combined.data
    assert "Questão de geometria".encode() not in combined.data
    assert "Nenhuma questão com esse filtro".encode() in combined.data
    assert geometry_question