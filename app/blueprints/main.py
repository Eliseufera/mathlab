from flask import Blueprint, render_template

from ..db import get_db
from ..repositories import question_repo
from ..services import history_service

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    db = get_db()
    return render_template(
        "home.html",
        total_questions=question_repo.count(db),
        metrics=history_service.overall_metrics(db),
    )