# T008: Implement the background notifier and sender factory

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T008 (build), phase 2 |
| Depends on | T006, T007 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R5, R6 |

**Create:** `backend/tests/test_notifier.py`

**Modify:** `backend/sightry_backend/notify/notifier.py`

**Read only:** `backend/sightry_backend/notify/webhook.py`, `backend/sightry_backend/notify/apprise_sender.py`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T008`):

1. `python -m pytest backend/tests/test_notifier.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
2. `python -m ruff check backend/sightry_backend/notify/notifier.py backend/tests/test_notifier.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/notify/notifier.py backend/tests/test_notifier.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/notify/notifier.py` is implemented and `backend/tests/test_notifier.py` passes (5 tests).

## Context

Phase 2, backend. S003 registers `Notifier.handle` as an event-bus listener and starts/stops the thread in the app lifespan. `handle` must never block `POST /alerts`: it only enqueues. Tests call `process_pending()` to deliver synchronously.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
NOTIFIER_QUEUE_SIZE = 200

class NotifyConfig(BaseModel):
    """Contents of <data_dir>/notify.yaml. A missing file means an empty config."""

    apprise: list[AppriseTarget] = Field(default_factory=list)
    webhooks: list[WebhookTarget] = Field(default_factory=list)

class SenderPort(Protocol):
    """One notification destination. Implemented by WebhookSender and AppriseSender."""

    name: str

    def send(self, event: SightingEvent) -> bool:
        """Deliver the event. Return True on success, False on any failure. Never raise."""
```

## Current state

`backend/sightry_backend/notify/notifier.py` is the stub from T001:

```python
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
```

## Steps

1. Create `backend/tests/test_notifier.py` with exactly this content:

```python
from __future__ import annotations

import time

from sightry_backend.contracts import (
    AppriseTarget,
    NotifyConfig,
    SightingEvent,
    WebhookTarget,
)
from sightry_backend.notify.apprise_sender import AppriseSender
from sightry_backend.notify.notifier import Notifier, build_senders
from sightry_backend.notify.webhook import WebhookSender


def _event(n: int = 1) -> SightingEvent:
    return SightingEvent(
        sighting_id=f"s{n}",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.5,
        timestamp="2026-11-28T08:24:00+00:00",
    )


class _Recorder:
    def __init__(self, name: str, ok: bool = True, raises: bool = False) -> None:
        self.name = name
        self.ok = ok
        self.raises = raises
        self.events: list[str] = []

    def send(self, event: SightingEvent) -> bool:
        self.events.append(event.sighting_id)
        if self.raises:
            raise RuntimeError("boom")
        return self.ok


def test_process_pending_delivers_each_event_to_every_sender():
    a, b = _Recorder("a"), _Recorder("b")
    notifier = Notifier([a, b])
    notifier.handle(_event(1))
    notifier.handle(_event(2))
    assert notifier.process_pending() == 2
    assert a.events == ["s1", "s2"]
    assert b.events == ["s1", "s2"]
    assert notifier.sent == 4


def test_a_failing_sender_is_counted_and_does_not_stop_the_others():
    bad, good = _Recorder("bad", raises=True), _Recorder("good")
    notifier = Notifier([bad, good])
    notifier.handle(_event())
    notifier.process_pending()
    assert good.events == ["s1"]
    assert (notifier.sent, notifier.failed) == (1, 1)


def test_handle_without_senders_queues_nothing():
    notifier = Notifier([])
    notifier.handle(_event())
    assert notifier.process_pending() == 0


def test_started_notifier_delivers_in_the_background_and_stops():
    recorder = _Recorder("a")
    notifier = Notifier([recorder])
    notifier.start()
    notifier.handle(_event(9))
    deadline = time.monotonic() + 2.0
    while not recorder.events and time.monotonic() < deadline:
        time.sleep(0.02)
    notifier.stop()
    assert recorder.events == ["s9"]


def test_build_senders_makes_apprise_then_webhook_senders():
    config = NotifyConfig(
        apprise=[AppriseTarget(name="phone", url="ntfy://h/t")],
        webhooks=[WebhookTarget(name="n8n", url="http://n8n.local/hook")],
    )
    senders = build_senders(config)
    assert [type(s) for s in senders] == [AppriseSender, WebhookSender]
    assert [s.name for s in senders] == ["phone", "n8n"]
```

2. Replace the whole content of `backend/sightry_backend/notify/notifier.py` with exactly this content:

```python
"""Background delivery of sighting events to every configured sender."""

from __future__ import annotations

import logging
import queue
import threading

from ..contracts import NOTIFIER_QUEUE_SIZE, NotifyConfig, SenderPort, SightingEvent
from .apprise_sender import AppriseSender
from .webhook import WebhookSender

logger = logging.getLogger("sightry.notify")


class Notifier:
    def __init__(self, senders: list[SenderPort]) -> None:
        self.senders = list(senders)
        self.sent = 0
        self.failed = 0
        self._queue: queue.Queue[SightingEvent] = queue.Queue(maxsize=NOTIFIER_QUEUE_SIZE)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def handle(self, event: SightingEvent) -> None:
        if not self.senders:
            return
        try:
            self._queue.put_nowait(event)
        except queue.Full:
            logger.warning("notifier queue full; dropping event %s", event.sighting_id)

    def process_pending(self) -> int:
        processed = 0
        while True:
            try:
                event = self._queue.get_nowait()
            except queue.Empty:
                return processed
            self._deliver(event)
            processed += 1

    def start(self) -> None:
        if not self.senders or (self._thread is not None and self._thread.is_alive()):
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="sightry-notifier", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                event = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue
            self._deliver(event)

    def _deliver(self, event: SightingEvent) -> None:
        for sender in self.senders:
            try:
                ok = sender.send(event)
            except Exception:
                logger.exception("sender %s raised", getattr(sender, "name", "?"))
                ok = False
            if ok:
                self.sent += 1
            else:
                self.failed += 1


def build_senders(config: NotifyConfig) -> list[SenderPort]:
    senders: list[SenderPort] = [AppriseSender(target) for target in config.apprise]
    senders.extend(WebhookSender(target) for target in config.webhooks)
    return senders
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN events are pending THE SYSTEM SHALL deliver each one to every sender and return the event count (test: "test_process_pending_delivers_each_event_to_every_sender")
- IF a sender fails THEN THE SYSTEM SHALL count the failure and still call the other senders (test: "test_a_failing_sender_is_counted_and_does_not_stop_the_others")
- WHERE there are no senders THE SYSTEM SHALL queue nothing (test: "test_handle_without_senders_queues_nothing")
- WHILE the notifier thread runs THE SYSTEM SHALL deliver handled events in the background, and stop() SHALL end the thread (test: "test_started_notifier_delivers_in_the_background_and_stops")
- THE SYSTEM SHALL build one sender per target, Apprise senders first, then webhook senders (test: "test_build_senders_makes_apprise_then_webhook_senders")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T008`.
The last line must be `GATE PASS T008`. On `GATE FAIL T008 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not call a sender from `handle`; only the worker thread or `process_pending` call senders.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T008` prints `GATE PASS T008`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T008: Implement the background notifier and sender factory
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
