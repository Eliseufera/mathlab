"""Sessão de login e proteção global das rotas da aplicação."""

from functools import wraps

from flask import current_app, g, redirect, request, session, url_for

from .db import get_db
from .repositories import user_repo


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_app.config.get("AUTH_REQUIRED", True) and not session.get("user_id"):
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)

    return wrapped


def init_app(app):
    @app.before_request
    def require_login():
        if not app.config.get("AUTH_REQUIRED", True):
            return None
        if request.endpoint in (None, "auth.login", "auth.login_submit", "static"):
            return None
        if not session.get("user_id"):
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return None

    @app.context_processor
    def inject_current_user():
        user = None
        user_id = session.get("user_id")
        if user_id:
            user = user_repo.get_by_id(get_db(), user_id)
        g.current_user = user
        return {"current_user": user}
