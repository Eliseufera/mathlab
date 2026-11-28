"""Rotas de resposta e exibição do resultado (PRG)."""

from flask import Blueprint, redirect, render_template, request, url_for

from ..db import get_db
from ..repositories import attempt_repo, question_repo
from ..services import attempt_service, grading_service
from ..validators import parse_bounded_int

bp = Blueprint("attempts", __name__, url_prefix="/questions")


def _not_found():
    return (
        render_template(
            "error.html",
            code=404,
            message="Questão não encontrada.",
            back_url=url_for("questions.list_questions"),
            back_label="Voltar para as questões",
        ),
        404,
    )


def _answer_context(question, alternatives, error=None):
    return {
        "question": question,
        "alternatives": alternatives,
        "error": error,
    }


@bp.get("/<int:question_id>/answer")
def answer(question_id):
    db = get_db()
    question = question_repo.get(db, question_id)
    if question is None:
        return _not_found()
    alternatives = question_repo.list_alternatives(db, question_id)
    return render_template(
        "questions/answer.html",
        **_answer_context(question, alternatives),
    )


@bp.post("/<int:question_id>/answer")
def submit_answer(question_id):
    db = get_db()
    question = question_repo.get(db, question_id)
    if question is None:
        return _not_found()

    raw = (request.form.get("alternative_id") or "").strip()
    alternative_id = parse_bounded_int(raw, 1, 2**63 - 1)
    alternatives = question_repo.list_alternatives(db, question_id)
    if alternative_id is None:
        return (
            render_template(
                "questions/answer.html",
                **_answer_context(
                    question,
                    alternatives,
                    error="Selecione uma alternativa para responder.",
                ),
            ),
            400,
        )

    try:
        attempt_id, _result = attempt_service.submit(
            db, question_id, alternative_id
        )
    except grading_service.GradingNotFound:
        return _not_found()
    except grading_service.InvalidAlternative as exc:
        return (
            render_template(
                "questions/answer.html",
                **_answer_context(question, alternatives, error=str(exc)),
            ),
            400,
        )

    return redirect(
        url_for(
            "attempts.result",
            question_id=question_id,
            attempt=attempt_id,
        )
    )


@bp.get("/<int:question_id>/result")
def result(question_id):
    db = get_db()
    question = question_repo.get(db, question_id)
    attempt_id = request.args.get("attempt", type=int)
    if question is None or not attempt_id:
        return _not_found()

    attempt = attempt_repo.get(db, attempt_id)
    if attempt is None or attempt["question_id"] != question_id:
        return (
            render_template(
                "error.html",
                code=404,
                message="Resultado não encontrado.",
                back_url=url_for("questions.view", question_id=question_id),
                back_label="Voltar para a questão",
            ),
            404,
        )

    chosen = question_repo.get_alternative(db, attempt["alternative_id"])
    correct = question_repo.get_correct_alternative(db, question_id)
    if attempt["chosen_text_snapshot"] is not None:
        chosen = {"text": attempt["chosen_text_snapshot"]}
    if attempt["correct_text_snapshot"] is not None:
        correct = {"text": attempt["correct_text_snapshot"]}
    return render_template(
        "questions/result.html",
        question=question,
        attempt=attempt,
        chosen=chosen,
        correct=correct,
    )