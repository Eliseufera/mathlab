"""Repositório de assuntos (catálogo simples, somente leitura no MVP).

Decisão D-04: lista pré-definida, sem CRUD público. As funções não abrem
transação nem fazem commit — o limite transacional é do chamador (service/init).
"""

DEFAULT_SUBJECTS = (
    "Aritmética",
    "Álgebra",
    "Geometria",
    "Funções",
    "Trigonometria",
    "Probabilidade e Estatística",
)


def seed(db, names=DEFAULT_SUBJECTS):
    """Insere os assuntos padrão sem duplicar. Retorna quantos foram criados."""
    created = 0
    for name in names:
        cursor = db.execute(
            "INSERT OR IGNORE INTO subject (name) VALUES (?)",
            (name,),
        )
        created += cursor.rowcount
    return created


def list_all(db):
    """Retorna o catálogo ordenado por nome."""
    return db.execute("SELECT id, name FROM subject ORDER BY name").fetchall()


def get(db, subject_id):
    """Retorna o assunto pelo id, ou None."""
    return db.execute(
        "SELECT id, name FROM subject WHERE id = ?",
        (subject_id,),
    ).fetchone()


def get_by_name(db, name):
    """Retorna o assunto pelo nome exato, ou None."""
    return db.execute(
        "SELECT id, name FROM subject WHERE name = ?",
        (name,),
    ).fetchone()