"""Background delivery of sighting events to every sender. Implemented by card T008."""

from __future__ import annotations

from ..contracts import NotifyConfig, SenderPort, SightingEvent


class Notifier:
    def __init__(self, senders: list[SenderPort]) -> None:
        self.senders = list(senders)
        self.sent = 0
        self.failed = 0

    def handle(self, event: SightingEvent) -> None:
        raise NotImplementedError("T008")

    def process_pending(self) -> int:
        raise NotImplementedError("T008")

    def start(self) -> None:
        raise NotImplementedError("T008")

    def stop(self) -> None:
        raise NotImplementedError("T008")


def build_senders(config: NotifyConfig) -> list[SenderPort]:
    raise NotImplementedError("T008")
