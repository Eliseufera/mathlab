"""Rotas de CRUD e listagem de questões (controllers finos)."""

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from ..db import get_db
from ..repositories import attempt_repo, question_repo, subject_repo
from ..services import question_service
from ..validators import parse_bounded_int, validate_question_form

bp = Blueprint("questions", __name__, url_prefix="/questions")


def _subjects(db):
    return subject_repo.list_all(db)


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


def _form_context(db, statement="", explanation="", subject_id="", difficulty="", rows=None,
                  correct_index=-1, errors=None):
    max_rows = current_app.config["MAX_ALTERNATIVES"]
    if rows is None:
        rows = [{"text": ""} for _ in range(max_rows)]
    return {
        "subjects": _subjects(db),
        "difficulties": current_app.config["DIFFICULTIES"],
        "max_alternatives": max_rows,
        "statement": statement,
        "explanation": explanation,
        "subject_id": str(subject_id or ""),
        "difficulty": difficulty,
        "rows": rows,
        "correct_index": correct_index,
        "errors": errors or {},
    }


def _context_from_submission(db, errors):
    texts = list(request.form.getlist("alternative_text")) or [""]
    while len(texts) < current_app.config["MAX_ALTERNATIVES"]:
        texts.append("")
    raw_correct = (request.form.get("correct_alternative") or "").strip()
    correct_index = parse_bounded_int(
        raw_correct, 0, current_app.config["MAX_ALTERNATIVES"] - 1
    )
    if correct_index is None:
        correct_index = -1
    return _form_context(
        db,
        statement=request.form.get("statement", ""),
        explanation=request.form.get("explanation", ""),
        subject_id=request.form.get("subject_id", ""),
        difficulty=request.form.get("difficulty", ""),
        rows=[{"text": text} for text in texts],
        correct_index=correct_index,
        errors=errors,
    )


def _validate(db):
    config = current_app.config
    return validate_question_form(
        request.form,
        _subjects(db),
        config["DIFFICULTIES"],
        config["MAX_STATEMENT_LENGTH"],
        config["MAX_ALTERNATIVE_LENGTH"],
        config["MAX_ALTERNATIVES"],
        max_explanation=config["MAX_EXPLANATION_LENGTH"],
    )


@bp.get("")
def list_questions():
    db = get_db()
    raw_subject = (request.args.get("subject") or "").strip()
    subject_id = parse_bounded_int(raw_subject, 1, 2**63 - 1)
    difficulty = (request.args.get("difficulty") or "").strip()
    if difficulty not in current_app.config["DIFFICULTIES"]:
        difficulty = ""
    search = (request.args.get("q") or "").strip()[:100]
    sort = (request.args.get("sort") or "recent").strip()
    if sort not in {"recent", "oldest", "difficulty", "subject"}:
        sort = "recent"

    per_page = current_app.config["QUESTIONS_PER_PAGE"]
    total = question_repo.count_filtered(db, subject_id, difficulty, search)
    pages = max(1, (total + per_page - 1) // per_page)
    page = max(request.args.get("page", 1, type=int), 1)
    page = min(page, pages)
    questions = question_repo.list_all(
        db,
        subject_id=subject_id,
        difficulty=difficulty or None,
        search=search or None,
        sort=sort,
        limit=per_page,
        offset=(page - 1) * per_page,
    )
    query_args = {
        key: value
        for key, value in {
            "subject": raw_subject,
            "difficulty": difficulty,
            "q": search,
            "sort": sort,
        }.items()
        if value and not (key == "sort" and value == "recent")
    }
    return render_template(
        "questions/list.html",
        questions=questions,
        subjects=_subjects(db),
        difficulties=current_app.config["DIFFICULTIES"],
        selected_subject=raw_subject,
        selected_difficulty=difficulty,
        search=search,
        sort=sort,
        total=total,
        page=page,
        pages=pages,
        query_args=query_args,
    )


@bp.get("/new")
def new_question():
    return render_template(
        "questions/form.html",
        mode="create",
        question=None,
        **_form_context(get_db()),
    )


@bp.post("")
def create_question():
    db = get_db()
    data, errors = _validate(db)
    if errors:
        return (
            render_template(
                "questions/form.html",
                mode="create",
                question=None,
                **_context_from_submission(db, errors),
            ),
            400,
        )

    question_id = question_service.create(db, data)
    flash("Questão cadastrada com sucesso.", "success")
    return redirect(url_for("questions.view", question_id=question_id))


@bp.get("/<int:question_id>")
def view(question_id):
    db = get_db()
    question = question_repo.get(db, question_id)
    if question is None:
        return _not_found()
    alternatives = question_repo.list_alternatives(db, question_id)
    correct = next((alt["id"] for alt in alternatives if alt["is_correct"]), None)
    return render_template(
        "questions/view.html",
        question=question,
        alternatives=alternatives,
        correct_id=correct,
        attempt_count=attempt_repo.count(db, question_id=question_id),
    )


@bp.get("/<int:question_id>/edit")
def edit_question(question_id):
    db = get_db()
    question = question_repo.get(db, question_id)
    if question is None:
        return _not_found()

    alternatives = question_repo.list_alternatives(db, question_id)
    rows = [{"text": alt["text"]} for alt in alternatives]
    correct_index = next(
        (index for index, alt in enumerate(alternatives) if alt["is_correct"]),
        -1,
    )
    rows.extend(
        {"text": ""}
        for _ in range(current_app.config["MAX_ALTERNATIVES"] - len(rows))
    )
    return render_template(
        "questions/form.html",
        mode="edit",
        question=question,
        **_form_context(
            db,
            statement=question["statement"],
            explanation=question["explanation"],
            subject_id=question["subject_id"],
            difficulty=question["difficulty"],
            rows=rows,
            correct_index=correct_index,
        ),
    )


@bp.post("/<int:question_id>")
def update_question(question_id):
    db = get_db()
    data, errors = _validate(db)
    question = question_repo.get(db, question_id)
    if question is None:
        return _not_found()
    if errors:
        return (
            render_template(
                "questions/form.html",
                mode="edit",
                question=question,
                **_context_from_submission(db, errors),
            ),
            400,
        )

    try:
        question_service.update(db, question_id, data)
    except question_service.QuestionNotFound:
        return _not_found()
    except question_service.QuestionInUse as exc:
        return (
            render_template(
                "error.html",
                code=409,
                message=str(exc),
                back_url=url_for("questions.edit_question", question_id=question_id),
                back_label="Voltar para a edição",
            ),
            409,
        )

    flash("Questão atualizada com sucesso.", "success")
    return redirect(url_for("questions.view", question_id=question_id))


@bp.post("/<int:question_id>/duplicate")
def duplicate_question(question_id):
    db = get_db()
    try:
        new_id = question_service.duplicate(db, question_id)
    except question_service.QuestionNotFound:
        return _not_found()
    flash("Cópia da questão criada.", "success")
    return redirect(url_for("questions.edit_question", question_id=new_id))


@bp.post("/<int:question_id>/delete")
def delete_question(question_id):
    db = get_db()
    try:
        question_service.delete(db, question_id)
    except question_service.QuestionNotFound:
        return _not_found()
    except question_service.QuestionInUse as exc:
        return (
            render_template(
                "error.html",
                code=409,
                message=str(exc),
                back_url=url_for("questions.view", question_id=question_id),
                back_label="Voltar para a questão",
            ),
            409,
        )

    flash("Questão excluída.", "success")
    return redirect(url_for("questions.list_questions"))