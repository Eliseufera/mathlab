# Evidências de teste — MathLab (T045)

Registro rastreável da execução da suíte Pytest, da matriz de critérios de aceitação (CA-01 a CA-14) e da ampliação de 28/11/2026. Atende à Constitution §4 (“completo = critérios de aceitação + testes”) e ao Princípio VI (evidência versionada).

> **Nota de governança:** a aprovação humana da interface (T046) e a ratificação formal das decisões D-02…D-17 / emendas G1–G6 permanecem pendentes. Este documento comprova o comportamento automatizado e o smoke funcional em desktop, mas não substitui a revisão visual humana.

## Ambiente da execução

| Item | Valor |
|---|---|
| Data | 2026-11-28 |
| Sistema | Windows 11, Git Bash |
| Python | 3.14.6 |
| Flask | 3.1.3 |
| Pytest | 9.2.0 |
| Banco dos testes | SQLite temporário por teste (`tests/conftest.py`) |
| Banco da demonstração | `instance/demo.sqlite`, local e ignorado pelo Git |

## Comando e resultado

```bash
.venv\Scripts\python.exe -m pytest -q
```

```text
........................................................................ [ 45%]
........................................................................ [ 91%]
..............                                                           [100%]
158 passed in 65.96s (0:01:05)
```

## Distribuição da suíte

| Arquivo | Testes | Cobertura principal |
|---|---:|---|
| `tests/test_app.py` | 7 | Fábrica, configuração, limites e fixture de cliente |
| `tests/test_auth.py` | 14 | Login/logout, CSRF, CLI, hash, open redirect e chave local |
| `tests/test_backend.py` | 8 | Rota inicial, 404/409, FK ativa, autoescape e CSRF |
| `tests/test_demo_data.py` | 3 | Validade, idempotência e CLI do seed de cálculo |
| `tests/test_grading_attempt.py` | 8 | Correção e registro de tentativa |
| `tests/test_history_improvements.py` | 8 | Revisão, gráfico, meta, CSV e snapshots |
| `tests/test_history_service.py` | 7 | Métricas, filtros e agregação por assunto |
| `tests/test_migrations.py` | 1 | Migração de banco legado sem perda de dados |
| `tests/test_question_improvements.py` | 9 | Busca, ordenação, paginação, prévia e duplicação |
| `tests/test_question_service.py` | 10 | Criação/edição/exclusão atômicas e bloqueios |
| `tests/test_repositories.py` | 20 | CRUD, seed, filtros e append-only |
| `tests/test_routes_attempts.py` | 9 | Resposta, correção, resultado e anti-duplicação |
| `tests/test_routes_history.py` | 5 | Histórico, filtros e base vazia |
| `tests/test_routes_questions.py` | 15 | CRUD, filtros, PRG e erros HTTP |
| `tests/test_schema.py` | 12 | DDL, CHECKs, índice único parcial, CASCADE/RESTRICT e FK composta |
| `tests/test_security.py` | 8 | SQL injection, XSS, CSRF e filtros inválidos |
| `tests/test_validators.py` | 14 | Regras do formulário e parsing seguro de inteiros |
| **Total** | **158** | |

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

## Matriz da ampliação → teste

| Requisito / critério | Evidência automatizada |
|---|---|
| **AMP-01** — contas locais por CLI | `test_auth.py::test_create_user_cli_and_set_password`, `::test_short_password_is_rejected`, `::test_password_is_hashed` |
| **AMP-02** — sessão e chave local | `test_auth.py::test_valid_login_creates_session_and_redirects`, `::test_logout_clears_session`, `::test_local_secret_key_is_random_and_persistent` |
| **AMP-03 / AMP-CA-01/02** — proteção, login e CSRF | `test_auth.py::test_protected_route_redirects_to_login`, `::test_valid_login_creates_session_and_redirects`, `::test_invalid_login_returns_401`, `::test_login_requires_csrf`, `test_security.py::test_non_ascii_csrf_token_returns_400_instead_of_500` |
| **AMP-CA-03** — rejeição de `next` externo | `test_auth.py::test_external_next_is_not_used` (URL externa, barras e forma codificada) |
| **AMP-04 / AMP-CA-05** — busca, filtros, ordenação, paginação, comentário e duplicação | `test_question_improvements.py::test_search_matches_statement_and_alternative`, `::test_search_treats_wildcards_as_text`, `::test_list_supports_sort_limit_and_offset`, `::test_route_search_and_pagination`, `::test_form_has_explanation_and_live_preview`, `::test_create_persists_explanation`, `::test_duplicate_creates_an_editable_copy` |
| **AMP-05 / AMP-CA-06** — comentário e revisão de erros | `test_history_improvements.py::test_wrong_answer_result_and_review_show_explanation`, `::test_empty_review_has_guidance` |
| **AMP-06 / AMP-CA-07** — gráfico, meta e CSV filtrado | `test_history_improvements.py::test_evolution_contains_daily_metrics`, `::test_goal_can_be_updated_and_invalid_goal_is_rejected`, `::test_history_page_shows_goal_and_chart`, `::test_csv_export_contains_history_and_escapes_formulas`, `::test_csv_export_respects_subject_filter` |
| **AMP-07** — snapshots da tentativa | `test_history_improvements.py::test_history_keeps_answer_snapshots_after_gabarito_changes` |
| **AMP-08 / AMP-CA-04** — migração sem perda | `test_migrations.py::test_existing_database_is_migrated_without_losing_data` |
| **AMP-09 / AMP-CA-08** — cálculo e seed idempotente | `test_demo_data.py::test_calculus_seed_is_idempotent`, `::test_calculus_seed_has_valid_questions`, `::test_calculus_seed_command` |

## Validação funcional no navegador

Executada em 28/11/2026, em desktop, com o servidor local em `http://127.0.0.1:5000` e o banco de demonstração:

- Login válido e acesso à página inicial autenticada.
- Banco com 18 questões, incluindo 12 de cálculo.
- Filtro de assunto Cálculo e paginação “Página 1 de 2”.
- Resposta de uma questão de cálculo, correção imediata e comentário do gabarito.
- Histórico com métricas, gráfico, meta, desempenho por assunto e revisão de erros.
- Formulário de nova questão com enunciado, assunto, dificuldade, seis alternativas, única correta, comentário e prévia ao vivo.

O método foi a inspeção funcional e da árvore de acessibilidade das páginas. Não houve captura visual mobile nem aprovação humana do checklist T046.

## O que a suíte não cobre

- **Aprovação visual humana** (desktop + mobile, com e sem JavaScript): T046, checklist manual. A suíte verifica HTML, status HTTP e conteúdo escapado, mas não substitui a inspeção visual em navegador real.
- **Ratificação das decisões de design** D-02…D-17 e emendas G1–G6: T048, decisão da dupla. Os testes comprovam o comportamento implementado (inclusive CSRF manual da D-16), não a aprovação formal das escolhas.
- **Compatibilidade com o PowerPoint/Word ou impressão**: fora do escopo do recorte.

## Reprodução

Windows, na raiz do repositório:

```bash
git clone https://github.com/Eliseufera/mathlab.git
cd mathlab
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
```

Resultado esperado nesta versão: `158 passed`.