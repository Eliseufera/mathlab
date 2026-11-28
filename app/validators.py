"""Validação de entrada no servidor (autoridade única — RNF-005).

As funções não dependem de Flask: recebem um mapeamento com ``.get`` e
``.getlist`` (o ``request.form`` satisfaz) e devolvem dados normalizados +
erros por campo. Nada é persistido aqui.
"""


def _text(value):
    return (value or "").strip()


def validate_question_form(form, subjects, difficulties, max_statement, max_alternative, max_alternatives):
    """Valida o formulário de questão/alternativas.

    Retorna ``(data, errors)``. ``data`` contém ``statement``, ``subject_id``,
    ``difficulty`` e ``alternatives`` (lista de ``{"text", "is_correct"}``).
    ``errors`` é vazio quando a entrada é válida.
    """
    errors = {}
    subject_ids = {row["id"] for row in subjects}

    statement = _text(form.get("statement"))
    if not statement:
        errors["statement"] = "Enunciado obrigatório."
    elif len(statement) > max_statement:
        errors["statement"] = (
            f"O enunciado deve ter no máximo {max_statement} caracteres."
        )

    subject_id = None
    raw_subject = _text(form.get("subject_id"))
    if not raw_subject:
        errors["subject_id"] = "Selecione um assunto."
    else:
        try:
            subject_id = int(raw_subject)
        except ValueError:
            errors["subject_id"] = "Assunto inválido."
        else:
            if subject_id not in subject_ids:
                errors["subject_id"] = "Assunto inválido."

    difficulty = _text(form.get("difficulty"))
    if difficulty not in difficulties:
        errors["difficulty"] = "Selecione uma dificuldade válida."

    raw_texts = list(form.getlist("alternative_text")) if hasattr(form, "getlist") else []
    rows = [(index, _text(text)) for index, text in enumerate(raw_texts)]
    filled = [(index, text) for index, text in rows if text]

    if len(filled) < 2:
        errors["alternatives"] = "Informe pelo menos 2 alternativas."
    elif len(filled) > max_alternatives:
        errors["alternatives"] = (
            f"Informe no máximo {max_alternatives} alternativas."
        )
    elif any(len(text) > max_alternative for _, text in filled):
        errors["alternatives"] = (
            f"Cada alternativa deve ter no máximo {max_alternative} caracteres."
        )

    correct_index = None
    raw_correct = _text(form.get("correct_alternative"))
    filled_indexes = {index for index, _ in filled}
    if not raw_correct:
        errors["correct_alternative"] = "Selecione a alternativa correta."
    else:
        try:
            correct_index = int(raw_correct)
        except ValueError:
            errors["correct_alternative"] = "Selecione a alternativa correta."
        else:
            if correct_index not in filled_indexes:
                errors["correct_alternative"] = "Selecione a alternativa correta."

    alternatives = [
        {
            "text": text,
            "is_correct": index == correct_index,
        }
        for index, text in filled
    ]

    data = {
        "statement": statement,
        "subject_id": subject_id,
        "difficulty": difficulty,
        "alternatives": alternatives,
    }
    return data, errors