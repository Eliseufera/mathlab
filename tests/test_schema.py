"""Restrições de integridade do schema (T012)."""

import sqlite3

import pytest

from app.db import get_db
from app.repositories import question_repo, subject_repo


@pytest.fixture
def db(app):
    with app.app_context():
        yield get_db()


def _subject_id(db):
    return subject_repo.list_all(db)[0]["id"]


def _make_question(db, statement="Quanto é 2 + 2?", difficulty="Fácil"):
    return question_repo.create(db, statement, _subject_id(db), difficulty)


def test_expected_tables_exist(db):
    names = {
        row["name"]
        for row in db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    }
    assert {"subject", "question", "alternative", "attempt"} <= names


def test_partial_unique_index_allows_only_one_correct(db):
    question_id = _make_question(db)
    question_repo.add_alternative(db, question_id, "4", is_correct=True)

    with pytest.raises(sqlite3.IntegrityError):
        question_repo.add_alternative(db, question_id, "5", is_correct=True)


def test_difficulty_check_rejects_unknown_value(db):
    with pytest.raises(sqlite3.IntegrityError):
        question_repo.create(db, "Questão", _subject_id(db), "Impossível")


def test_blank_statement_is_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        question_repo.create(db, "   ", _subject_id(db), "Fácil")


def test_blank_alternative_is_rejected(db):
    question_id = _make_question(db)
    with pytest.raises(sqlite3.IntegrityError):
        question_repo.add_alternative(db, question_id, " \n ")


def test_subject_name_is_unique(db):
    existing = subject_repo.list_all(db)[0]["name"]
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO subject (name) VALUES (?)", (existing,))


def test_deleting_question_cascades_alternatives(db):
    question_id = _make_question(db)
    question_repo.add_alternative(db, question_id, "4", is_correct=True)
    question_repo.add_alternative(db, question_id, "5")

    assert question_repo.delete(db, question_id) is True
    assert question_repo.count_alternatives(db, question_id) == 0


def test_deleting_question_with_attempt_is_restricted(db):
    question_id = _make_question(db)
    alternative_id = question_repo.add_alternative(
        db, question_id, "4", is_correct=True
    )
    db.execute(
        "INSERT INTO attempt (question_id, alternative_id, is_correct) VALUES (?, ?, 1)",
        (question_id, alternative_id),
    )

    with pytest.raises(sqlite3.IntegrityError):
        question_repo.delete(db, question_id)


def test_deleting_subject_in_use_is_restricted(db):
    _make_question(db)
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "DELETE FROM subject WHERE id = ?", (_subject_id(db),)
        )


def test_attempt_alternative_must_belong_to_same_question(db):
    first = _make_question(db, "Primeira")
    second = _make_question(db, "Segunda")
    alternative_of_first = question_repo.add_alternative(
        db, first, "4", is_correct=True
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO attempt (question_id, alternative_id, is_correct)
            VALUES (?, ?, 0)
            """,
            (second, alternative_of_first),
        )


def test_attempt_is_correct_check_rejects_other_values(db):
    question_id = _make_question(db)
    alternative_id = question_repo.add_alternative(
        db, question_id, "4", is_correct=True
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO attempt (question_id, alternative_id, is_correct)
            VALUES (?, ?, 2)
            """,
            (question_id, alternative_id),
        )


def test_timestamps_get_default_values(db):
    question_id = _make_question(db)
    row = question_repo.get(db, question_id)
    assert row["created_at"]
    assert row["updated_at"]