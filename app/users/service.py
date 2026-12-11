from app.users.credentials import hash_password, validate_login
from app.users.domain import NewUser, User, UserRegistration
from app.users.password_policy import AwsIamDefaultPasswordPolicy, PasswordPolicy
from app.users.ports import UserRepository


class UserService:
    def __init__(
        self,
        repository: UserRepository,
        password_policy: PasswordPolicy | None = None,
    ) -> None:
        self._repository = repository
        self._password_policy = (
            password_policy
            if password_policy is not None
            else AwsIamDefaultPasswordPolicy()
        )

    def add_user(self, registration: UserRegistration) -> User:
        username = registration.username.strip()
        email = registration.email.strip().lower()
        validate_login(username)
        self._password_policy.validate(
            registration.password, username=username, email=email
        )
        return self._repository.add(
            NewUser(
                username=username,
                email=email,
                role=registration.role,
                password_hash=hash_password(registration.password),
            )
        )

    def list_users(self) -> list[User]:
        return self._repository.list_users()

    def count_users(self) -> int:
        return self._repository.count()
