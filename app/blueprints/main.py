from flask import Blueprint, current_app, render_template

from ..db import get_db
from ..repositories import question_repo, setting_repo
from ..services import history_service

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    db = get_db()
    metrics = history_service.overall_metrics(db)
    goal = setting_repo.get_int(
        db, "goal_percentage", current_app.config["GOAL_PERCENTAGE"]
    )
    return render_template(
        "home.html",
        total_questions=question_repo.count(db),
        metrics=metrics,
        goal=goal,
        goal_reached=bool(metrics["total"]) and metrics["percent"] >= goal,
        recent=history_service.list_recent(db, limit=5),
    )