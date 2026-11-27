# T003: Implement the in-memory event bus

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T003 (build), phase 2 |
| Depends on | C1 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R1, R6 |

**Create:** `backend/tests/test_events.py`

**Modify:** `backend/sightry_backend/events.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T003`):

1. `python -m pytest backend/tests/test_events.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
2. `python -m ruff check backend/sightry_backend/events.py backend/tests/test_events.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/events.py backend/tests/test_events.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/events.py` is implemented and `backend/tests/test_events.py` passes (5 tests).

## Context

Phase 2, backend. The bus is the only producer of `SightingEvent`s; S001 wires it into `POST /alerts`, T004 streams it, T008 listens to it. `Sighting` (from `sightry_backend.models`) has `sighting_id`, `person_id`, `camera_id`, `score`, `timestamp: datetime` and `crop_path: str | None`.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
SUBSCRIBER_QUEUE_SIZE = 100

class SightingEvent(BaseModel):
    """One confirmed sighting, as published on the event bus.

    JSON form (SSE data line and webhook body) is `model_dump_json()`, which never includes
    `crop_path` because the field is excluded.
    """

    type: str = EVENT_TYPE_SIGHTING
    sighting_id: str
    person_id: str
    person_name: str
    camera_id: str
    score: float = Field(ge=0.0, le=1.0)
    timestamp: str  # ISO 8601 string, exactly Sighting.timestamp.isoformat()
    has_crop: bool = False
    crop_path: str | None = Field(default=None, exclude=True)

class EventBusPort(Protocol):
    """In-process publish/subscribe for SightingEvent. Implemented by events.InMemoryEventBus."""

    def publish(self, event: SightingEvent) -> int:
        """Deliver to every subscriber queue (dropping when a queue is full) and call every
        listener. Return the number of subscriber queues that received the event."""
        ...

    def subscribe(self) -> queue.Queue[SightingEvent]:
        """Create, register and return a new queue with maxsize SUBSCRIBER_QUEUE_SIZE."""
        ...

    def unsubscribe(self, subscriber: queue.Queue[SightingEvent]) -> None:
        """Remove the queue. Unknown queues are ignored."""
        ...

    def add_listener(self, listener: Listener) -> None:
        """Register a callback that publish() calls synchronously. Listeners must not block."""
```

## Current state

`backend/sightry_backend/events.py` is the stub from T001:

```python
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
```

## Steps

1. Create `backend/tests/test_events.py` with exactly this content:

```python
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
```

2. Replace the whole content of `backend/sightry_backend/events.py` with exactly this content:

```python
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
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN an event is published THE SYSTEM SHALL put it on every subscriber queue and return how many received it (test: "test_publish_reaches_every_subscriber")
- WHEN a queue is unsubscribed THE SYSTEM SHALL stop delivering to it, and IF the queue is unknown THEN THE SYSTEM SHALL ignore the call (test: "test_unsubscribe_stops_delivery_and_ignores_unknown_queues")
- IF a subscriber queue is full THEN THE SYSTEM SHALL drop the event for that queue without raising (test: "test_full_subscriber_queue_drops_without_raising")
- WHEN an event is published THE SYSTEM SHALL call every listener, and IF one raises THEN THE SYSTEM SHALL log it and still call the rest (test: "test_listeners_are_called_and_a_failing_listener_does_not_stop_others")
- THE SYSTEM SHALL build a SightingEvent from a Sighting with the ISO timestamp, has_crop and a crop_path that never appears in JSON (test: "test_event_from_sighting_copies_fields_and_hides_crop_path")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T003`.
The last line must be `GATE PASS T003`. On `GATE FAIL T003 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not import from `sightry_backend.main`, `sse` or `notify`.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T003` prints `GATE PASS T003`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T003: Implement the in-memory event bus
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
