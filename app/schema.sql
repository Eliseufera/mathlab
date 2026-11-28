-- MathLab — schema do banco (SQLite)
-- Referência: plan.md §4–§5; decisões D-02…D-07, D-14, D-15.
-- Este arquivo é executado por app.db.init_db (idempotente).

PRAGMA foreign_keys = ON;

-- Catálogo simples de assuntos (D-04): leitura no MVP, sem CRUD público.
CREATE TABLE IF NOT EXISTS subject (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT    NOT NULL UNIQUE
        CHECK (length(trim(name, char(9) || char(10) || char(13) || ' ')) > 0)
);

CREATE TABLE IF NOT EXISTS question (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    statement  TEXT    NOT NULL
        CHECK (length(trim(statement, char(9) || char(10) || char(13) || ' ')) > 0),
    subject_id INTEGER NOT NULL,
    difficulty TEXT    NOT NULL CHECK (difficulty IN ('Fácil', 'Médio', 'Difícil')),
    explanation TEXT,
    created_at TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (subject_id) REFERENCES subject (id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS ix_question_subject    ON question (subject_id);
CREATE INDEX IF NOT EXISTS ix_question_difficulty ON question (difficulty);

CREATE TABLE IF NOT EXISTS alternative (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL,
    text        TEXT    NOT NULL
        CHECK (length(trim(text, char(9) || char(10) || char(13) || ' ')) > 0),
    is_correct  INTEGER NOT NULL DEFAULT 0 CHECK (is_correct IN (0, 1)),
    position    INTEGER NOT NULL DEFAULT 0 CHECK (position >= 0),
    -- Necessário para a FK composta de attempt (a alternativa escolhida
    -- precisa pertencer à questão respondida).
    UNIQUE (question_id, id),
    FOREIGN KEY (question_id) REFERENCES question (id) ON DELETE CASCADE
);

-- Invariante "no máximo uma correta" (RN-001). O mínimo de 2 alternativas
-- e a exigência de exatamente uma correta são garantidos na service.
CREATE UNIQUE INDEX IF NOT EXISTS ux_alternative_one_correct
    ON alternative (question_id) WHERE is_correct = 1;

CREATE INDEX IF NOT EXISTS ix_alternative_question
    ON alternative (question_id, position);

CREATE TABLE IF NOT EXISTS attempt (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id    INTEGER NOT NULL,
    alternative_id INTEGER NOT NULL,
    -- Snapshot do resultado no momento da resposta (D-14): editar o
    -- gabarito depois não reescreve o histórico (RN-004).
    is_correct     INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    chosen_text_snapshot  TEXT,
    correct_text_snapshot TEXT,
    created_at     TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (question_id) REFERENCES question (id) ON DELETE RESTRICT,
    FOREIGN KEY (question_id, alternative_id)
        REFERENCES alternative (question_id, id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS ix_attempt_question ON attempt (question_id);
CREATE INDEX IF NOT EXISTS ix_attempt_created  ON attempt (created_at);

-- Autenticação local (ampliação de escopo: login por conta criada via CLI).
-- Não há cadastro público nem credencial padrão.
CREATE TABLE IF NOT EXISTS app_user (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS app_setting (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);