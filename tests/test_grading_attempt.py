"""Correção binária e registro append-only de tentativas (T025/T026)."""

import pytest

from app.repositories import attempt_repo, question_repo
from app.services import attempt_service, grading_service


def test_grade_correct_choice(db, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])
    correct = question_repo.get_correct_alternative(db, question_id)

    result = grading_service.grade(db, question_id, correct["id"])

    assert result["is_correct"] is True
    assert result["chosen"]["id"] == correct["id"]


def test_grade_wrong_choice_returns_correct_answer(db, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])
    wrong = next(
        alt for alt in question_repo.list_alternatives(db, question_id)
        if not alt["is_correct"]
    )

    result = grading_service.grade(db, question_id, wrong["id"])

    assert result["is_correct"] is False
    assert result["correct"]["text"] == "4"


def test_grade_rejects_alternative_from_another_question(db, make_question):
    first = make_question()
    second = make_question()
    foreign = question_repo.list_alternatives(db, first)[0]

    with pytest.raises(grading_service.InvalidAlternative):
        grading_service.grade(db, second, foreign["id"])


def test_grade_rejects_unknown_alternative(db, make_question):
    question_id = make_question()
    with pytest.raises(grading_service.InvalidAlternative):
        grading_service.grade(db, question_id, 9999)


def test_grade_missing_question_raises(db):
    with pytest.raises(grading_service.GradingNotFound):
        grading_service.grade(db, 9999, 1)


def test_submit_registers_exactly_one_attempt_per_answer(db, make_question):
    question_id = make_question()
    correct = question_repo.get_correct_alternative(db, question_id)
    wrong = next(
        alt for alt in question_repo.list_alternatives(db, question_id)
        if not alt["is_correct"]
    )

    first_id, first = attempt_service.submit(db, question_id, correct["id"])
    second_id, second = attempt_service.submit(db, question_id, wrong["id"])

    assert first["is_correct"] is True
    assert second["is_correct"] is False
    assert attempt_repo.count(db, question_id=question_id) == 2

    stored_first = attempt_repo.get(db, first_id)
    stored_second = attempt_repo.get(db, second_id)
    assert stored_first["alternative_id"] == correct["id"]
    assert stored_second["alternative_id"] == wrong["id"]


def test_submit_does_not_register_on_invalid_alternative(db, make_question):
    first = make_question()
    second = make_question()
    foreign = question_repo.list_alternatives(db, first)[0]

    with pytest.raises(grading_service.InvalidAlternative):
        attempt_service.submit(db, second, foreign["id"])

    assert attempt_repo.count(db) == 0


def test_attempt_keeps_result_snapshot_after_key_change(db, make_question):
    question_id = make_question(alternatives=[("4", True), ("5", False)])
    chosen = next(
        alt for alt in question_repo.list_alternatives(db, question_id)
        if not alt["is_correct"]
    )
    attempt_id, result = attempt_service.submit(db, question_id, chosen["id"])
    assert result["is_correct"] is False

    old_correct = question_repo.get_correct_alternative(db, question_id)
    question_repo.update_alternative(db, old_correct["id"], is_correct=False)
    question_repo.update_alternative(db, chosen["id"], is_correct=True)

    assert attempt_repo.get(db, attempt_id)["is_correct"] == 0