"""Catálogo de assuntos: seed idempotente e leitura (D-04)."""

import unicodedata

DEFAULT_SUBJECTS = (
    "Aritmética",
    "Álgebra",
    "Cálculo",
    "Geometria",
    "Funções",
    "Trigonometria",
    "Probabilidade e Estatística",
)


def name_sort_key(name):
    """Ordena ignorando acentos e caixa (Álgebra antes de Geometria)."""
    decomposed = unicodedata.normalize("NFKD", name)
    return "".join(
        char for char in decomposed if not unicodedata.combining(char)
    ).lower()


def seed(db, names=DEFAULT_SUBJECTS):
    """Insere os assuntos que ainda não existem; devolve quantos criou."""
    created = 0
    for name in names:
        cursor = db.execute(
            "INSERT OR IGNORE INTO subject (name) VALUES (?)", (name,)
        )
        created += cursor.rowcount
    return created


def list_all(db):
    """Catálogo em ordem alfabética amigável a acentos."""
    rows = db.execute(
        "SELECT id, name FROM subject ORDER BY name"
    ).fetchall()
    return sorted(rows, key=lambda row: name_sort_key(row["name"]))


def get(db, subject_id):
    return db.execute(
        "SELECT id, name FROM subject WHERE id = ?", (subject_id,)
    ).fetchone()


def get_by_name(db, name):
    return db.execute(
        "SELECT id, name FROM subject WHERE name = ?", (name,)
    ).fetchone()