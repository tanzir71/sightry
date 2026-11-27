# T006: Implement signed JSON webhooks

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T006 (build), phase 2 |
| Depends on | C1 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R3, R5 |

**Create:** `backend/tests/test_notify_webhook.py`

**Modify:** `backend/sightry_backend/notify/webhook.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T006`):

1. `python -m pytest backend/tests/test_notify_webhook.py -p no:cacheprovider` -> exit 0, output contains `6 passed`
2. `python -m ruff check backend/sightry_backend/notify/webhook.py backend/tests/test_notify_webhook.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/notify/webhook.py backend/tests/test_notify_webhook.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/notify/webhook.py` is implemented and `backend/tests/test_notify_webhook.py` passes (6 tests).

## Context

Phase 2, backend. One `WebhookSender` per `webhooks:` entry in notify.yaml; T008 builds them and calls `send` from the notifier thread. `httpx` is already a dependency. `send` looks up `httpx.post` at call time so S003's test can replace it.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
NOTIFY_TIMEOUT_SECONDS = 5.0
SIGNATURE_HEADER = "X-Sightry-Signature"
EVENT_HEADER = "X-Sightry-Event"

class WebhookTarget(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1)
    secret: str = ""
    attach_thumbnail: bool = False

    @field_validator("url")
    @classmethod
    def url_is_http(cls, value: str) -> str:
        if not (value.startswith("http://") or value.startswith("https://")):
            raise ValueError("webhook url must start with http:// or https://")
        return value

class SenderPort(Protocol):
    """One notification destination. Implemented by WebhookSender and AppriseSender."""

    name: str

    def send(self, event: SightingEvent) -> bool:
        """Deliver the event. Return True on success, False on any failure. Never raise."""
```

## Current state

`backend/sightry_backend/notify/webhook.py` is the stub from T001:

```python
"""Signed JSON webhooks. Implemented by card T006."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..contracts import SightingEvent, WebhookTarget


def sign_body(body: bytes, secret: str) -> str:
    raise NotImplementedError("T006")


def build_body(event: SightingEvent, attach_thumbnail: bool) -> bytes:
    raise NotImplementedError("T006")


class WebhookSender:
    def __init__(self, target: WebhookTarget, post: Callable[..., Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._post = post

    def send(self, event: SightingEvent) -> bool:
        raise NotImplementedError("T006")
```

## Steps

1. Create `backend/tests/test_notify_webhook.py` with exactly this content:

```python
from __future__ import annotations

import base64
import json

from sightry_backend.contracts import SightingEvent, WebhookTarget
from sightry_backend.notify.webhook import WebhookSender, build_body, sign_body


class _Response:
    def __init__(self, status_code: int) -> None:
        self.status_code = status_code


def _event(crop_path: str | None = None) -> SightingEvent:
    return SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.86,
        timestamp="2026-11-28T08:24:00+00:00",
        has_crop=crop_path is not None,
        crop_path=crop_path,
    )


def test_sign_body_matches_a_known_hmac_sha256_vector():
    assert sign_body(b"hello", "key") == (
        "sha256=9307b3b915efb5171ff14d8cb55fbcc798c6c0ef1456d66ded1a6aa723a58b7b"
    )


def test_build_body_is_compact_sorted_json_without_crop_path():
    body = build_body(_event("/nope.jpg"), attach_thumbnail=False)
    assert body.startswith(b'{"camera_id":"front_door",')
    assert b" " not in body.replace(b"Ada", b"")
    assert b"crop_path" not in body
    assert b"thumbnail" not in body


def test_build_body_attaches_the_crop_only_when_asked_and_present(tmp_path):
    crop = tmp_path / "crop.jpg"
    crop.write_bytes(b"jpg-bytes")
    data = json.loads(build_body(_event(str(crop)), attach_thumbnail=True))
    assert base64.b64decode(data["thumbnail_jpg_base64"]) == b"jpg-bytes"
    missing = json.loads(build_body(_event(str(tmp_path / "gone.jpg")), attach_thumbnail=True))
    assert "thumbnail_jpg_base64" not in missing


def test_send_posts_signed_json_and_reports_success():
    calls = []

    def post(url, content, headers, timeout):
        calls.append((url, content, headers, timeout))
        return _Response(204)

    target = WebhookTarget(name="n8n", url="http://n8n.local/hook", secret="key")
    assert WebhookSender(target, post=post).send(_event()) is True
    url, content, headers, timeout = calls[0]
    assert url == "http://n8n.local/hook"
    assert headers["Content-Type"] == "application/json"
    assert headers["X-Sightry-Event"] == "sighting"
    assert headers["X-Sightry-Signature"] == sign_body(content, "key")
    assert timeout == 5.0


def test_send_without_secret_has_no_signature_header():
    seen = {}

    def post(url, content, headers, timeout):
        seen.update(headers)
        return _Response(200)

    WebhookSender(WebhookTarget(name="x", url="https://x.test"), post=post).send(_event())
    assert "X-Sightry-Signature" not in seen


def test_send_returns_false_on_error_status_or_exception():
    target = WebhookTarget(name="x", url="https://x.test")
    assert WebhookSender(target, post=lambda *a, **k: _Response(500)).send(_event()) is False

    def boom(*args, **kwargs):
        raise OSError("down")

    assert WebhookSender(target, post=boom).send(_event()) is False
```

2. Replace the whole content of `backend/sightry_backend/notify/webhook.py` with exactly this content:

```python
"""Signed JSON webhooks."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from ..contracts import (
    EVENT_HEADER,
    NOTIFY_TIMEOUT_SECONDS,
    SIGNATURE_HEADER,
    SightingEvent,
    WebhookTarget,
)

logger = logging.getLogger("sightry.notify.webhook")


def sign_body(body: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def build_body(event: SightingEvent, attach_thumbnail: bool) -> bytes:
    payload: dict[str, Any] = event.model_dump(mode="json")
    if attach_thumbnail and event.crop_path and Path(event.crop_path).exists():
        payload["thumbnail_jpg_base64"] = base64.b64encode(
            Path(event.crop_path).read_bytes()
        ).decode("ascii")
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


class WebhookSender:
    def __init__(self, target: WebhookTarget, post: Callable[..., Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._post = post

    def send(self, event: SightingEvent) -> bool:
        body = build_body(event, self.target.attach_thumbnail)
        headers = {"Content-Type": "application/json", EVENT_HEADER: event.type}
        if self.target.secret:
            headers[SIGNATURE_HEADER] = sign_body(body, self.target.secret)
        post = self._post or httpx.post
        try:
            response = post(
                self.target.url, content=body, headers=headers, timeout=NOTIFY_TIMEOUT_SECONDS
            )
        except Exception:
            logger.exception("webhook %s failed", self.name)
            return False
        return 200 <= response.status_code < 300
```

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL sign a body as `sha256=` plus the HMAC-SHA256 hex digest (test: "test_sign_body_matches_a_known_hmac_sha256_vector")
- THE SYSTEM SHALL serialise the event as compact JSON with sorted keys and no crop_path (test: "test_build_body_is_compact_sorted_json_without_crop_path")
- WHERE attach_thumbnail is true and the crop file exists THE SYSTEM SHALL add thumbnail_jpg_base64 (test: "test_build_body_attaches_the_crop_only_when_asked_and_present")
- WHEN a webhook with a secret is sent THE SYSTEM SHALL POST JSON with the event and signature headers and return True on 2xx (test: "test_send_posts_signed_json_and_reports_success")
- WHERE the webhook has no secret THE SYSTEM SHALL omit X-Sightry-Signature (test: "test_send_without_secret_has_no_signature_header")
- IF the POST returns a non-2xx status or raises THEN THE SYSTEM SHALL return False (test: "test_send_returns_false_on_error_status_or_exception")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T006`.
The last line must be `GATE PASS T006`. On `GATE FAIL T006 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not use `requests` or `urllib`; use `httpx.post`.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T006` prints `GATE PASS T006`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T006: Implement signed JSON webhooks
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
