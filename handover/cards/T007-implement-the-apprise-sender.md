# T007: Implement the Apprise sender

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T007 (build), phase 2 |
| Depends on | C1 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R4, R5 |

**Create:** `backend/tests/test_notify_apprise.py`

**Modify:** `backend/sightry_backend/notify/apprise_sender.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T007`):

1. `python -m pytest backend/tests/test_notify_apprise.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
2. `python -m ruff check backend/sightry_backend/notify/apprise_sender.py backend/tests/test_notify_apprise.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/notify/apprise_sender.py backend/tests/test_notify_apprise.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/notify/apprise_sender.py` is implemented and `backend/tests/test_notify_apprise.py` passes (4 tests).

## Context

Phase 2, backend. One `AppriseSender` per `apprise:` entry in notify.yaml. `apprise` is imported lazily inside `_default_factory`, so the tests (which inject a fake factory) run even before `pip install` picks up the new dependency.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
NOTIFICATION_TITLE = "Sightry"

class AppriseTarget(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1)
    attach_thumbnail: bool = False

class SenderPort(Protocol):
    """One notification destination. Implemented by WebhookSender and AppriseSender."""

    name: str

    def send(self, event: SightingEvent) -> bool:
        """Deliver the event. Return True on success, False on any failure. Never raise."""
```

## Current state

`backend/sightry_backend/notify/apprise_sender.py` is the stub from T001:

```python
"""Apprise notifications. Implemented by card T007."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..contracts import AppriseTarget, SightingEvent


def format_message(event: SightingEvent) -> tuple[str, str]:
    raise NotImplementedError("T007")


class AppriseSender:
    def __init__(self, target: AppriseTarget, factory: Callable[[], Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._factory = factory

    def send(self, event: SightingEvent) -> bool:
        raise NotImplementedError("T007")
```

## Steps

1. Create `backend/tests/test_notify_apprise.py` with exactly this content:

```python
from __future__ import annotations

from sightry_backend.contracts import AppriseTarget, SightingEvent
from sightry_backend.notify.apprise_sender import AppriseSender, format_message


def _event(crop_path: str | None = None) -> SightingEvent:
    return SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.8634,
        timestamp="2026-11-28T08:24:00+00:00",
        crop_path=crop_path,
    )


class _FakeApprise:
    def __init__(self, result: bool = True) -> None:
        self.urls: list[str] = []
        self.calls: list[dict] = []
        self.result = result

    def add(self, url: str) -> None:
        self.urls.append(url)

    def notify(self, title: str, body: str, attach: str | None = None) -> bool:
        self.calls.append({"title": title, "body": body, "attach": attach})
        return self.result


def test_format_message_is_text_only():
    assert format_message(_event()) == ("Sightry", "Ada seen at front_door · score 0.86")


def test_send_adds_the_url_and_notifies_without_attachment_by_default(tmp_path):
    crop = tmp_path / "c.jpg"
    crop.write_bytes(b"x")
    fake = _FakeApprise()
    sender = AppriseSender(AppriseTarget(name="phone", url="ntfy://h/t"), factory=lambda: fake)
    assert sender.send(_event(str(crop))) is True
    assert fake.urls == ["ntfy://h/t"]
    assert fake.calls[0]["attach"] is None


def test_send_attaches_the_crop_when_opted_in(tmp_path):
    crop = tmp_path / "c.jpg"
    crop.write_bytes(b"x")
    fake = _FakeApprise()
    target = AppriseTarget(name="phone", url="ntfy://h/t", attach_thumbnail=True)
    AppriseSender(target, factory=lambda: fake).send(_event(str(crop)))
    assert fake.calls[0]["attach"] == str(crop)


def test_send_returns_false_when_apprise_fails_or_raises():
    target = AppriseTarget(name="phone", url="ntfy://h/t")
    assert AppriseSender(target, factory=lambda: _FakeApprise(result=False)).send(_event()) is False

    def boom():
        raise RuntimeError("no apprise")

    assert AppriseSender(target, factory=boom).send(_event()) is False
```

2. Replace the whole content of `backend/sightry_backend/notify/apprise_sender.py` with exactly this content:

```python
"""Apprise notifications (ntfy, Gotify, Pushover, Telegram, Discord, email, ...)."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..contracts import NOTIFICATION_TITLE, AppriseTarget, SightingEvent

logger = logging.getLogger("sightry.notify.apprise")


def format_message(event: SightingEvent) -> tuple[str, str]:
    body = f"{event.person_name} seen at {event.camera_id} · score {event.score:.2f}"
    return NOTIFICATION_TITLE, body


def _default_factory() -> Any:
    import apprise

    return apprise.Apprise()


class AppriseSender:
    def __init__(self, target: AppriseTarget, factory: Callable[[], Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._factory = factory

    def send(self, event: SightingEvent) -> bool:
        factory = self._factory or _default_factory
        attach = None
        if self.target.attach_thumbnail and event.crop_path and Path(event.crop_path).exists():
            attach = event.crop_path
        title, body = format_message(event)
        try:
            client = factory()
            client.add(self.target.url)
            return bool(client.notify(title=title, body=body, attach=attach))
        except Exception:
            logger.exception("apprise target %s failed", self.name)
            return False
```

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL format the notification as title Sightry and `<name> seen at <camera> · score <s>` (test: "test_format_message_is_text_only")
- WHEN an Apprise target is sent THE SYSTEM SHALL add its URL and notify with no attachment by default (test: "test_send_adds_the_url_and_notifies_without_attachment_by_default")
- WHERE attach_thumbnail is true and the crop exists THE SYSTEM SHALL attach the crop path (test: "test_send_attaches_the_crop_when_opted_in")
- IF Apprise returns False or raises THEN THE SYSTEM SHALL return False (test: "test_send_returns_false_when_apprise_fails_or_raises")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T007`.
The last line must be `GATE PASS T007`. On `GATE FAIL T007 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not import `apprise` at module level.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T007` prints `GATE PASS T007`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T007: Implement the Apprise sender
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
