"""Migração idempotente de bancos anteriores à ampliação de escopo."""

import sqlite3

from app import create_app
from app.db import get_db
from app.services import attempt_service, question_service


def test_existing_database_is_migrated_without_losing_data(tmp_path):
    path = tmp_path / "legacy.sqlite"
    config = {
        "TESTING": True,
        "SECRET_KEY": "migration-test",
        "DATABASE": str(path),
        "AUTH_REQUIRED": False,
    }
    app = create_app(config)
    with app.app_context():
        db = get_db()
        question_id = question_service.create(
            db,
            {
                "statement": "Questão antiga?",
                "subject_id": 1,
                "difficulty": "Fácil",
                "alternatives": [
                    {"text": "2", "is_correct": True},
                    {"text": "3", "is_correct": False},
                ],
            },
        )
        attempt_service.submit(db, question_id, 1)

    # Simula o schema anterior: sem comentário, usuários ou preferências.
    with sqlite3.connect(path) as raw:
        raw.execute("ALTER TABLE question DROP COLUMN explanation")
        raw.execute("ALTER TABLE attempt DROP COLUMN chosen_text_snapshot")
        raw.execute("ALTER TABLE attempt DROP COLUMN correct_text_snapshot")
        raw.execute("DROP TABLE app_setting")
        raw.execute("DROP TABLE app_user")

    migrated = create_app(config)
    with migrated.app_context():
        db = get_db()
        columns = {row["name"] for row in db.execute("PRAGMA table_info(question)")}
        attempt_columns = {
            row["name"] for row in db.execute("PRAGMA table_info(attempt)")
        }
        assert "explanation" in columns
        assert "chosen_text_snapshot" in attempt_columns
        assert "correct_text_snapshot" in attempt_columns
        assert db.execute("SELECT COUNT(*) FROM question").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM attempt").fetchone()[0] == 1
        assert db.execute("SELECT statement FROM question").fetchone()[0] == "Questão antiga?"
        assert db.execute(
            "SELECT value FROM app_setting WHERE key = 'goal_percentage'"
        ).fetchone()[0] == "70"
        assert db.execute("SELECT COUNT(*) FROM app_user").fetchone()[0] == 0

    # Reaplicar a inicialização não duplica dados nem preferências.
    create_app(config)
