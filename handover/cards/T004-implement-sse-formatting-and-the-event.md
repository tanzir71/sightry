# T004: Implement SSE formatting and the event stream generator

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T004 (build), phase 2 |
| Depends on | T003 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R2 |

**Create:** `backend/tests/test_sse.py`

**Modify:** `backend/sightry_backend/sse.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T004`):

1. `python -m pytest backend/tests/test_sse.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
2. `python -m ruff check backend/sightry_backend/sse.py backend/tests/test_sse.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/sse.py backend/tests/test_sse.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/sse.py` is implemented and `backend/tests/test_sse.py` passes (4 tests).

## Context

Phase 2, backend. `stream_events` is a plain (sync) generator; S002 returns it from the `GET /api/events/stream` route inside a `StreamingResponse`. It uses only the `EventBusPort` methods, so it works with T003's `InMemoryEventBus`.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
SSE_KEEPALIVE = ": keep-alive\n\n"

SSE_KEEPALIVE_SECONDS = 15.0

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
```

## Current state

`backend/sightry_backend/sse.py` is the stub from T001:

```python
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
```

## Steps

1. Create `backend/tests/test_sse.py` with exactly this content:

```python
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
```

2. Replace the whole content of `backend/sightry_backend/sse.py` with exactly this content:

```python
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
```

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL format an event as `event: sighting`, one `data:` JSON line and a blank line (test: "test_format_sse_writes_event_and_json_data_lines")
- WHEN a stream opens THE SYSTEM SHALL yield a keep-alive comment first, then each event, and stop after `limit` events (test: "test_stream_opens_with_keepalive_then_yields_events_until_limit")
- WHILE no event arrives for keepalive_seconds THE SYSTEM SHALL yield another keep-alive comment (test: "test_stream_sends_keepalive_when_idle")
- WHEN the stream generator is closed THE SYSTEM SHALL unsubscribe its queue (test: "test_stream_unsubscribes_when_closed")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T004`.
The last line must be `GATE PASS T004`. On `GATE FAIL T004 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not import from `sightry_backend.main` or `notify`.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T004` prints `GATE PASS T004`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T004: Implement SSE formatting and the event stream generator
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
