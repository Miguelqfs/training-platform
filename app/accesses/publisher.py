"""Publicação dos eventos de acesso confirmados (padrão Observer).

``AccessEventPublisher`` é o Subject: o serviço de treinos entrega cada evento
já confirmado e o publicador o repassa, na ordem de inscrição, a todos os
observadores ``AccessLogPort``. O serviço não conhece quais observadores existem.
"""

from collections.abc import Iterable
from threading import Lock

from app.accesses.domain import AccessEvent
from app.accesses.ports import AccessLogPort


class AccessEventPublisher:
    def __init__(self, observers: Iterable[AccessLogPort] = ()) -> None:
        self._observers: list[AccessLogPort] = []
        self._lock = Lock()
        for observer in observers:
            self.subscribe(observer)

    def subscribe(self, observer: AccessLogPort) -> None:
        with self._lock:
            if observer not in self._observers:
                self._observers.append(observer)

    def unsubscribe(self, observer: AccessLogPort) -> None:
        with self._lock:
            if observer in self._observers:
                self._observers.remove(observer)

    def record(self, event: AccessEvent) -> None:
        with self._lock:
            observers = tuple(self._observers)
        for observer in observers:
            observer.record(event)
