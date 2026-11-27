"""In-process event bus for confirmed sightings. Implemented by card T003."""

from __future__ import annotations

import queue

from .contracts import Listener, SightingEvent
from .models import Sighting


class InMemoryEventBus:
    def publish(self, event: SightingEvent) -> int:
        raise NotImplementedError("T003")

    def subscribe(self) -> queue.Queue[SightingEvent]:
        raise NotImplementedError("T003")

    def unsubscribe(self, subscriber: queue.Queue[SightingEvent]) -> None:
        raise NotImplementedError("T003")

    def add_listener(self, listener: Listener) -> None:
        raise NotImplementedError("T003")


def event_from_sighting(sighting: Sighting, person_name: str) -> SightingEvent:
    raise NotImplementedError("T003")
