"""Fluxo B via HTTP: resposta, correção, PRG e resultado (T024/T027/T028)."""

from app.repositories import attempt_repo, question_repo


def _alternatives(db, question_id):
    return question_repo.list_alternatives(db, question_id)


def test_answer_page_hides_the_answer_key(client, db, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])

    response = client.get(f"/questions/{question_id}/answer")

    assert response.status_code == 200
    assert "Questão de teste".encode() in response.data
    assert b"4" in response.data
    assert b"Correta" not in response.data


def test_answer_missing_question_returns_404(client, csrf):
    assert client.get("/questions/999/answer").status_code == 404
    assert (
        client.post(
            "/questions/999/answer",
            data={"_csrf_token": csrf, "alternative_id": "1"},
        ).status_code
        == 404
    )


def test_correct_answer_registers_attempt_and_redirects(client, db, csrf, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])
    correct = question_repo.get_correct_alternative(db, question_id)

    response = client.post(
        f"/questions/{question_id}/answer",
        data={"_csrf_token": csrf, "alternative_id": str(correct["id"])},
    )

    assert response.status_code == 302
    assert "/result?attempt=" in response.headers["Location"]
    assert attempt_repo.count(db, question_id=question_id) == 1

    result = client.get(response.headers["Location"])
    assert result.status_code == 200
    assert "Resposta correta".encode() in result.data


def test_refreshing_result_does_not_duplicate_attempt(client, db, csrf, make_question):
    question_id = make_question()
    correct = question_repo.get_correct_alternative(db, question_id)
    response = client.post(
        f"/questions/{question_id}/answer",
        data={"_csrf_token": csrf, "alternative_id": str(correct["id"])},
    )

    client.get(response.headers["Location"])
    client.get(response.headers["Location"])

    assert attempt_repo.count(db, question_id=question_id) == 1


def test_wrong_answer_shows_correct_alternative(client, db, csrf, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])
    wrong = next(
        alt for alt in _alternatives(db, question_id) if not alt["is_correct"]
    )

    response = client.post(
        f"/questions/{question_id}/answer",
        data={"_csrf_token": csrf, "alternative_id": str(wrong["id"])},
    )
    result = client.get(response.headers["Location"])

    assert result.status_code == 200
    assert "Resposta incorreta".encode() in result.data
    assert "Resposta correta".encode() in result.data
    assert attempt_repo.count(db, question_id=question_id) == 1


def test_invalid_alternative_is_rejected_without_attempt(client, db, csrf, make_question):
    first = make_question()
    second = make_question()
    foreign = _alternatives(db, first)[0]

    response = client.post(
        f"/questions/{second}/answer",
        data={"_csrf_token": csrf, "alternative_id": str(foreign["id"])},
    )

    assert response.status_code == 400
    assert "não pertence".encode() in response.data
    assert attempt_repo.count(db) == 0


def test_answer_without_selection_is_rejected(client, db, csrf, make_question):
    question_id = make_question()
    response = client.post(
        f"/questions/{question_id}/answer", data={"_csrf_token": csrf}
    )

    assert response.status_code == 400
    assert "Selecione uma alternativa".encode() in response.data
    assert attempt_repo.count(db) == 0


def test_answer_without_csrf_is_rejected(client, db, make_question):
    question_id = make_question()
    correct = question_repo.get_correct_alternative(db, question_id)
    response = client.post(
        f"/questions/{question_id}/answer",
        data={"alternative_id": str(correct["id"])},
    )

    assert response.status_code == 400
    assert attempt_repo.count(db) == 0


def test_result_requires_attempt_belonging_to_question(client, db, csrf, make_question):
    question_id = make_question()
    other_id = make_question()
    correct = question_repo.get_correct_alternative(db, question_id)
    response = client.post(
        f"/questions/{question_id}/answer",
        data={"_csrf_token": csrf, "alternative_id": str(correct["id"])},
    )
    location = response.headers["Location"]

    assert client.get(f"/questions/{question_id}/result").status_code == 404
    assert client.get(location).status_code == 200

    attempt_id = int(location.rsplit("=", 1)[1])
    foreign = client.get(f"/questions/{other_id}/result?attempt={attempt_id}")
    assert foreign.status_code == 404