"""Acesso a usuários locais (sem regras de autenticação)."""


def create(db, username, password_hash):
    cursor = db.execute(
        """
        INSERT INTO app_user (username, password_hash)
        VALUES (?, ?)
        """,
        (username, password_hash),
    )
    return cursor.lastrowid


def get_by_id(db, user_id):
    return db.execute(
        """
        SELECT id, username, password_hash, created_at
        FROM app_user
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()


def get_by_username(db, username):
    return db.execute(
        """
        SELECT id, username, password_hash, created_at
        FROM app_user
        WHERE username = ?
        """,
        (username,),
    ).fetchone()


def count(db):
    return db.execute("SELECT COUNT(*) AS total FROM app_user").fetchone()["total"]
