"""Isolamento de falhas dos observadores de acesso (padrão Decorator)."""

from app.accesses.domain import AccessEvent
from app.accesses.ports import AccessLogPort


class FailSafeAccessLog:
    """Envolve um ``AccessLogPort`` sem mudar sua interface.

    O evento já foi confirmado quando chega aqui, então uma falha do observador
    envolvido não pode desfazer a operação nem impedir os demais observadores.
    A falha não é registrada em log porque o próprio log pode ser o componente
    que falhou.
    """

    def __init__(self, wrapped: AccessLogPort) -> None:
        self._wrapped = wrapped

    @property
    def wrapped(self) -> AccessLogPort:
        return self._wrapped

    def record(self, event: AccessEvent) -> None:
        try:
            self._wrapped.record(event)
        except Exception:
            pass
