"""Repositório de questões e alternativas (acesso a dados, sem regra de negócio).

SQL sempre parametrizado. Nenhuma função abre transação nem faz commit:
o limite transacional pertence ao chamador (init_db, service ou teste),
o que permite persistir questão + alternativas atomicamente (T020).
"""


# ---------------------------------------------------------------------------
# Questões
# ---------------------------------------------------------------------------

def create(db, statement, subject_id, difficulty, explanation=""):
    """Insere uma questão e devolve o id gerado."""
    cursor = db.execute(
        """
        INSERT INTO question (statement, explanation, subject_id, difficulty)
        VALUES (?, ?, ?, ?)
        """,
        (statement, explanation, subject_id, difficulty),
    )
    return cursor.lastrowid


def get(db, question_id):
    """Retorna a questão com o nome do assunto, ou None."""
    return db.execute(
        """
        SELECT q.id, q.statement, q.explanation, q.subject_id, q.difficulty,
               q.created_at, q.updated_at, s.name AS subject_name
        FROM question AS q
        JOIN subject AS s ON s.id = q.subject_id
        WHERE q.id = ?
        """,
        (question_id,),
    ).fetchone()


def _escape_like(value):
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _question_filters(subject_id=None, difficulty=None, search=None):
    clauses = []
    params = []
    if subject_id is not None:
        clauses.append("q.subject_id = ?")
        params.append(subject_id)
    if difficulty:
        clauses.append("q.difficulty = ?")
        params.append(difficulty)
    if search:
        pattern = f"%{_escape_like(search)}%"
        clauses.append(
            """(
                q.statement LIKE ? ESCAPE '\\'
                OR EXISTS (
                    SELECT 1 FROM alternative AS a
                    WHERE a.question_id = q.id
                      AND a.text LIKE ? ESCAPE '\\'
                )
            )"""
        )
        params.extend([pattern, pattern])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where, params


def list_all(
    db,
    subject_id=None,
    difficulty=None,
    search=None,
    sort="recent",
    limit=None,
    offset=0,
):
    """Lista questões filtradas, ordenadas e paginadas."""
    where, params = _question_filters(subject_id, difficulty, search)
    order_by = {
        "recent": "q.created_at DESC, q.id DESC",
        "oldest": "q.created_at ASC, q.id ASC",
        "difficulty": (
            "CASE q.difficulty WHEN 'Fácil' THEN 1 WHEN 'Médio' THEN 2 "
            "ELSE 3 END, q.created_at DESC, q.id DESC"
        ),
        "subject": "s.name COLLATE NOCASE, q.created_at DESC, q.id DESC",
    }.get(sort, "q.created_at DESC, q.id DESC")

    sql = f"""
        SELECT q.id, q.statement, q.explanation, q.subject_id, q.difficulty,
               q.created_at, q.updated_at, s.name AS subject_name
        FROM question AS q
        JOIN subject AS s ON s.id = q.subject_id
        {where}
        ORDER BY {order_by}
    """
    if limit is not None:
        sql += " LIMIT ? OFFSET ?"
        params.extend([limit, max(offset, 0)])
    return db.execute(sql, params).fetchall()


def count_filtered(db, subject_id=None, difficulty=None, search=None):
    """Quantidade de questões que correspondem aos filtros."""
    where, params = _question_filters(subject_id, difficulty, search)
    row = db.execute(
        f"""
        SELECT COUNT(*) AS total
        FROM question AS q
        JOIN subject AS s ON s.id = q.subject_id
        {where}
        """,
        params,
    ).fetchone()
    return row["total"]


def count(db):
    """Quantidade total de questões."""
    row = db.execute("SELECT COUNT(*) AS total FROM question").fetchone()
    return row["total"]


def update(db, question_id, statement, subject_id, difficulty, explanation=""):
    """Atualiza os campos editáveis. Retorna True se a questão existia."""
    cursor = db.execute(
        """
        UPDATE question
        SET statement = ?,
            explanation = ?,
            subject_id = ?,
            difficulty = ?,
            updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
        WHERE id = ?
        """,
        (statement, explanation, subject_id, difficulty, question_id),
    )
    return cursor.rowcount > 0


def delete(db, question_id):
    """Remove a questão. Retorna True se existia.

    As alternativas saem por CASCADE. Se houver tentativas, a FK RESTRICT
    interrompe a operação com sqlite3.IntegrityError.
    """
    cursor = db.execute("DELETE FROM question WHERE id = ?", (question_id,))
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Alternativas
# ---------------------------------------------------------------------------

def add_alternative(db, question_id, text, is_correct=False, position=None):
    """Insere uma alternativa; sem posição, usa o fim da lista."""
    if position is None:
        row = db.execute(
            """
            SELECT COALESCE(MAX(position), -1) + 1 AS next_position
            FROM alternative
            WHERE question_id = ?
            """,
            (question_id,),
        ).fetchone()
        position = row["next_position"]
    cursor = db.execute(
        """
        INSERT INTO alternative (question_id, text, is_correct, position)
        VALUES (?, ?, ?, ?)
        """,
        (question_id, text, 1 if is_correct else 0, position),
    )
    return cursor.lastrowid


def get_alternative(db, alternative_id):
    """Retorna a alternativa pelo id, ou None."""
    return db.execute(
        """
        SELECT id, question_id, text, is_correct, position
        FROM alternative
        WHERE id = ?
        """,
        (alternative_id,),
    ).fetchone()


def list_alternatives(db, question_id):
    """Lista as alternativas da questão na ordem de exibição."""
    return db.execute(
        """
        SELECT id, question_id, text, is_correct, position
        FROM alternative
        WHERE question_id = ?
        ORDER BY position, id
        """,
        (question_id,),
    ).fetchall()


def update_alternative(db, alternative_id, text=None, is_correct=None, position=None):
    """Atualiza somente os campos informados. Retorna True se existia."""
    fields = []
    values = []
    if text is not None:
        fields.append("text = ?")
        values.append(text)
    if is_correct is not None:
        fields.append("is_correct = ?")
        values.append(1 if is_correct else 0)
    if position is not None:
        fields.append("position = ?")
        values.append(position)
    if not fields:
        return False
    values.append(alternative_id)
    cursor = db.execute(
        f"UPDATE alternative SET {', '.join(fields)} WHERE id = ?",
        tuple(values),
    )
    return cursor.rowcount > 0


def delete_alternative(db, alternative_id):
    """Remove a alternativa. Retorna True se existia.

    Se a alternativa já foi escolhida em alguma tentativa, a FK RESTRICT
    interrompe a operação com sqlite3.IntegrityError (D-15).
    """
    cursor = db.execute(
        "DELETE FROM alternative WHERE id = ?",
        (alternative_id,),
    )
    return cursor.rowcount > 0


def count_alternatives(db, question_id):
    """Quantidade de alternativas da questão."""
    row = db.execute(
        "SELECT COUNT(*) AS total FROM alternative WHERE question_id = ?",
        (question_id,),
    ).fetchone()
    return row["total"]


def count_correct(db, question_id):
    """Quantidade de alternativas marcadas como corretas."""
    row = db.execute(
        """
        SELECT COUNT(*) AS total
        FROM alternative
        WHERE question_id = ? AND is_correct = 1
        """,
        (question_id,),
    ).fetchone()
    return row["total"]


def get_correct_alternative(db, question_id):
    """Retorna a alternativa correta da questão, ou None."""
    return db.execute(
        """
        SELECT id, question_id, text, is_correct, position
        FROM alternative
        WHERE question_id = ? AND is_correct = 1
        """,
        (question_id,),
    ).fetchone()