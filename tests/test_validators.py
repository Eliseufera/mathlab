"""Validação de entrada no servidor (T019, CA-02/CA-04)."""

from werkzeug.datastructures import MultiDict

from app.validators import validate_question_form

SUBJECTS = [{"id": 1, "name": "Álgebra"}, {"id": 2, "name": "Geometria"}]
DIFFICULTIES = ("Fácil", "Médio", "Difícil")
LIMITS = dict(
    max_statement=2000,
    max_alternative=500,
    max_alternatives=6,
)


def _form(**overrides):
    data = {
        "statement": "Quanto é 2 + 2?",
        "subject_id": "1",
        "difficulty": "Fácil",
        "alternative_text": ["4", "5", ""],
        "correct_alternative": "0",
    }
    data.update(overrides)
    return MultiDict(data)


def _validate(data):
    return validate_question_form(data, SUBJECTS, DIFFICULTIES, **LIMITS)


def test_valid_form_returns_normalized_data():
    data, errors = _validate(_form())
    assert errors == {}
    assert data["statement"] == "Quanto é 2 + 2?"
    assert data["explanation"] == ""
    assert data["subject_id"] == 1
    assert data["difficulty"] == "Fácil"
    assert data["alternatives"] == [
        {"text": "4", "is_correct": True},
        {"text": "5", "is_correct": False},
    ]


def test_statement_is_required():
    _, errors = _validate(_form(statement="   "))
    assert "statement" in errors


def test_statement_length_is_limited():
    _, errors = _validate(_form(statement="x" * 2001))
    assert "statement" in errors


def test_subject_must_exist():
    _, errors = _validate(_form(subject_id="999"))
    assert "subject_id" in errors


def test_subject_must_be_numeric():
    _, errors = _validate(_form(subject_id="algebra"))
    assert "subject_id" in errors


def test_difficulty_must_be_in_closed_set():
    _, errors = _validate(_form(difficulty="Impossível"))
    assert "difficulty" in errors


def test_requires_at_least_two_filled_alternatives():
    _, errors = _validate(
        _form(alternative_text=["4", "", ""], correct_alternative="0")
    )
    assert "alternatives" in errors


def test_blank_rows_are_ignored():
    data, errors = _validate(
        _form(alternative_text=["4", "", "5", ""], correct_alternative="2")
    )
    assert errors == {}
    assert [alt["text"] for alt in data["alternatives"]] == ["4", "5"]
    assert data["alternatives"][1]["is_correct"] is True


def test_requires_correct_selection():
    _, errors = _validate(_form(correct_alternative=""))
    assert "correct_alternative" in errors


def test_correct_selection_must_point_to_filled_row():
    _, errors = _validate(
        _form(alternative_text=["4", "5", ""], correct_alternative="2")
    )
    assert "correct_alternative" in errors


def test_alternative_length_is_limited():
    _, errors = _validate(
        _form(alternative_text=["4", "x" * 501], correct_alternative="0")
    )
    assert "alternatives" in errors


def test_maximum_of_six_alternatives():
    _, errors = _validate(
        _form(
            alternative_text=["1", "2", "3", "4", "5", "6", "7"],
            correct_alternative="0",
        )
    )
    assert "alternatives" in errors


def test_explanation_is_optional_and_normalized():
    data, errors = _validate(_form(explanation="  Some da expressão.  "))
    assert errors == {}
    assert data["explanation"] == "Some da expressão."


def test_explanation_length_is_limited():
    _, errors = _validate(_form(explanation="x" * 2001))
    assert "explanation" in errors