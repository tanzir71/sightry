from __future__ import annotations

import json
import threading
import time

from sightry_backend.contracts import SSE_KEEPALIVE, SightingEvent
from sightry_backend.events import InMemoryEventBus
from sightry_backend.sse import format_sse, stream_events


def _event(n: int = 1) -> SightingEvent:
    return SightingEvent(
        sighting_id=f"s{n}",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.5,
        timestamp="2026-11-28T08:24:00+00:00",
    )


def test_format_sse_writes_event_and_json_data_lines():
    text = format_sse(_event())
    assert text.startswith("event: sighting\ndata: ")
    assert text.endswith("\n\n")
    data = json.loads(text.split("data: ", 1)[1])
    assert data["sighting_id"] == "s1"
    assert "crop_path" not in data


def test_stream_opens_with_keepalive_then_yields_events_until_limit():
    bus = InMemoryEventBus()
    stream = stream_events(bus, keepalive_seconds=1.0, limit=2)
    assert next(stream) == SSE_KEEPALIVE
    bus.publish(_event(1))
    bus.publish(_event(2))
    chunks = list(stream)
    assert [json.loads(c.split("data: ", 1)[1])["sighting_id"] for c in chunks] == ["s1", "s2"]


def test_stream_sends_keepalive_when_idle():
    bus = InMemoryEventBus()
    stream = stream_events(bus, keepalive_seconds=0.05, limit=1)
    assert next(stream) == SSE_KEEPALIVE
    assert next(stream) == SSE_KEEPALIVE
    threading.Timer(0.02, lambda: bus.publish(_event(3))).start()
    rest = list(stream)
    assert any('"s3"' in chunk for chunk in rest)


def test_stream_unsubscribes_when_closed():
    bus = InMemoryEventBus()
    stream = stream_events(bus, keepalive_seconds=0.05)
    next(stream)
    assert bus.publish(_event()) == 1
    stream.close()
    time.sleep(0.01)
    assert bus.publish(_event()) == 0
