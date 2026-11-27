from __future__ import annotations

from datetime import UTC, datetime

from sightry_backend.contracts import SUBSCRIBER_QUEUE_SIZE, SightingEvent
from sightry_backend.events import InMemoryEventBus, event_from_sighting
from sightry_backend.models import Sighting


def _event(n: int = 1) -> SightingEvent:
    return SightingEvent(
        sighting_id=f"s{n}",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.86,
        timestamp="2026-11-28T08:24:00+00:00",
    )


def test_publish_reaches_every_subscriber():
    bus = InMemoryEventBus()
    first, second = bus.subscribe(), bus.subscribe()
    assert bus.publish(_event()) == 2
    assert first.get_nowait().sighting_id == "s1"
    assert second.get_nowait().sighting_id == "s1"


def test_unsubscribe_stops_delivery_and_ignores_unknown_queues():
    bus = InMemoryEventBus()
    subscriber = bus.subscribe()
    bus.unsubscribe(subscriber)
    bus.unsubscribe(subscriber)
    assert bus.publish(_event()) == 0
    assert subscriber.empty()


def test_full_subscriber_queue_drops_without_raising():
    bus = InMemoryEventBus()
    subscriber = bus.subscribe()
    for n in range(SUBSCRIBER_QUEUE_SIZE):
        bus.publish(_event(n))
    assert bus.publish(_event(999)) == 0
    assert subscriber.qsize() == SUBSCRIBER_QUEUE_SIZE


def test_listeners_are_called_and_a_failing_listener_does_not_stop_others():
    bus = InMemoryEventBus()
    seen: list[str] = []

    def broken(event: SightingEvent) -> None:
        raise RuntimeError("boom")

    bus.add_listener(broken)
    bus.add_listener(lambda event: seen.append(event.sighting_id))
    bus.publish(_event(7))
    assert seen == ["s7"]


def test_event_from_sighting_copies_fields_and_hides_crop_path():
    sighting = Sighting(
        sighting_id="abc",
        person_id="p1",
        camera_id="front_door",
        timestamp=datetime(2026, 11, 28, 8, 24, tzinfo=UTC),
        score=0.86,
        face_crop_jpg_base64="eA==",
        crop_path="/tmp/crop.jpg",
    )
    event = event_from_sighting(sighting, "Ada")
    assert event.type == "sighting"
    assert event.person_name == "Ada"
    assert event.timestamp == "2026-11-28T08:24:00+00:00"
    assert event.has_crop is True
    assert event.crop_path == "/tmp/crop.jpg"
    assert "crop_path" not in event.model_dump_json()
