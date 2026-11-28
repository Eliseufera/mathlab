"""Conteúdo de demonstração para apresentar o MathLab em aula.

O seed é idempotente: uma questão só é criada quando o enunciado ainda não
existe no banco. Nenhuma tentativa ou dados existente é alterado.
"""

import click
from flask.cli import with_appcontext

from .db import get_db
from .repositories import subject_repo
from .services import question_service


CALCULUS_QUESTIONS = (
    {
        "statement": "Calcule lim(x→0) (3x + 2).",
        "difficulty": "Fácil",
        "explanation": (
            "A função 3x + 2 é contínua em x = 0. Portanto, basta substituir: "
            "3·0 + 2 = 2."
        ),
        "alternatives": (
            ("0", False),
            ("2", True),
            ("3", False),
            ("5", False),
        ),
    },
    {
        "statement": "Calcule lim(x→0) (sen x)/x.",
        "difficulty": "Médio",
        "explanation": (
            "É um limite trigonométrico fundamental. Para x em radianos, "
            "lim(x→0) sen(x)/x = 1."
        ),
        "alternatives": (
            ("0", False),
            ("1", True),
            ("∞", False),
            ("O limite não existe", False),
        ),
    },
    {
        "statement": "Calcule lim(x→0) (1 - cos x)/x².",
        "difficulty": "Difícil",
        "explanation": (
            "Usando 1 - cos x = 2 sen²(x/2), reescrevemos o limite como "
            "(1/2)·[sen(x/2)/(x/2)]². O limite do colchete é 1, logo o resultado é 1/2."
        ),
        "alternatives": (
            ("0", False),
            ("1/2", True),
            ("1", False),
            ("2", False),
        ),
    },
    {
        "statement": "Qual é a derivada de f(x) = x³?",
        "difficulty": "Fácil",
        "explanation": "Pela regra da potência, d/dx (xⁿ) = n·xⁿ⁻¹. Assim, f'(x) = 3x².",
        "alternatives": (
            ("x²", False),
            ("3x²", True),
            ("3x", False),
            ("x⁴/4", False),
        ),
    },
    {
        "statement": "Qual é a derivada de f(x) = sen(2x)?",
        "difficulty": "Médio",
        "explanation": "Pela regra da cadeia, a derivada de sen(u) é cos(u)·u'. Como u = 2x, temos 2 cos(2x).",
        "alternatives": (
            ("cos(2x)", False),
            ("2 cos(2x)", True),
            ("-2 sen(2x)", False),
            ("sen(2x)/2", False),
        ),
    },
    {
        "statement": "Se f(x) = x²·sen x, qual é f'(x)?",
        "difficulty": "Difícil",
        "explanation": "Pela regra do produto: (x²)'·sen x + x²·(sen x)' = 2x sen x + x² cos x.",
        "alternatives": (
            ("x² cos x", False),
            ("2x cos x", False),
            ("2x sen x + x² cos x", True),
            ("2x sen x - x² cos x", False),
        ),
    },
    {
        "statement": "Calcule ∫ 2x dx.",
        "difficulty": "Fácil",
        "explanation": "A integral de 2x é x². Como a integral é indefinida, adicionamos a constante C.",
        "alternatives": (
            ("2x² + C", False),
            ("x² + C", True),
            ("2 + C", False),
            ("x³/3 + C", False),
        ),
    },
    {
        "statement": "Calcule ∫ cos(3x) dx.",
        "difficulty": "Médio",
        "explanation": "Usando a substituição u = 3x, du = 3 dx. O resultado é (1/3)·sen(3x) + C.",
        "alternatives": (
            ("3 sen(3x) + C", False),
            ("(1/3) sen(3x) + C", True),
            ("-(1/3) sen(3x) + C", False),
            ("-3 sen(3x) + C", False),
        ),
    },
    {
        "statement": "Calcule ∫ x·eˣ dx.",
        "difficulty": "Difícil",
        "explanation": "Por integração por partes, com u = x e dv = eˣ dx, obtemos x·eˣ - ∫ eˣ dx = (x - 1)eˣ + C.",
        "alternatives": (
            ("x·eˣ + C", False),
            ("(x + 1)eˣ + C", False),
            ("(x - 1)eˣ + C", True),
            ("eˣ + C", False),
        ),
    },
    {
        "statement": "A reta tangente a f(x) = x² em x = 1 tem coeficiente angular igual a:",
        "difficulty": "Fácil",
        "explanation": "O coeficiente angular da tangente é f'(1). Como f'(x) = 2x, temos f'(1) = 2.",
        "alternatives": (
            ("1", False),
            ("2", True),
            ("3", False),
            ("x", False),
        ),
    },
    {
        "statement": "Em quais intervalos f(x) = x³ - 3x é crescente?",
        "difficulty": "Médio",
        "explanation": "Temos f'(x) = 3x² - 3. A função cresce quando f'(x) > 0, ou seja, x < -1 ou x > 1.",
        "alternatives": (
            ("(-∞, -1) ∪ (1, ∞)", True),
            ("(-1, 1)", False),
            ("(0, ∞)", False),
            ("(-∞, 0)", False),
        ),
    },
    {
        "statement": "Calcule ∫₀¹ 2x dx.",
        "difficulty": "Difícil",
        "explanation": "Uma primitiva de 2x é x². Pelo Teorema Fundamental do Cálculo: [x²]₀¹ = 1² - 0² = 1.",
        "alternatives": (
            ("0", False),
            ("1/2", False),
            ("1", True),
            ("2", False),
        ),
    },
)


def seed_calculus(db):
    """Insere as questões de cálculo ausentes e devolve quantas foram criadas."""
    subject = subject_repo.get_by_name(db, "Cálculo")
    if subject is None:
        subject_repo.seed(db, ("Cálculo",))
        subject = subject_repo.get_by_name(db, "Cálculo")

    created = 0
    for item in CALCULUS_QUESTIONS:
        exists = db.execute(
            "SELECT 1 FROM question WHERE statement = ?",
            (item["statement"],),
        ).fetchone()
        if exists:
            continue
        question_service.create(
            db,
            {
                "statement": item["statement"],
                "subject_id": subject["id"],
                "difficulty": item["difficulty"],
                "explanation": item["explanation"],
                "alternatives": [
                    {"text": text, "is_correct": correct}
                    for text, correct in item["alternatives"]
                ],
            },
        )
        created += 1
    return created


@click.command("seed-demo")
@with_appcontext
def seed_demo_command():
    """Adiciona questões de cálculo ao banco sem duplicar enunciados."""
    created = seed_calculus(get_db())
    click.echo(f"{created} questão(ões) de cálculo adicionada(s).")
