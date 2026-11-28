"""Rotas de login e logout (sem cadastro público)."""

from urllib.parse import unquote, urlsplit

import click
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask.cli import with_appcontext

from ..db import get_db
from ..repositories import user_repo
from ..services import auth_service

bp = Blueprint("auth", __name__, url_prefix="/auth")


def _safe_next(target):
    if not target:
        return url_for("main.index")
    decoded = unquote(target)
    if (
        not target.startswith("/")
        or target.startswith("//")
        or decoded.startswith("//")
        or "\\" in decoded
        or any(ord(char) < 32 for char in decoded)
    ):
        return url_for("main.index")
    try:
        parsed = urlsplit(target)
    except ValueError:
        return url_for("main.index")
    if parsed.scheme or parsed.netloc:
        return url_for("main.index")
    return target


@bp.get("/login")
def login():
    if session.get("user_id"):
        return redirect(url_for("main.index"))
    return render_template(
        "auth/login.html",
        has_account=user_repo.count(get_db()) > 0,
        next_url=request.args.get("next", ""),
    )


@bp.post("/login")
def login_submit():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    try:
        user = auth_service.authenticate(get_db(), username, password)
    except auth_service.InvalidCredentials:
        return (
            render_template(
                "auth/login.html",
                error="Usuário ou senha inválidos.",
                username=username,
                next_url=request.form.get("next", ""),
                has_account=True,
            ),
            401,
        )

    session.clear()
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    flash(f"Bem-vindo, {user['username']}!", "success")
    return redirect(_safe_next(request.form.get("next")))


@bp.post("/logout")
def logout():
    session.clear()
    flash("Sessão encerrada.", "success")
    return redirect(url_for("auth.login"))


@click.command("create-user")
@click.argument("username")
@with_appcontext
def create_user_command(username):
    """Cria uma conta local; a senha é solicitada sem exibição."""
    password = click.prompt("Senha", hide_input=True, confirmation_prompt=True)
    try:
        auth_service.create_user(get_db(), username, password)
    except auth_service.AccountError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Conta '{username.strip().lower()}' criada.")


@click.command("set-password")
@click.argument("username")
@with_appcontext
def set_password_command(username):
    """Redefine a senha de uma conta local existente."""
    password = click.prompt("Nova senha", hide_input=True, confirmation_prompt=True)
    try:
        auth_service.set_password(get_db(), username, password)
    except auth_service.AccountError as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Senha de '{username.strip().lower()}' atualizada.")


def register_cli(app):
    app.cli.add_command(create_user_command)
    app.cli.add_command(set_password_command)
