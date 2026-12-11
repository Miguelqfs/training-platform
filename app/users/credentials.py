import hashlib
import secrets

from app.users.domain import InvalidLoginError
from app.users.policy import (
    MAX_LOGIN_LENGTH,
    PASSWORD_HASH_ITERATIONS,
    PASSWORD_SALT_BYTES,
)


def validate_login(username: str) -> None:
    if not username:
        raise InvalidLoginError("Login não pode ser vazio")
    if len(username) > MAX_LOGIN_LENGTH:
        raise InvalidLoginError(
            f"Login deve ter no máximo {MAX_LOGIN_LENGTH} caracteres"
        )
    if any(character.isnumeric() for character in username):
        raise InvalidLoginError("Login não pode conter números")


def hash_password(password: str) -> str:
    salt = secrets.token_hex(PASSWORD_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), PASSWORD_HASH_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt}${digest.hex()}"
