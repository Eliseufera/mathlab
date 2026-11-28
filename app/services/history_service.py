"""Agregação do histórico a partir das tentativas (RN-006, D-08)."""

from ..repositories import attempt_repo, subject_repo


def _filters(subject_id=None, difficulty=None, date_from=None, date_to=None):
    clauses = []
    params = []
    if subject_id is not None:
        clauses.append("q.subject_id = ?")
        params.append(subject_id)
    if difficulty is not None:
        clauses.append("q.difficulty = ?")
        params.append(difficulty)
    if date_from:
        clauses.append("date(a.created_at) >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("date(a.created_at) <= ?")
        params.append(date_to)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where, params


def _percent(correct, total):
    if not total:
        return 0.0
    return round(correct * 100 / total, 1)


def get_metrics(db, subject_id=None, difficulty=None, date_from=None, date_to=None):
    """Totais filtrados: tentativas, acertos, erros e percentual."""
    where, params = _filters(subject_id, difficulty, date_from, date_to)
    row = db.execute(
        f"""
        SELECT COUNT(*) AS total,
               COALESCE(SUM(a.is_correct), 0) AS correct
        FROM attempt AS a
        JOIN question AS q ON q.id = a.question_id
        {where}
        """,
        params,
    ).fetchone()
    total = row["total"]
    correct = row["correct"]
    return {
        "total": total,
        "correct": correct,
        "incorrect": total - correct,
        "percent": _percent(correct, total),
    }


def list_recent(
    db,
    subject_id=None,
    difficulty=None,
    date_from=None,
    date_to=None,
    limit=25,
):
    """Tentativas mais recentes com o contexto da questão (para a tela)."""
    where, params = _filters(subject_id, difficulty, date_from, date_to)
    sql = f"""
        SELECT a.id, a.question_id, a.is_correct, a.created_at,
               q.statement, q.difficulty,
               s.name AS subject_name,
               q.explanation,
               COALESCE(a.chosen_text_snapshot, alt.text) AS chosen_text,
               COALESCE(a.correct_text_snapshot, correct.text) AS correct_text
        FROM attempt AS a
        JOIN question  AS q   ON q.id = a.question_id
        JOIN subject   AS s   ON s.id = q.subject_id
        LEFT JOIN alternative AS alt ON alt.id = a.alternative_id
        LEFT JOIN alternative AS correct
               ON correct.question_id = q.id AND correct.is_correct = 1
        {where}
        ORDER BY a.created_at DESC, a.id DESC
    """
    if limit is not None:
        sql += " LIMIT ?"
        params.append(limit)
    return db.execute(sql, params).fetchall()


def list_wrong(
    db,
    subject_id=None,
    difficulty=None,
    date_from=None,
    date_to=None,
    limit=50,
):
    """Tentativas incorretas recentes para a revisão comentada."""
    where, params = _filters(subject_id, difficulty, date_from, date_to)
    wrong_clause = "a.is_correct = 0"
    where = f"{where} AND {wrong_clause}" if where else f"WHERE {wrong_clause}"
    return db.execute(
        f"""
        SELECT a.id, a.question_id, a.is_correct, a.created_at,
               q.statement, q.explanation, q.difficulty,
               s.name AS subject_name,
               COALESCE(a.chosen_text_snapshot, alt.text) AS chosen_text,
               COALESCE(a.correct_text_snapshot, correct.text) AS correct_text
        FROM attempt AS a
        JOIN question  AS q   ON q.id = a.question_id
        JOIN subject   AS s   ON s.id = q.subject_id
        LEFT JOIN alternative AS alt ON alt.id = a.alternative_id
        LEFT JOIN alternative AS correct
               ON correct.question_id = q.id AND correct.is_correct = 1
        {where}
        ORDER BY a.created_at DESC, a.id DESC
        LIMIT ?
        """,
        [*params, limit],
    ).fetchall()


def evolution(
    db,
    subject_id=None,
    difficulty=None,
    date_from=None,
    date_to=None,
    limit_days=14,
):
    """Evolução diária de acertos dentro do conjunto filtrado."""
    where, params = _filters(subject_id, difficulty, date_from, date_to)
    rows = db.execute(
        f"""
        SELECT date(a.created_at) AS day,
               COUNT(*) AS total,
               COALESCE(SUM(a.is_correct), 0) AS correct
        FROM attempt AS a
        JOIN question AS q ON q.id = a.question_id
        {where}
        GROUP BY day
        ORDER BY day DESC
        LIMIT ?
        """,
        [*params, limit_days],
    ).fetchall()
    return [
        {
            "day": row["day"],
            "total": row["total"],
            "correct": row["correct"],
            "percent": _percent(row["correct"], row["total"]),
        }
        for row in reversed(rows)
    ]


def by_subject(db, subject_id=None, difficulty=None, date_from=None, date_to=None):
    """Desempenho por assunto dentro do conjunto filtrado."""
    where, params = _filters(subject_id, difficulty, date_from, date_to)
    rows = db.execute(
        f"""
        SELECT s.id, s.name,
               COUNT(*) AS total,
               COALESCE(SUM(a.is_correct), 0) AS correct
        FROM attempt AS a
        JOIN question AS q ON q.id = a.question_id
        JOIN subject  AS s ON s.id = q.subject_id
        {where}
        GROUP BY s.id, s.name
        ORDER BY s.name
        """,
        params,
    ).fetchall()
    return sorted(
        (
            {
                "id": row["id"],
                "name": row["name"],
                "total": row["total"],
                "correct": row["correct"],
                "percent": _percent(row["correct"], row["total"]),
            }
            for row in rows
        ),
        key=lambda item: subject_repo.name_sort_key(item["name"]),
    )


def get_history(db, subject_id=None, difficulty=None, date_from=None, date_to=None):
    """Pacote completo usado pela rota de histórico."""
    metrics = get_metrics(db, subject_id, difficulty, date_from, date_to)
    return {
        "metrics": metrics,
        "recent": list_recent(db, subject_id, difficulty, date_from, date_to),
        "subjects": by_subject(db, subject_id, difficulty, date_from, date_to),
        "evolution": evolution(db, subject_id, difficulty, date_from, date_to),
    }


def overall_metrics(db):
    """Métricas globais (usadas na página inicial)."""
    summary = attempt_repo.summary_overall(db)
    return {
        **summary,
        "percent": _percent(summary["correct"], summary["total"]),
    }