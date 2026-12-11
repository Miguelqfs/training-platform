"""Publicação dos eventos de acesso confirmados (padrão Observer).

``AccessEventPublisher`` é o Subject: o serviço de treinos entrega cada evento
já confirmado e o publicador o repassa, na ordem de inscrição, a todos os
observadores ``AccessLogPort``. O serviço não conhece quais observadores existem. Cada observador é envolvido
por ``FailSafeAccessLog``, de modo que a falha de um não impede os seguintes.
"""

from collections.abc import Iterable
from threading import Lock

from app.accesses.domain import AccessEvent
from app.accesses.fail_safe import FailSafeAccessLog
from app.accesses.ports import AccessLogPort


class AccessEventPublisher:
    def __init__(self, observers: Iterable[AccessLogPort] = ()) -> None:
        self._observers: list[FailSafeAccessLog] = []
        self._lock = Lock()
        for observer in observers:
            self.subscribe(observer)

    def subscribe(self, observer: AccessLogPort) -> None:
        with self._lock:
            if self._index(observer) is None:
                self._observers.append(FailSafeAccessLog(observer))

    def unsubscribe(self, observer: AccessLogPort) -> None:
        with self._lock:
            index = self._index(observer)
            if index is not None:
                del self._observers[index]

    def _index(self, observer: AccessLogPort) -> int | None:
        return next(
            (
                index
                for index, safe in enumerate(self._observers)
                if safe.wrapped is observer
            ),
            None,
        )

    def record(self, event: AccessEvent) -> None:
        with self._lock:
            observers = tuple(self._observers)
        for observer in observers:
            observer.record(event)
