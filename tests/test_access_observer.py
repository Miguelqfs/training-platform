from datetime import UTC, datetime
from unittest.mock import Mock, call

from fastapi.testclient import TestClient

from app.accesses.domain import AccessEvent
from app.accesses.ports import AccessLogPort
from app.accesses.publisher import AccessEventPublisher
from app.main import create_app

NOW = datetime(2026, 12, 10, 12, tzinfo=UTC)
EVENT = AccessEvent(1, "create", NOW)


def observer() -> Mock:
    return Mock(spec=AccessLogPort)


def test_publisher_notifies_every_observer_in_subscription_order() -> None:
    calls = Mock()
    first, second = observer(), observer()
    calls.attach_mock(first, "first")
    calls.attach_mock(second, "second")

    AccessEventPublisher([first, second]).record(EVENT)

    assert calls.mock_calls == [call.first.record(EVENT), call.second.record(EVENT)]


def test_subscribe_is_idempotent_and_unsubscribe_stops_notifications() -> None:
    first, second = observer(), observer()
    publisher = AccessEventPublisher([first])
    publisher.subscribe(first)
    publisher.subscribe(second)
    publisher.unsubscribe(first)
    publisher.unsubscribe(first)

    publisher.record(EVENT)

    first.record.assert_not_called()
    second.record.assert_called_once_with(EVENT)


def test_publisher_without_observers_accepts_events() -> None:
    AccessEventPublisher().record(EVENT)


def create_workout(client: TestClient) -> None:
    client.post(
        "/users/",
        json={"username": "maria", "email": "m@x.com", "password": "Abcdef12"},
    )
    assert (
        client.post("/workouts/", json={"user_id": 1, "name": "Peito"}).status_code
        == 201
    )


def test_observer_subscribed_after_startup_receives_committed_events() -> None:
    initial, late = observer(), observer()
    app = create_app(storage="memory", access_log=initial, clock=lambda: NOW)
    app.state.context.access_events.subscribe(late)

    create_workout(TestClient(app))

    initial.record.assert_called_once_with(EVENT)
    late.record.assert_called_once_with(EVENT)


def test_failing_observer_does_not_undo_the_committed_operation() -> None:
    failing = observer()
    failing.record.side_effect = RuntimeError("observador indisponível")
    app = create_app(storage="memory", access_log=failing, clock=lambda: NOW)
    client = TestClient(app)

    create_workout(client)

    assert len(client.get("/workouts/").json()) == 1
