"""Repositório de tentativas (append-only, sem edição nem exclusão).

`is_correct` é gravado como snapshot no momento da resposta (D-14): mudanças
posteriores no gabarito não reescrevem o histórico. Nenhuma função faz commit;
o limite transacional pertence ao chamador.
"""


def create(
    db, question_id, alternative_id, is_correct,
    chosen_text=None, correct_text=None,
):
    """Registra uma tentativa e devolve o id gerado.

    Os textos são snapshots opcionais para que edições posteriores no gabarito
    não alterem a forma como a tentativa é exibida no histórico.
    """
    cursor = db.execute(
        """
        INSERT INTO attempt (
            question_id, alternative_id, is_correct,
            chosen_text_snapshot, correct_text_snapshot
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            question_id,
            alternative_id,
            1 if is_correct else 0,
            chosen_text,
            correct_text,
        ),
    )
    return cursor.lastrowid


def get(db, attempt_id):
    """Retorna a tentativa, ou None."""
    return db.execute(
        """
        SELECT id, question_id, alternative_id, is_correct, created_at,
               chosen_text_snapshot, correct_text_snapshot
        FROM attempt
        WHERE id = ?
        """,
        (attempt_id,),
    ).fetchone()


def list_all(db, question_id=None, is_correct=None, alternative_id=None):
    """Lista tentativas (mais recentes primeiro), com filtros opcionais."""
    return db.execute(
        """
        SELECT id, question_id, alternative_id, is_correct, created_at
        FROM attempt
        WHERE (? IS NULL OR question_id = ?)
          AND (? IS NULL OR is_correct = ?)
          AND (? IS NULL OR alternative_id = ?)
        ORDER BY created_at DESC, id DESC
        """,
        (
            question_id,
            question_id,
            None if is_correct is None else (1 if is_correct else 0),
            None if is_correct is None else (1 if is_correct else 0),
            alternative_id,
            alternative_id,
        ),
    ).fetchall()


def list_by_question(db, question_id):
    """Tentativas de uma questão, da mais recente para a mais antiga."""
    return db.execute(
        """
        SELECT id, question_id, alternative_id, is_correct, created_at
        FROM attempt
        WHERE question_id = ?
        ORDER BY created_at DESC, id DESC
        """,
        (question_id,),
    ).fetchall()


def count(db, question_id=None, is_correct=None):
    """Conta tentativas, opcionalmente por questão e/ou resultado."""
    row = db.execute(
        """
        SELECT COUNT(*) AS total
        FROM attempt
        WHERE (? IS NULL OR question_id = ?)
          AND (? IS NULL OR is_correct = ?)
        """,
        (
            question_id,
            question_id,
            None if is_correct is None else (1 if is_correct else 0),
            None if is_correct is None else (1 if is_correct else 0),
        ),
    ).fetchone()
    return row["total"]


def summary_by_question(db, question_id):
    """Totais de acertos/erros da questão (para histórico e métricas)."""
    row = db.execute(
        """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(is_correct), 0) AS correct
        FROM attempt
        WHERE question_id = ?
        """,
        (question_id,),
    ).fetchone()
    total = row["total"]
    correct = row["correct"]
    return {
        "total": total,
        "correct": correct,
        "incorrect": total - correct,
    }


def summary_overall(db):
    """Totais globais de tentativas, acertos e erros."""
    row = db.execute(
        """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(is_correct), 0) AS correct
        FROM attempt
        """
    ).fetchone()
    total = row["total"]
    correct = row["correct"]
    return {
        "total": total,
        "correct": correct,
        "incorrect": total - correct,
    }