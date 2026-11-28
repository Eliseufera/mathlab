"""Regras de negócio de questões (sem conhecimento de HTTP).

Transações: cada operação de escrita roda dentro de ``with db`` para que
questão + alternativas sejam atômicas. Em falha, nada é persistido.
"""

import sqlite3

from ..repositories import attempt_repo, question_repo


class QuestionNotFound(Exception):
    """Questão inexistente (mapear para 404)."""


class QuestionInUse(Exception):
    """Operação bloqueada por tentativas existentes (mapear para 409)."""


def create(db, data):
    """Cria questão + alternativas atomicamente e devolve o id."""
    with db:
        question_id = question_repo.create(
            db,
            data["statement"],
            data["subject_id"],
            data["difficulty"],
            explanation=data.get("explanation", ""),
        )
        for position, alternative in enumerate(data["alternatives"]):
            question_repo.add_alternative(
                db,
                question_id,
                alternative["text"],
                is_correct=alternative["is_correct"],
                position=position,
            )
    return question_id


def update(db, question_id, data):
    """Edita questão + alternativas atomicamente, preservando ids (D-15).

    As alternativas são atualizadas no lugar, na ordem de exibição, para
    manter válidas as tentativas que as referenciam. Se a edição reduzir a
    lista e alguma alternativa removida já tiver sido respondida, a FK
    RESTRICT aborta tudo e a questão original permanece inalterada.
    """
    if question_repo.get(db, question_id) is None:
        raise QuestionNotFound(question_id)

    existing = question_repo.list_alternatives(db, question_id)
    submitted = data["alternatives"]

    try:
        with db:
            question_repo.update(
                db,
                question_id,
                data["statement"],
                data["subject_id"],
                data["difficulty"],
                explanation=data.get("explanation", ""),
            )
            # Zera o gabarito antes de aplicar o novo (índice único parcial).
            for alternative in existing:
                question_repo.update_alternative(
                    db, alternative["id"], is_correct=False
                )
            for position, alternative in enumerate(submitted):
                if position < len(existing):
                    question_repo.update_alternative(
                        db,
                        existing[position]["id"],
                        text=alternative["text"],
                        is_correct=alternative["is_correct"],
                        position=position,
                    )
                else:
                    question_repo.add_alternative(
                        db,
                        question_id,
                        alternative["text"],
                        is_correct=alternative["is_correct"],
                        position=position,
                    )
            for extra in existing[len(submitted):]:
                try:
                    question_repo.delete_alternative(db, extra["id"])
                except sqlite3.IntegrityError as exc:
                    raise QuestionInUse(
                        "Não é possível remover alternativas já respondidas "
                        "por tentativas."
                    ) from exc
    except sqlite3.IntegrityError:
        # Dados inconsistentes (ex.: assunto inexistente): nada é persistido.
        raise

    return question_id


def duplicate(db, question_id):
    """Cria uma cópia da questão e de suas alternativas."""
    question = question_repo.get(db, question_id)
    if question is None:
        raise QuestionNotFound(question_id)
    alternatives = question_repo.list_alternatives(db, question_id)
    return create(
        db,
        {
            "statement": question["statement"],
            "explanation": question["explanation"],
            "subject_id": question["subject_id"],
            "difficulty": question["difficulty"],
            "alternatives": [
                {"text": alt["text"], "is_correct": bool(alt["is_correct"])}
                for alt in alternatives
            ],
        },
    )


def delete(db, question_id):
    """Exclui questão sem tentativas; bloqueia quando há histórico (D-07)."""
    if question_repo.get(db, question_id) is None:
        raise QuestionNotFound(question_id)

    if attempt_repo.count(db, question_id=question_id) > 0:
        raise QuestionInUse(
            "Esta questão possui tentativas registradas e não pode ser excluída."
        )

    with db:
        question_repo.delete(db, question_id)