"""Preferências locais simples, persistidas em SQLite."""


def get(db, key, default=None):
    row = db.execute(
        "SELECT value FROM app_setting WHERE key = ?",
        (key,),
    ).fetchone()
    return row["value"] if row is not None else default


def get_int(db, key, default=0):
    value = get(db, key)
    try:
        return int(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def set_value(db, key, value):
    db.execute(
        """
        INSERT INTO app_setting (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        (key, str(value)),
    )
