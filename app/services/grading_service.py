"""Correção automática binária (RN-003), sem conhecimento de HTTP."""

from ..repositories import question_repo


class GradingNotFound(Exception):
    """Questão inexistente (mapear para 404)."""


class InvalidAlternative(Exception):
    """Alternativa vazia, de outra questão, ou gabarito inconsistente (400)."""


def grade(db, question_id, alternative_id):
    """Compara a escolha com o gabarito e devolve o resultado.

    Retorna ``{"is_correct": bool, "chosen": row, "correct": row}``.
    """
    question = question_repo.get(db, question_id)
    if question is None:
        raise GradingNotFound(question_id)

    chosen = question_repo.get_alternative(db, alternative_id)
    if chosen is None or chosen["question_id"] != question_id:
        raise InvalidAlternative("A alternativa não pertence a esta questão.")

    correct = question_repo.get_correct_alternative(db, question_id)
    if correct is None:
        raise InvalidAlternative("A questão não possui alternativa correta.")

    return {
        "is_correct": chosen["id"] == correct["id"],
        "chosen": chosen,
        "correct": correct,
    }