"""Agregação do histórico (T029, CA-11/CA-12)."""

from app.repositories import question_repo, subject_repo
from app.services import attempt_service, history_service


def _answer(db, question_id, correct):
    alternatives = question_repo.list_alternatives(db, question_id)
    chosen = next(
        alt for alt in alternatives if bool(alt["is_correct"]) is correct
    )
    attempt_service.submit(db, question_id, chosen["id"])


def _subject(db, name):
    return subject_repo.get_by_name(db, name)["id"]


def test_empty_history_has_zero_metrics(db):
    metrics = history_service.get_metrics(db)
    assert metrics == {
        "total": 0,
        "correct": 0,
        "incorrect": 0,
        "percent": 0.0,
    }
    assert history_service.get_history(db)["recent"] == []
    assert history_service.by_subject(db) == []


def test_metrics_are_derived_from_attempts(db, make_question):
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")
    first = make_question(subject_id=algebra, difficulty="Fácil")
    second = make_question(subject_id=geometry, difficulty="Difícil")

    _answer(db, first, correct=True)
    _answer(db, first, correct=False)
    _answer(db, second, correct=True)

    metrics = history_service.get_metrics(db)
    assert metrics["total"] == 3
    assert metrics["correct"] == 2
    assert metrics["incorrect"] == 1
    assert metrics["percent"] == 66.7


def test_filters_reflect_only_the_subset(db, make_question):
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")
    algebra_question = make_question(subject_id=algebra, difficulty="Fácil")
    geometry_question = make_question(subject_id=geometry, difficulty="Difícil")

    _answer(db, algebra_question, correct=True)
    _answer(db, geometry_question, correct=False)

    by_subject = history_service.get_metrics(db, subject_id=algebra)
    assert by_subject["total"] == 1
    assert by_subject["correct"] == 1
    assert by_subject["percent"] == 100.0

    by_difficulty = history_service.get_metrics(db, difficulty="Difícil")
    assert by_difficulty["total"] == 1
    assert by_difficulty["incorrect"] == 1

    combined = history_service.get_metrics(
        db, subject_id=geometry, difficulty="Fácil"
    )
    assert combined["total"] == 0
    assert combined["percent"] == 0.0


def test_recent_attempts_carry_question_context(db, make_question):
    question_id = make_question(statement="Quanto é 7 × 8?")
    _answer(db, question_id, correct=True)

    recent = history_service.list_recent(db)
    assert len(recent) == 1
    assert recent[0]["question_id"] == question_id
    assert recent[0]["statement"] == "Quanto é 7 × 8?"
    assert recent[0]["is_correct"] == 1
    assert recent[0]["chosen_text"]
    assert recent[0]["subject_name"]


def test_by_subject_aggregates_and_sorts(db, make_question):
    algebra = _subject(db, "Álgebra")
    geometry = _subject(db, "Geometria")
    a1 = make_question(subject_id=algebra)
    g1 = make_question(subject_id=geometry)
    _answer(db, a1, correct=True)
    _answer(db, g1, correct=False)

    rows = history_service.by_subject(db)

    assert [row["name"] for row in rows] == ["Álgebra", "Geometria"]
    data = {row["name"]: row for row in rows}
    assert data["Álgebra"]["percent"] == 100.0
    assert data["Geometria"]["percent"] == 0.0


def test_date_filters_are_applied(db, make_question):
    question_id = make_question()
    _answer(db, question_id, correct=True)

    assert history_service.get_metrics(db, date_from="2000-01-01")["total"] == 1
    assert history_service.get_metrics(db, date_to="2000-01-01")["total"] == 0


def test_overall_metrics_used_by_home(db, make_question):
    question_id = make_question()
    _answer(db, question_id, correct=True)

    metrics = history_service.overall_metrics(db)
    assert metrics["total"] == 1
    assert metrics["correct"] == 1
    assert metrics["incorrect"] == 0
    assert metrics["percent"] == 100.0