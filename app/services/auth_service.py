"""Regras de autenticação da conta local."""

from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories import user_repo


class InvalidCredentials(Exception):
    pass


class AccountError(Exception):
    pass


def _normalize_username(username):
    return (username or "").strip().lower()


def create_user(db, username, password):
    username = _normalize_username(username)
    if not 3 <= len(username) <= 50:
        raise AccountError("O usuário deve ter entre 3 e 50 caracteres.")
    if user_repo.get_by_username(db, username) is not None:
        raise AccountError("Já existe uma conta com esse usuário.")
    if len(password or "") < 8:
        raise AccountError("A senha deve ter pelo menos 8 caracteres.")
    with db:
        return user_repo.create(
            db,
            username,
            generate_password_hash(password),
        )


def set_password(db, username, password):
    username = _normalize_username(username)
    user = user_repo.get_by_username(db, username)
    if user is None:
        raise AccountError("Usuário não encontrado.")
    if len(password or "") < 8:
        raise AccountError("A senha deve ter pelo menos 8 caracteres.")
    with db:
        db.execute(
            "UPDATE app_user SET password_hash = ? WHERE id = ?",
            (generate_password_hash(password), user["id"]),
        )
    return user["id"]


def authenticate(db, username, password):
    username = _normalize_username(username)
    if not username or not password:
        raise InvalidCredentials()
    user = user_repo.get_by_username(db, username)
    if user is None or not check_password_hash(user["password_hash"], password):
        raise InvalidCredentials()
    return user
