"""Server-Sent Events formatting and streaming. Implemented by card T004."""

from __future__ import annotations

from collections.abc import Iterator

from .contracts import SSE_KEEPALIVE_SECONDS, EventBusPort, SightingEvent


def format_sse(event: SightingEvent) -> str:
    raise NotImplementedError("T004")


def stream_events(
    bus: EventBusPort,
    *,
    keepalive_seconds: float = SSE_KEEPALIVE_SECONDS,
    limit: int | None = None,
) -> Iterator[str]:
    raise NotImplementedError("T004")
