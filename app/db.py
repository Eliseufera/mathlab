import sqlite3

import click
from flask import current_app, g

from .repositories import subject_repo


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _add_column_if_missing(db, table, column, definition):
    """Adiciona uma coluna de forma idempotente, tolerando corrida de init."""
    columns = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
    if column in columns:
        return
    try:
        db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    except sqlite3.OperationalError as exc:
        # Outra inicialização pode ter vencido a corrida entre o PRAGMA e o
        # ALTER. Nesse caso a coluna já existe e a migração pode continuar.
        if "duplicate column name" not in str(exc).lower():
            raise


def _migrate_schema(db):
    """Aplica migrações idempotentes necessárias a bancos já existentes.

    ``CREATE TABLE IF NOT EXISTS`` não adiciona colunas novas. Por isso as
    colunas novas são verificadas antes do ``ALTER TABLE``. A migração
    preserva questões, alternativas e tentativas já gravadas.
    """
    _add_column_if_missing(db, "question", "explanation", "TEXT")
    _add_column_if_missing(db, "attempt", "chosen_text_snapshot", "TEXT")
    _add_column_if_missing(db, "attempt", "correct_text_snapshot", "TEXT")
    db.execute(
        """
        INSERT OR IGNORE INTO app_setting (key, value)
        VALUES ('goal_percentage', '70')
        """
    )


def init_db():
    """Cria o schema e garante o catálogo de assuntos (idempotente).

    DDL vem de ``app/schema.sql`` (D-17); o seed usa ``INSERT OR IGNORE``,
    portanto reexecutar não duplica assuntos. A transação é única: schema e
    seed entram juntos ou não entram.
    """
    db = get_db()
    with current_app.open_resource(
        "schema.sql", mode="r", encoding="utf-8"
    ) as schema_file:
        db.executescript(schema_file.read())
    _migrate_schema(db)
    subject_repo.seed(db)
    db.commit()


def ensure_db():
    """Inicializa o banco na primeira execução, sem sobrescrever dados.

    Chamado pelo app factory dentro do contexto de aplicação. Como o DDL
    usa ``IF NOT EXISTS`` e o seed é idempotente, é seguro repetir.
    """
    init_db()


@click.command("init-db")
def init_db_command():
    """Cria as tabelas e popula o catálogo de assuntos."""
    init_db()
    click.echo("Banco inicializado.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)