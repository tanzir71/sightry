"""In-process event bus for confirmed sightings."""

from __future__ import annotations

import logging
import queue
import threading

from .contracts import SUBSCRIBER_QUEUE_SIZE, Listener, SightingEvent
from .models import Sighting

logger = logging.getLogger("sightry.events")


class InMemoryEventBus:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: list[queue.Queue[SightingEvent]] = []
        self._listeners: list[Listener] = []

    def publish(self, event: SightingEvent) -> int:
        with self._lock:
            subscribers = list(self._subscribers)
            listeners = list(self._listeners)
        delivered = 0
        for subscriber in subscribers:
            try:
                subscriber.put_nowait(event)
                delivered += 1
            except queue.Full:
                logger.warning("dropping event for a full subscriber queue")
        for listener in listeners:
            try:
                listener(event)
            except Exception:
                logger.exception("event listener failed")
        return delivered

    def subscribe(self) -> queue.Queue[SightingEvent]:
        subscriber: queue.Queue[SightingEvent] = queue.Queue(maxsize=SUBSCRIBER_QUEUE_SIZE)
        with self._lock:
            self._subscribers.append(subscriber)
        return subscriber

    def unsubscribe(self, subscriber: queue.Queue[SightingEvent]) -> None:
        with self._lock:
            if subscriber in self._subscribers:
                self._subscribers.remove(subscriber)

    def add_listener(self, listener: Listener) -> None:
        with self._lock:
            self._listeners.append(listener)


def event_from_sighting(sighting: Sighting, person_name: str) -> SightingEvent:
    return SightingEvent(
        sighting_id=sighting.sighting_id,
        person_id=sighting.person_id,
        person_name=person_name,
        camera_id=sighting.camera_id,
        score=sighting.score,
        timestamp=sighting.timestamp.isoformat(),
        has_crop=sighting.crop_path is not None,
        crop_path=sighting.crop_path,
    )
