"""Rotas de histórico, revisão de erros, metas e exportação CSV."""

import csv
import io
import re
from datetime import date

from flask import Blueprint, Response, current_app, flash, redirect, render_template, request, url_for

from ..db import get_db
from ..repositories import setting_repo, subject_repo
from ..services import history_service
from ..validators import parse_bounded_int

bp = Blueprint("history", __name__, url_prefix="/history")

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _valid_date(value):
    if not _DATE.match(value):
        return ""
    try:
        date.fromisoformat(value)
    except ValueError:
        return ""
    return value


def _filters():
    raw_subject = (request.args.get("subject") or "").strip()
    subject_id = parse_bounded_int(raw_subject, 1, 2**63 - 1)
    difficulty = (request.args.get("difficulty") or "").strip()
    if difficulty not in current_app.config["DIFFICULTIES"]:
        difficulty = ""
    return {
        "subject_id": subject_id,
        "difficulty": difficulty or None,
        "date_from": _valid_date((request.args.get("from") or "").strip()) or None,
        "date_to": _valid_date((request.args.get("to") or "").strip()) or None,
        "raw_subject": raw_subject,
        "raw_difficulty": difficulty,
        "raw_from": _valid_date((request.args.get("from") or "").strip()),
        "raw_to": _valid_date((request.args.get("to") or "").strip()),
    }


def _csv_safe(value):
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


@bp.get("")
def index():
    db = get_db()
    filters = _filters()
    kwargs = {
        key: filters[key]
        for key in ("subject_id", "difficulty", "date_from", "date_to")
    }
    history = history_service.get_history(db, **kwargs)
    goal = setting_repo.get_int(
        db, "goal_percentage", current_app.config["GOAL_PERCENTAGE"]
    )
    return render_template(
        "history/index.html",
        metrics=history["metrics"],
        recent=history["recent"],
        by_subject=history["subjects"],
        evolution=history["evolution"],
        goal=goal,
        goal_reached=bool(history["metrics"]["total"])
        and history["metrics"]["percent"] >= goal,
        subjects=subject_repo.list_all(db),
        difficulties=current_app.config["DIFFICULTIES"],
        selected_subject=filters["raw_subject"],
        selected_difficulty=filters["raw_difficulty"],
        date_from=filters["raw_from"],
        date_to=filters["raw_to"],
        filter_args={
            "subject": filters["raw_subject"],
            "difficulty": filters["raw_difficulty"],
            "from": filters["raw_from"],
            "to": filters["raw_to"],
        },
    )


@bp.post("/goal")
def update_goal():
    raw = (request.form.get("goal_percentage") or "").strip()
    try:
        goal = int(raw)
    except ValueError:
        goal = -1
    if not 0 <= goal <= 100:
        flash("Informe uma meta entre 0 e 100%.", "danger")
        return redirect(url_for("history.index"))

    db = get_db()
    with db:
        setting_repo.set_value(db, "goal_percentage", goal)
    flash(f"Meta de aproveitamento atualizada para {goal}%.", "success")
    return redirect(url_for("history.index"))


@bp.get("/errors")
def review_errors():
    db = get_db()
    filters = _filters()
    wrong = history_service.list_wrong(
        db,
        subject_id=filters["subject_id"],
        difficulty=filters["difficulty"],
        date_from=filters["date_from"],
        date_to=filters["date_to"],
    )
    return render_template("history/errors.html", attempts=wrong)


@bp.get("/export")
def export_csv():
    db = get_db()
    filters = _filters()
    rows = history_service.list_recent(
        db,
        subject_id=filters["subject_id"],
        difficulty=filters["difficulty"],
        date_from=filters["date_from"],
        date_to=filters["date_to"],
    )
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(
        [
            "Data", "Questão", "Assunto", "Dificuldade", "Sua resposta",
            "Resposta correta", "Resultado", "Comentário do gabarito",
        ]
    )
    for row in rows:
        writer.writerow(
            [
                _csv_safe(row["created_at"]),
                _csv_safe(row["statement"]),
                _csv_safe(row["subject_name"]),
                _csv_safe(row["difficulty"]),
                _csv_safe(row["chosen_text"]),
                _csv_safe(row["correct_text"]),
                "Acerto" if row["is_correct"] else "Erro",
                _csv_safe(row["explanation"]),
            ]
        )
    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="mathlab-historico.csv"'
        },
    )
