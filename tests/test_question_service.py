"""Services de questão: atomicidade, edição no lugar e exclusão (T020/T021)."""

import sqlite3

import pytest

from app.repositories import attempt_repo, question_repo, subject_repo
from app.services import question_service


def _data(subject_id, statement="Nova questão?", alternatives=None,
          difficulty="Médio"):
    if alternatives is None:
        alternatives = [("4", True), ("5", False), ("6", False)]
    return {
        "statement": statement,
        "subject_id": subject_id,
        "difficulty": difficulty,
        "alternatives": [
            {"text": text, "is_correct": correct}
            for text, correct in alternatives
        ],
    }


def test_create_persists_question_and_alternatives_atomically(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))

    question = question_repo.get(db, question_id)
    alternatives = question_repo.list_alternatives(db, question_id)
    assert question["statement"] == "Nova questão?"
    assert question["difficulty"] == "Médio"
    assert [alt["text"] for alt in alternatives] == ["4", "5", "6"]
    assert question_repo.count_correct(db, question_id) == 1


def test_create_rolls_back_when_question_is_invalid(db):
    before = question_repo.count(db)
    with pytest.raises(sqlite3.IntegrityError):
        question_service.create(db, _data(9999))
    assert question_repo.count(db) == before
    assert db.execute("SELECT COUNT(*) FROM alternative").fetchone()[0] == 0


def test_update_changes_fields_and_keeps_alternative_ids(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    other_subject = subject_repo.list_all(db)[1]["id"]
    question_id = question_service.create(db, _data(subject_id))
    original_ids = [alt["id"] for alt in question_repo.list_alternatives(db, question_id)]

    question_service.update(
        db,
        question_id,
        _data(
            other_subject,
            statement="Questão editada?",
            difficulty="Difícil",
            alternatives=[("10", False), ("12", True)],
        ),
    )

    question = question_repo.get(db, question_id)
    alternatives = question_repo.list_alternatives(db, question_id)
    assert question["statement"] == "Questão editada?"
    assert question["subject_id"] == other_subject
    assert question["difficulty"] == "Difícil"
    assert [alt["id"] for alt in alternatives] == original_ids[:2]
    assert alternatives[1]["is_correct"] == 1
    assert question_repo.count_alternatives(db, question_id) == 2


def test_update_rolls_back_when_data_is_invalid(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))
    before = question_repo.get(db, question_id)
    before_alts = [
        (alt["text"], alt["is_correct"])
        for alt in question_repo.list_alternatives(db, question_id)
    ]

    with pytest.raises(sqlite3.IntegrityError):
        question_service.update(
            db,
            question_id,
            _data(9999, statement="Não deve persistir?"),
        )

    after = question_repo.get(db, question_id)
    after_alts = [
        (alt["text"], alt["is_correct"])
        for alt in question_repo.list_alternatives(db, question_id)
    ]
    assert after["statement"] == before["statement"]
    assert after_alts == before_alts


def test_update_cannot_remove_answered_alternative(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))
    alternatives = question_repo.list_alternatives(db, question_id)
    attempt_repo.create(db, question_id, alternatives[2]["id"], False)

    with pytest.raises(question_service.QuestionInUse):
        question_service.update(
            db,
            question_id,
            _data(subject_id, alternatives=[("4", True), ("5", False)]),
        )

    assert question_repo.count_alternatives(db, question_id) == 3
    assert question_repo.get(db, question_id)["statement"] == "Nova questão?"


def test_update_can_add_alternatives(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))

    question_service.update(
        db,
        question_id,
        _data(
            subject_id,
            alternatives=[("4", True), ("5", False), ("6", False), ("7", False)],
        ),
    )

    assert question_repo.count_alternatives(db, question_id) == 4


def test_update_missing_question_raises(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    with pytest.raises(question_service.QuestionNotFound):
        question_service.update(db, 9999, _data(subject_id))


def test_delete_without_attempts_removes_question(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))

    question_service.delete(db, question_id)

    assert question_repo.get(db, question_id) is None
    assert question_repo.count_alternatives(db, question_id) == 0


def test_delete_with_attempts_is_blocked(db):
    subject_id = subject_repo.list_all(db)[0]["id"]
    question_id = question_service.create(db, _data(subject_id))
    alternative = question_repo.get_correct_alternative(db, question_id)
    attempt_repo.create(db, question_id, alternative["id"], True)

    with pytest.raises(question_service.QuestionInUse):
        question_service.delete(db, question_id)

    assert question_repo.get(db, question_id) is not None
    assert attempt_repo.count(db, question_id=question_id) == 1


def test_delete_missing_question_raises(db):
    with pytest.raises(question_service.QuestionNotFound):
        question_service.delete(db, 9999)