"""Valida o conteúdo de demonstração de cálculo."""

from app.db import get_db
from app.demo_data import CALCULUS_QUESTIONS, seed_calculus
from app.repositories import question_repo


def test_calculus_seed_is_idempotent(db):
    assert seed_calculus(db) == len(CALCULUS_QUESTIONS)
    assert seed_calculus(db) == 0
    assert question_repo.count_filtered(db) == len(CALCULUS_QUESTIONS)


def test_calculus_seed_has_valid_questions(db):
    seed_calculus(db)
    questions = question_repo.list_all(db, limit=100)
    assert len(questions) == len(CALCULUS_QUESTIONS)
    for question in questions:
        assert question["subject_name"] == "Cálculo"
        assert question["explanation"]
        alternatives = question_repo.list_alternatives(db, question["id"])
        assert len(alternatives) == 4
        assert sum(bool(item["is_correct"]) for item in alternatives) == 1


def test_calculus_seed_command(app):
    runner = app.test_cli_runner()
    first = runner.invoke(app.cli.commands["seed-demo"])
    second = runner.invoke(app.cli.commands["seed-demo"])
    assert first.exit_code == 0, first.output
    assert second.exit_code == 0, second.output
    assert "12 questão(ões)" in first.output
    assert "0 questão(ões)" in second.output
