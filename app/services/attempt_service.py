"""Registro de tentativas na mesma transação da correção (RF-008, D-14)."""

from ..repositories import attempt_repo

from . import grading_service


def submit(db, question_id, alternative_id):
    """Corrige e registra exatamente uma tentativa; devolve ``(id, resultado)``.

    Se o registro falhar, a transação é desfeita: nunca existe correção
    sem tentativa nem tentativa sem correção.
    """
    result = grading_service.grade(db, question_id, alternative_id)

    with db:
        attempt_id = attempt_repo.create(
            db,
            question_id,
            alternative_id,
            result["is_correct"],
            chosen_text=result["chosen"]["text"],
            correct_text=result["correct"]["text"],
        )

    return attempt_id, result