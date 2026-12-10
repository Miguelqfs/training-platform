from datetime import UTC, datetime
from unittest.mock import Mock

from app.accesses.domain import AccessEvent
from app.accesses.fail_safe import FailSafeAccessLog
from app.accesses.ports import AccessLogPort
from app.accesses.publisher import AccessEventPublisher
from app.repositories import MemoryRepositoryFactory
from app.users.domain import NewUser, UserRole
from app.workouts.domain import WorkoutRegistration
from app.workouts.service import WorkoutService

NOW = datetime(2026, 12, 10, 12, tzinfo=UTC)
EVENT = AccessEvent(1, "create", NOW)


def failing_observer() -> Mock:
    observer = Mock(spec=AccessLogPort)
    observer.record.side_effect = RuntimeError("log indisponível")
    return observer


def test_decorator_delegates_to_wrapped_observer() -> None:
    wrapped = Mock(spec=AccessLogPort)

    FailSafeAccessLog(wrapped).record(EVENT)

    wrapped.record.assert_called_once_with(EVENT)


def test_decorator_contains_failure_of_wrapped_observer() -> None:
    wrapped = failing_observer()

    FailSafeAccessLog(wrapped).record(EVENT)

    wrapped.record.assert_called_once_with(EVENT)


def test_failing_observer_does_not_block_the_next_ones() -> None:
    failing, healthy = failing_observer(), Mock(spec=AccessLogPort)

    AccessEventPublisher([failing, healthy]).record(EVENT)

    healthy.record.assert_called_once_with(EVENT)


def test_service_keeps_committed_workout_when_raw_observer_fails() -> None:
    repositories = MemoryRepositoryFactory().create()
    repositories.users.add(NewUser("maria", "m@x.com", UserRole.STUDENT, "hash"))
    observer = failing_observer()
    service = WorkoutService(
        repositories.workouts,
        repositories.users,
        repositories.unit_of_work,
        access_log=observer,
        clock=lambda: NOW,
    )

    workout = service.create_workout(WorkoutRegistration(1, "Peito"))

    observer.record.assert_called_once_with(EVENT)
    assert service.get_workout(workout.id) == workout
