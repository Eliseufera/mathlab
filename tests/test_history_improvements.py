"""Revisão de erros, evolução, meta e exportação do histórico."""

from app.repositories import question_repo, setting_repo
from app.services import attempt_service, history_service, question_service


def _submit(db, question_id, correct=True):
    alternatives = question_repo.list_alternatives(db, question_id)
    chosen = next(
        alt for alt in alternatives if bool(alt["is_correct"]) == correct
    )
    return attempt_service.submit(db, question_id, chosen["id"])[0]


def test_wrong_answer_result_and_review_show_explanation(client, db, make_question):
    question_id = make_question(
        statement="Qual é a alternativa correta?",
        explanation="A primeira alternativa soma corretamente.",
        alternatives=[("Soma", True), ("Subtração", False)],
    )
    attempt_id = _submit(db, question_id, correct=False)
    result = client.get(f"/questions/{question_id}/result?attempt={attempt_id}")
    assert result.status_code == 200
    assert "A primeira alternativa soma corretamente.".encode() in result.data
    review = client.get("/history/errors")
    assert review.status_code == 200
    assert "Qual é a alternativa correta?".encode() in review.data
    assert "A primeira alternativa soma corretamente.".encode() in review.data


def test_empty_review_has_guidance(client):
    response = client.get("/history/errors")
    assert response.status_code == 200
    assert "Nenhum erro para revisar".encode() in response.data


def test_evolution_contains_daily_metrics(db, make_question):
    question_id = make_question()
    _submit(db, question_id, correct=True)
    _submit(db, question_id, correct=False)
    rows = history_service.evolution(db)
    assert len(rows) == 1
    assert rows[0]["total"] == 2
    assert rows[0]["correct"] == 1
    assert rows[0]["percent"] == 50.0


def test_goal_can_be_updated_and_invalid_goal_is_rejected(client, db, csrf):
    response = client.post(
        "/history/goal",
        data={"_csrf_token": csrf, "goal_percentage": "85"},
    )
    assert response.status_code == 302
    assert setting_repo.get_int(db, "goal_percentage") == 85
    response = client.post(
        "/history/goal",
        data={"_csrf_token": csrf, "goal_percentage": "120"},
    )
    assert response.status_code == 302
    assert setting_repo.get_int(db, "goal_percentage") == 85


def test_history_page_shows_goal_and_chart(client, db, make_question):
    question_id = make_question()
    _submit(db, question_id)
    response = client.get("/history")
    assert response.status_code == 200
    assert "Meta de aproveitamento".encode() in response.data
    assert "Evolução recente".encode() in response.data


def test_csv_export_contains_history_and_escapes_formulas(client, db, make_question):
    question_id = make_question(
        statement="=1+1",
        explanation="@SUM(A1:A2)",
        alternatives=[("2", True), ("3", False)],
    )
    _submit(db, question_id, correct=False)
    response = client.get("/history/export")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert "mathlab-historico.csv" in response.headers["Content-Disposition"]
    content = response.get_data(as_text=True)
    assert "'=1+1" in content
    assert "'@SUM(A1:A2)" in content
    assert "Erro" in content


def test_csv_export_respects_subject_filter(client, db, make_question):
    algebra = make_question(statement="Questão de álgebra", subject_id=1)
    geometry = make_question(statement="Questão de geometria", subject_id=2)
    _submit(db, algebra)
    _submit(db, geometry)
    response = client.get("/history/export?subject=1")
    content = response.get_data(as_text=True)
    assert "Questão de álgebra" in content
    assert "Questão de geometria" not in content


def test_history_keeps_answer_snapshots_after_gabarito_changes(
    client, db, make_question
):
    question_id = make_question(
        statement="Qual alternativa permanece correta?",
        alternatives=[("Antiga correta", True), ("Nova correta", False)],
    )
    attempt_id = _submit(db, question_id, correct=False)
    question = question_repo.get(db, question_id)
    question_service.update(
        db,
        question_id,
        {
            "statement": question["statement"],
            "subject_id": question["subject_id"],
            "difficulty": question["difficulty"],
            "alternatives": [
                {"text": "Antiga correta", "is_correct": False},
                {"text": "Nova correta", "is_correct": True},
            ],
        },
    )

    wrong = history_service.list_wrong(db)[0]
    assert wrong["chosen_text"] == "Nova correta"
    assert wrong["correct_text"] == "Antiga correta"
    result = client.get(f"/questions/{question_id}/result?attempt={attempt_id}")
    assert "Nova correta".encode() in result.data
    assert "Antiga correta".encode() in result.data
