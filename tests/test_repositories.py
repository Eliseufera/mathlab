"""Comportamento dos repositórios (T014–T018)."""

import sqlite3

import pytest

from app.db import get_db
from app.repositories import attempt_repo, question_repo, subject_repo


@pytest.fixture
def db(app):
    with app.app_context():
        yield get_db()


def _subject_id(db, name=None):
    subjects = subject_repo.list_all(db)
    if name is None:
        return subjects[0]["id"]
    return next(s["id"] for s in subjects if s["name"] == name)


def _question(db, statement="Quanto é 2 + 2?", difficulty="Fácil"):
    return question_repo.create(db, statement, _subject_id(db), difficulty)


# ---------------------------------------------------------------------------
# Assuntos
# ---------------------------------------------------------------------------

def test_seed_is_idempotent(db):
    total = len(subject_repo.list_all(db))
    assert total == len(subject_repo.DEFAULT_SUBJECTS)
    assert subject_repo.seed(db) == 0
    assert len(subject_repo.list_all(db)) == total


def test_seed_repopulates_an_empty_catalog(db):
    db.execute("DELETE FROM subject")
    assert subject_repo.seed(db) == len(subject_repo.DEFAULT_SUBJECTS)
    assert len(subject_repo.list_all(db)) == len(subject_repo.DEFAULT_SUBJECTS)


def test_subject_lookup_by_id_and_name(db):
    subjects = subject_repo.list_all(db)
    first = subjects[0]

    by_id = subject_repo.get(db, first["id"])
    by_name = subject_repo.get_by_name(db, first["name"])

    assert by_id["name"] == first["name"]
    assert by_name["id"] == first["id"]
    assert subject_repo.get(db, 9999) is None
    assert subject_repo.get_by_name(db, "Inexistente") is None


def test_subjects_are_listed_alphabetically(db):
    names = [row["name"] for row in subject_repo.list_all(db)]
    expected = [
        "Álgebra",
        "Aritmética",
        "Cálculo",
        "Funções",
        "Geometria",
        "Probabilidade e Estatística",
        "Trigonometria",
    ]
    assert names == expected


# ---------------------------------------------------------------------------
# Questões
# ---------------------------------------------------------------------------

def test_question_create_and_get(db):
    question_id = _question(db)
    row = question_repo.get(db, question_id)

    assert row["statement"] == "Quanto é 2 + 2?"
    assert row["difficulty"] == "Fácil"
    assert row["subject_name"] == subject_repo.get(db, row["subject_id"])["name"]
    assert question_repo.get(db, 9999) is None


def test_question_list_filters_by_subject_and_difficulty(db):
    algebra = _subject_id(db, "Álgebra")
    geometry = _subject_id(db, "Geometria")
    first = question_repo.create(db, "Questão de álgebra", algebra, "Difícil")
    second = question_repo.create(db, "Questão de geometria", geometry, "Fácil")

    assert {row["id"] for row in question_repo.list_all(db)} >= {first, second}
    assert [row["id"] for row in question_repo.list_all(db, subject_id=algebra)] == [
        first
    ]
    assert [
        row["id"] for row in question_repo.list_all(db, difficulty="Fácil")
    ] == [second]
    assert question_repo.list_all(db, subject_id=algebra, difficulty="Fácil") == []


def test_question_list_is_newest_first(db):
    older = _question(db, "Primeira")
    newer = _question(db, "Segunda")
    rows = question_repo.list_all(db)
    assert rows[0]["id"] == newer
    assert older in {row["id"] for row in rows}


def test_question_update(db):
    question_id = _question(db)
    algebra = _subject_id(db, "Álgebra")

    updated = question_repo.update(
        db, question_id, "Quanto é 3 + 3?", algebra, "Médio"
    )

    assert updated is True
    row = question_repo.get(db, question_id)
    assert row["statement"] == "Quanto é 3 + 3?"
    assert row["subject_id"] == algebra
    assert row["difficulty"] == "Médio"
    assert question_repo.update(db, 9999, "x", algebra, "Médio") is False


def test_question_delete(db):
    question_id = _question(db)
    assert question_repo.delete(db, question_id) is True
    assert question_repo.get(db, question_id) is None
    assert question_repo.delete(db, question_id) is False


# ---------------------------------------------------------------------------
# Alternativas
# ---------------------------------------------------------------------------

def test_alternatives_get_sequential_positions(db):
    question_id = _question(db)
    first = question_repo.add_alternative(db, question_id, "4", is_correct=True)
    second = question_repo.add_alternative(db, question_id, "5")
    third = question_repo.add_alternative(db, question_id, "3")

    rows = question_repo.list_alternatives(db, question_id)
    assert [row["id"] for row in rows] == [first, second, third]
    assert [row["position"] for row in rows] == [0, 1, 2]
    assert question_repo.get_alternative(db, third)["position"] == 2


def test_alternative_update_is_partial(db):
    question_id = _question(db)
    alternative_id = question_repo.add_alternative(
        db, question_id, "4", is_correct=True
    )

    assert question_repo.update_alternative(db, alternative_id, text="2 + 2 = 4")
    row = question_repo.get_alternative(db, alternative_id)
    assert row["text"] == "2 + 2 = 4"
    assert row["is_correct"] == 1
    assert question_repo.update_alternative(db, alternative_id) is False
    assert question_repo.update_alternative(db, 9999, text="x") is False


def test_alternative_counts_and_correct_lookup(db):
    question_id = _question(db)
    answer = question_repo.add_alternative(db, question_id, "4", is_correct=True)
    question_repo.add_alternative(db, question_id, "5")

    assert question_repo.count_alternatives(db, question_id) == 2
    assert question_repo.count_correct(db, question_id) == 1
    assert question_repo.get_correct_alternative(db, question_id)["id"] == answer
    assert question_repo.count_correct(db, 9999) == 0
    assert question_repo.get_correct_alternative(db, 9999) is None


def test_moving_correct_requires_clearing_the_previous_one(db):
    question_id = _question(db)
    first = question_repo.add_alternative(db, question_id, "4", is_correct=True)
    second = question_repo.add_alternative(db, question_id, "5")

    with pytest.raises(sqlite3.IntegrityError):
        question_repo.update_alternative(db, second, is_correct=True)

    question_repo.update_alternative(db, first, is_correct=False)
    assert question_repo.update_alternative(db, second, is_correct=True)
    assert question_repo.count_correct(db, question_id) == 1
    assert question_repo.get_correct_alternative(db, question_id)["id"] == second


def test_delete_alternative(db):
    question_id = _question(db)
    alternative_id = question_repo.add_alternative(db, question_id, "4")
    assert question_repo.delete_alternative(db, alternative_id) is True
    assert question_repo.get_alternative(db, alternative_id) is None
    assert question_repo.delete_alternative(db, alternative_id) is False


# ---------------------------------------------------------------------------
# Tentativas
# ---------------------------------------------------------------------------

def _answered_question(db, choose_correct=True):
    question_id = _question(db)
    correct = question_repo.add_alternative(db, question_id, "4", is_correct=True)
    wrong = question_repo.add_alternative(db, question_id, "5")
    chosen = correct if choose_correct else wrong
    attempt_id = attempt_repo.create(db, question_id, chosen, choose_correct)
    return question_id, chosen, attempt_id


def test_attempt_create_and_get(db):
    question_id, chosen, attempt_id = _answered_question(db)
    row = attempt_repo.get(db, attempt_id)

    assert row["question_id"] == question_id
    assert row["alternative_id"] == chosen
    assert row["is_correct"] == 1
    assert row["created_at"]
    assert attempt_repo.get(db, 9999) is None


def test_attempt_filters_and_counts(db):
    first, _, _ = _answered_question(db, choose_correct=True)
    second, _, _ = _answered_question(db, choose_correct=False)

    assert len(attempt_repo.list_all(db)) == 2
    assert [row["question_id"] for row in attempt_repo.list_all(db, first)] == [first]
    assert [row["question_id"] for row in attempt_repo.list_by_question(db, second)] == [
        second
    ]
    assert len(attempt_repo.list_all(db, is_correct=True)) == 1
    assert len(attempt_repo.list_all(db, is_correct=False)) == 1
    assert attempt_repo.count(db) == 2
    assert attempt_repo.count(db, first) == 1
    assert attempt_repo.count(db, is_correct=True) == 1


def test_attempt_summaries(db):
    first, _, _ = _answered_question(db, choose_correct=True)
    attempt_repo.create(
        db,
        first,
        question_repo.add_alternative(db, first, "5"),
        False,
    )

    assert attempt_repo.summary_by_question(db, first) == {
        "total": 2,
        "correct": 1,
        "incorrect": 1,
    }
    assert attempt_repo.summary_by_question(db, 9999) == {
        "total": 0,
        "correct": 0,
        "incorrect": 0,
    }
    assert attempt_repo.summary_overall(db) == {
        "total": 2,
        "correct": 1,
        "incorrect": 1,
    }


def test_attempt_keeps_snapshot_after_answer_key_changes(db):
    question_id, chosen, attempt_id = _answered_question(db, choose_correct=True)
    new_correct = question_repo.add_alternative(db, question_id, "6")

    question_repo.update_alternative(db, chosen, is_correct=False)
    question_repo.update_alternative(db, new_correct, is_correct=True)

    assert attempt_repo.get(db, attempt_id)["is_correct"] == 1
    assert question_repo.get_correct_alternative(db, question_id)["id"] == new_correct


def test_attempted_alternative_cannot_be_deleted(db):
    _, chosen, _ = _answered_question(db)
    with pytest.raises(sqlite3.IntegrityError):
        question_repo.delete_alternative(db, chosen)


def test_attempt_repository_is_append_only(db):
    assert not hasattr(attempt_repo, "update")
    assert not hasattr(attempt_repo, "delete")