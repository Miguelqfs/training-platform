"""Políticas de senha intercambiáveis (padrão Strategy).

``UserService`` depende apenas do protocolo ``PasswordPolicy``. As estratégias
concretas reproduzem as duas formas de política do AWS IAM: a padrão, usada pela
aplicação, e a personalizada, em que cada categoria pode ser exigida.
"""

import string
from dataclasses import dataclass
from typing import Protocol

from app.users.domain import InvalidPasswordError
from app.users.policy import (
    CUSTOM_MIN_PASSWORD_LENGTH,
    IAM_SYMBOLS,
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_CATEGORIES,
    MIN_PASSWORD_LENGTH,
)

UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
DIGITS = string.digits
CATEGORIES = (UPPERCASE, LOWERCASE, DIGITS, IAM_SYMBOLS)


class PasswordPolicy(Protocol):
    def validate(self, password: str, *, username: str, email: str) -> None: ...


def _validate_length(password: str, min_length: int) -> None:
    if not min_length <= len(password) <= MAX_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"Senha deve ter de {min_length} a {MAX_PASSWORD_LENGTH} caracteres"
        )


def _contains(password: str, category: str) -> bool:
    return any(character in category for character in password)


def _reject_identity(password: str, username: str, email: str) -> None:
    if password.casefold() in (username.casefold(), email.casefold()):
        raise InvalidPasswordError("Senha não pode ser igual ao login ou e-mail")


class AwsIamDefaultPasswordPolicy:
    """Política padrão do IAM: 8 a 128 caracteres e 3 das 4 categorias."""

    def validate(self, password: str, *, username: str, email: str) -> None:
        _validate_length(password, MIN_PASSWORD_LENGTH)
        category_count = sum(_contains(password, category) for category in CATEGORIES)
        if category_count < MIN_PASSWORD_CATEGORIES:
            raise InvalidPasswordError(
                f"Senha deve conter pelo menos {MIN_PASSWORD_CATEGORIES} categorias: "
                "maiúsculas, minúsculas, números ou símbolos IAM"
            )
        _reject_identity(password, username, email)


@dataclass(frozen=True)
class AwsIamCustomPasswordPolicy:
    """Política personalizada do IAM: tamanho mínimo e categorias obrigatórias."""

    min_length: int = MIN_PASSWORD_LENGTH
    require_uppercase: bool = False
    require_lowercase: bool = False
    require_numbers: bool = False
    require_symbols: bool = False

    def __post_init__(self) -> None:
        if not CUSTOM_MIN_PASSWORD_LENGTH <= self.min_length <= MAX_PASSWORD_LENGTH:
            raise ValueError(
                f"Tamanho mínimo deve estar entre {CUSTOM_MIN_PASSWORD_LENGTH} "
                f"e {MAX_PASSWORD_LENGTH}"
            )

    def validate(self, password: str, *, username: str, email: str) -> None:
        _validate_length(password, self.min_length)
        requirements = (
            (self.require_uppercase, UPPERCASE, "uma letra maiúscula"),
            (self.require_lowercase, LOWERCASE, "uma letra minúscula"),
            (self.require_numbers, DIGITS, "um número"),
            (self.require_symbols, IAM_SYMBOLS, "um símbolo IAM"),
        )
        for required, category, description in requirements:
            if required and not _contains(password, category):
                raise InvalidPasswordError(
                    f"Senha deve conter pelo menos {description}"
                )
        _reject_identity(password, username, email)
