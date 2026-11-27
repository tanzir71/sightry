"""Server-Sent Events formatting and streaming for the event bus."""

from __future__ import annotations

import queue
from collections.abc import Iterator

from .contracts import SSE_KEEPALIVE, SSE_KEEPALIVE_SECONDS, EventBusPort, SightingEvent


def format_sse(event: SightingEvent) -> str:
    return f"event: {event.type}\ndata: {event.model_dump_json()}\n\n"


def stream_events(
    bus: EventBusPort,
    *,
    keepalive_seconds: float = SSE_KEEPALIVE_SECONDS,
    limit: int | None = None,
) -> Iterator[str]:
    subscriber = bus.subscribe()
    sent = 0
    try:
        yield SSE_KEEPALIVE
        while limit is None or sent < limit:
            try:
                event = subscriber.get(timeout=keepalive_seconds)
            except queue.Empty:
                yield SSE_KEEPALIVE
                continue
            yield format_sse(event)
            sent += 1
    finally:
        bus.unsubscribe(subscriber)
