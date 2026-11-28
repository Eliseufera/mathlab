# Evidências de teste — MathLab (T045)

Registro rastreável da execução da suíte Pytest e da matriz de critérios de aceitação (CA-01 a CA-14) da [spec](spec.md). Atende à Constitution §4 (“completo = critérios de aceitação + testes”) e ao Princípio VI (evidência versionada).

> **Nota de governança:** a aprovação humana da interface (T046) e a ratificação formal das decisões D-02…D-17 / emendas G1–G6 (T048) permanecem pendentes. Este documento comprova o comportamento automatizado, não substitui a revisão manual de UI.

## Ambiente da execução

| Item | Valor |
|---|---|
| Data | 2026-11-28 |
| Sistema | Windows 11, Git Bash |
| Python | 3.14.6 |
| Flask | 3.1.3 |
| Pytest | 9.2.0 |
| Banco | SQLite temporário por teste (fixtures de `tests/conftest.py`) |

## Comando e resultado

```bash
python -m pytest -q
```

```text
........................................................................ [ 60%]
...............................................                          [100%]
119 passed in 28.65s
```

## Distribuição da suíte

| Arquivo | Testes | Cobertura principal |
|---|---:|---|
| `tests/test_app.py` | 7 | Fábrica, configuração, limites e fixture de cliente |
| `tests/test_backend.py` | 8 | Rota inicial, 404/409, FK ativa, autoescape, CSRF |
| `tests/test_schema.py` | 12 | DDL, CHECKs, índice único parcial, CASCADE/RESTRICT, FK composta |
| `tests/test_repositories.py` | 20 | CRUD de questões/alternativas/tentativas, seed, append-only |
| `tests/test_validators.py` | 12 | Regras de validação do formulário |
| `tests/test_question_service.py` | 10 | Criação/edição/exclusão atômicas e bloqueios |
| `tests/test_grading_attempt.py` | 8 | Correção e registro de tentativa |
| `tests/test_history_service.py` | 7 | Métricas, filtros e agregação por assunto |
| `tests/test_routes_questions.py` | 15 | Rotas CRUD, filtros, PRG e erros HTTP |
| `tests/test_routes_attempts.py` | 9 | Resposta, correção, resultado e anti-duplicação |
| `tests/test_routes_history.py` | 5 | Tela de histórico, filtros e base vazia |
| `tests/test_security.py` | 6 | SQL injection, XSS armazenado e CSRF |
| **Total** | **119** | |

## Matriz CA → teste

| CA | Evidência automatizada |
|---|---|
| CA-01 | `test_question_service.py::test_create_persists_question_and_alternatives_atomically`, `test_routes_questions.py::test_create_question_redirects_and_persists`, `test_repositories.py::test_question_create_and_get` |
| CA-02 | `test_validators.py` (enunciado obrigatório, ≥2 alternativas, exatamente 1 correta, limites), `test_routes_questions.py::test_create_without_statement_is_rejected`, `::test_create_with_one_alternative_is_rejected`, `::test_create_without_correct_answer_is_rejected` |
| CA-03 | `test_question_service.py::test_update_changes_fields_and_keeps_alternative_ids`, `test_routes_questions.py::test_update_persists_new_values`, `test_repositories.py::test_question_update` |
| CA-04 | `test_question_service.py::test_update_rolls_back_when_data_is_invalid`, `test_routes_questions.py::test_invalid_update_keeps_original` |
| CA-05 | `test_question_service.py::test_delete_without_attempts_removes_question`, `test_routes_questions.py::test_delete_removes_question`, `test_routes_questions.py::test_delete_with_attempts_returns_409` (RN-005: exclusão bloqueada com tentativas) |
| CA-06 | `test_routes_questions.py::test_filters_by_subject_and_difficulty`, `test_repositories.py::test_question_list_filters_by_subject_and_difficulty` |
| CA-07 | `test_grading_attempt.py::test_grade_correct_choice`, `test_routes_attempts.py::test_correct_answer_registers_attempt_and_redirects` |
| CA-08 | `test_grading_attempt.py::test_grade_wrong_choice_returns_correct_answer`, `test_routes_attempts.py::test_wrong_answer_shows_correct_alternative` |
| CA-09 | `test_grading_attempt.py::test_submit_registers_exactly_one_attempt_per_answer`, `test_routes_attempts.py::test_correct_answer_registers_attempt_and_redirects`, `::test_answer_without_selection_is_rejected` |
| CA-10 | `test_routes_attempts.py::test_refreshing_result_does_not_duplicate_attempt`, `test_repositories.py::test_attempt_filters_and_counts`, `::test_attempt_repository_is_append_only` |
| CA-11 | `test_history_service.py::test_metrics_are_derived_from_attempts`, `test_routes_history.py::test_history_shows_metrics_from_attempts` |
| CA-12 | `test_history_service.py::test_filters_reflect_only_the_subset`, `::test_by_subject_aggregates_and_sorts`, `::test_date_filters_are_applied`, `test_routes_history.py::test_history_filters_by_subject`, `::test_history_filters_by_difficulty`, `::test_history_ignores_invalid_filters` |
| CA-13 | `test_routes_questions.py::test_view_missing_question_returns_404`, `::test_update_missing_returns_404`, `::test_delete_missing_returns_404`, `test_routes_attempts.py::test_answer_missing_question_returns_404`, `::test_result_requires_attempt_belonging_to_question`, `test_grading_attempt.py::test_grade_missing_question_raises` |
| CA-14 | `test_security.py::test_sql_injection_payload_is_stored_safely`, `::test_sql_injection_in_filters_does_not_break_query`, `::test_stored_xss_is_escaped_in_list_and_view`, `::test_stored_xss_is_escaped_on_answer_page`, `::test_invalid_csrf_token_is_rejected`, `::test_subject_injection_is_rejected` |

> Nenhum CA ficou órfão.

## O que a suíte não cobre

- **Aprovação visual humana** (desktop + mobile, com e sem JavaScript): T046, checklist manual. A suíte verifica HTML, status HTTP e conteúdo escapado, mas não substitui a inspeção visual em navegador real.
- **Ratificação das decisões de design** D-02…D-17 e emendas G1–G6: T048, decisão da dupla. Os testes comprovam o comportamento implementado (inclusive CSRF manual da D-16), não a aprovação formal das escolhas.
- **Compatibilidade com o PowerPoint/Word ou impressão**: fora do escopo do recorte.

## Reprodução

```bash
git clone https://github.com/Eliseufera/mathlab.git
cd mathlab
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Resultado esperado: `119 passed`.