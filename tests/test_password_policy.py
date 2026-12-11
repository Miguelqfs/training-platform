import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.users.domain import InvalidPasswordError, UserRegistration, UserRole
from app.users.password_policy import (
    AwsIamCustomPasswordPolicy,
    AwsIamDefaultPasswordPolicy,
)
from app.users.repository import MemoryUserRepository
from app.users.service import UserService

IDENTITY = {"username": "maria", "email": "maria@example.com"}


def registration(password: str) -> UserRegistration:
    return UserRegistration(
        username="maria",
        email="maria@example.com",
        role=UserRole.STUDENT,
        password=password,
    )


@pytest.mark.parametrize(
    "password,message",
    [
        ("Abc1234", "Senha deve ter de 8 a 128 caracteres"),
        ("abcdefgh", "Senha deve conter pelo menos 3 categorias"),
        ("Maria@example.com", "Senha não pode ser igual ao login ou e-mail"),
    ],
)
def test_default_policy_rejects_first_violated_rule(
    password: str, message: str
) -> None:
    with pytest.raises(InvalidPasswordError, match=message):
        AwsIamDefaultPasswordPolicy().validate(password, **IDENTITY)


def test_default_policy_accepts_three_categories() -> None:
    AwsIamDefaultPasswordPolicy().validate("Abcdef12", **IDENTITY)


@pytest.mark.parametrize(
    "requirement,password,message",
    [
        ("require_uppercase", "abcdef12", "uma letra maiúscula"),
        ("require_lowercase", "ABCDEF12", "uma letra minúscula"),
        ("require_numbers", "Abcdefgh", "um número"),
        ("require_symbols", "Abcdef12", "um símbolo IAM"),
    ],
)
def test_custom_policy_requires_selected_category(
    requirement: str, password: str, message: str
) -> None:
    policy = AwsIamCustomPasswordPolicy(**{requirement: True})
    with pytest.raises(InvalidPasswordError, match=message):
        policy.validate(password, **IDENTITY)


def test_custom_policy_accepts_shorter_minimum_without_categories() -> None:
    policy = AwsIamCustomPasswordPolicy(min_length=6)
    policy.validate("abcdef", **IDENTITY)
    with pytest.raises(InvalidPasswordError, match="de 6 a 128 caracteres"):
        policy.validate("abcde", **IDENTITY)


def test_custom_policy_keeps_identity_rule() -> None:
    with pytest.raises(InvalidPasswordError, match="igual ao login"):
        AwsIamCustomPasswordPolicy().validate(
            "MARIAMARIA", **IDENTITY | {"username": "mariamaria"}
        )


@pytest.mark.parametrize("min_length", [5, 129])
def test_custom_policy_rejects_minimum_outside_iam_range(min_length: int) -> None:
    with pytest.raises(ValueError, match="entre 6 e 128"):
        AwsIamCustomPasswordPolicy(min_length=min_length)


def test_service_delegates_to_injected_strategy() -> None:
    class RecordingPolicy:
        def __init__(self) -> None:
            self.calls: list[tuple[str, str, str]] = []

        def validate(self, password: str, *, username: str, email: str) -> None:
            self.calls.append((password, username, email))
            raise InvalidPasswordError("recusada pela estratégia")

    policy = RecordingPolicy()
    repository = MemoryUserRepository()
    service = UserService(repository, policy)
    raw = UserRegistration(" Maria ", " MARIA@example.com ", UserRole.STUDENT, "x")

    with pytest.raises(InvalidPasswordError, match="recusada pela estratégia"):
        service.add_user(raw)

    assert policy.calls == [("x", "Maria", "maria@example.com")]
    assert repository.count() == 0


def test_service_uses_default_iam_policy_when_none_is_given() -> None:
    with pytest.raises(InvalidPasswordError):
        UserService(MemoryUserRepository()).add_user(registration("abcdefgh"))


def test_application_switches_strategy_without_changing_service() -> None:
    body = {"username": "maria", "email": "maria@example.com", "password": "abcdefgh"}
    default_client = TestClient(create_app(storage="memory"))
    custom_client = TestClient(
        create_app(storage="memory", password_policy=AwsIamCustomPasswordPolicy())
    )

    assert default_client.post("/users/", json=body).status_code == 422
    assert custom_client.post("/users/", json=body).status_code == 201
