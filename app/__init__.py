import os
import secrets

from flask import Flask

from . import auth, db, demo_data, errors, security
from .blueprints import attempts, auth as auth_bp, history, main, questions
from .config import Config


def _load_secret_key(instance_path):
    """Carrega ou cria a chave local da sessão, sem versionar o segredo."""
    path = os.path.join(instance_path, ".secret_key")
    try:
        with open(path, "r", encoding="ascii") as secret_file:
            key = secret_file.read().strip()
    except FileNotFoundError:
        key = ""

    if key:
        return key

    key = secrets.token_hex(32)
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        with open(path, "r", encoding="ascii") as secret_file:
            return secret_file.read().strip()
    with os.fdopen(descriptor, "w", encoding="ascii") as secret_file:
        secret_file.write(key + "\n")
    return key


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config is not None:
        app.config.from_mapping(test_config)

    if not app.config.get("DATABASE"):
        app.config["DATABASE"] = os.path.join(app.instance_path, "mathlab.sqlite")

    os.makedirs(app.instance_path, exist_ok=True)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _load_secret_key(app.instance_path)

    db.init_app(app)
    errors.register_error_handlers(app)
    auth.init_app(app)
    security.init_app(app)

    app.register_blueprint(auth_bp.bp)
    auth_bp.register_cli(app)
    app.cli.add_command(demo_data.seed_demo_command)
    app.register_blueprint(main.bp)
    app.register_blueprint(questions.bp)
    app.register_blueprint(attempts.bp)
    app.register_blueprint(history.bp)

    # Schema + catálogo de assuntos garantidos na inicialização (D-17).
    # DDL usa IF NOT EXISTS e o seed é idempotente, então reexecutar é seguro.
    with app.app_context():
        db.ensure_db()

    return app