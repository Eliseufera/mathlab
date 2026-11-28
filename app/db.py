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