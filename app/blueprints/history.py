"""Rota de histórico de desempenho com filtros."""

import re

from flask import Blueprint, current_app, render_template, request

from ..db import get_db
from ..repositories import subject_repo
from ..services import history_service

bp = Blueprint("history", __name__, url_prefix="/history")

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@bp.get("")
def index():
    db = get_db()
    raw_subject = (request.args.get("subject") or "").strip()
    subject_id = int(raw_subject) if raw_subject.isdigit() else None
    difficulty = (request.args.get("difficulty") or "").strip()
    if difficulty not in current_app.config["DIFFICULTIES"]:
        difficulty = ""
    date_from = (request.args.get("from") or "").strip()
    date_to = (request.args.get("to") or "").strip()
    if not _DATE.match(date_from):
        date_from = ""
    if not _DATE.match(date_to):
        date_to = ""

    history = history_service.get_history(
        db,
        subject_id=subject_id,
        difficulty=difficulty or None,
        date_from=date_from or None,
        date_to=date_to or None,
    )
    return render_template(
        "history/index.html",
        metrics=history["metrics"],
        recent=history["recent"],
        by_subject=history["subjects"],
        subjects=subject_repo.list_all(db),
        difficulties=current_app.config["DIFFICULTIES"],
        selected_subject=raw_subject,
        selected_difficulty=difficulty,
        date_from=date_from,
        date_to=date_to,
    )