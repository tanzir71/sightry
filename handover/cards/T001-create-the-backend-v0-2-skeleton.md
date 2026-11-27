# T001: Create the backend v0.2 skeleton: stubs, seam anchors and settings

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T001 (skeleton), phase 1 |
| Depends on | C0 |
| Effort | low |
| Budget | 10 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R1, R2, R3, R4, R5, R6 |

**Create:** `backend/sightry_backend/events.py`, `backend/sightry_backend/sse.py`, `backend/sightry_backend/notify/__init__.py`, `backend/sightry_backend/notify/config.py`, `backend/sightry_backend/notify/webhook.py`, `backend/sightry_backend/notify/apprise_sender.py`, `backend/sightry_backend/notify/notifier.py`, `backend/tests/test_v02_skeleton.py`

**Modify:** `backend/sightry_backend/main.py`, `backend/sightry_backend/config.py`, `pyproject.toml`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T001`):

1. `python -m pytest backend/tests/test_v02_skeleton.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
2. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
3. `python -m ruff check backend` -> exit 0
4. `python -m ruff format --check backend` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

Every v0.2 backend module exists as an importable stub, `main.py` carries the five `@seam:` anchors, `Settings` has `notify_config_path`, `apprise` is declared, and the whole suite stays green.

## Context

First card after the C0 baseline. Build cards T003-T008 fill in these stubs. Seam cards S001-S003 insert code at the anchors placed here. Nothing in this card changes runtime behaviour.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
SSE_KEEPALIVE_SECONDS = 15.0

Listener = Callable[[SightingEvent], None]

class NotifyConfig(BaseModel):
    """Contents of <data_dir>/notify.yaml. A missing file means an empty config."""

    apprise: list[AppriseTarget] = Field(default_factory=list)
    webhooks: list[WebhookTarget] = Field(default_factory=list)
```

The stubs also import `SightingEvent`, `EventBusPort`, `AppriseTarget`, `WebhookTarget` and `SenderPort` from the same file (all in 01-CONTRACTS.md).

## Current state

None of the stub files exist. `backend/sightry_backend/notify/` does not exist. `main.py`, `config.py` and `pyproject.toml` are the v0.1 versions; the exact lines to change are shown in the Steps.

## Steps

1. Create `backend/tests/test_v02_skeleton.py` with exactly this content:

```python
from __future__ import annotations

import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXPECTED = {
    "sightry_backend.events": ["InMemoryEventBus", "event_from_sighting"],
    "sightry_backend.sse": ["format_sse", "stream_events"],
    "sightry_backend.notify.config": ["load_notify_config"],
    "sightry_backend.notify.webhook": ["WebhookSender", "build_body", "sign_body"],
    "sightry_backend.notify.apprise_sender": ["AppriseSender", "format_message"],
    "sightry_backend.notify.notifier": ["Notifier", "build_senders"],
}

ANCHORS = [
    "# @seam:compose",
    "# @seam:after-alert",
    "# @seam:routes",
    "# @seam:lifespan-start",
    "# @seam:lifespan-stop",
]


def test_v02_modules_import_and_expose_their_names():
    for module_name, names in EXPECTED.items():
        module = importlib.import_module(module_name)
        for name in names:
            assert hasattr(module, name), f"{module_name}.{name}"


def test_main_has_every_seam_anchor_exactly_once():
    text = (ROOT / "backend" / "sightry_backend" / "main.py").read_text(encoding="utf-8")
    for anchor in ANCHORS:
        assert text.count(anchor) == 1, anchor


def test_settings_resolve_the_notify_path(tmp_path, monkeypatch):
    from sightry_backend.config import Settings

    monkeypatch.setenv("SIGHTRY_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("SIGHTRY_NOTIFY_PATH", raising=False)
    monkeypatch.delenv("AMBERMESH_NOTIFY_PATH", raising=False)
    assert Settings.from_env(testing=True).notify_config_path == tmp_path / "notify.yaml"


def test_apprise_is_a_declared_dependency():
    assert '"apprise>=1.9.0",' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
```

2. Create `backend/sightry_backend/events.py` with exactly this content:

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

3. Create `backend/sightry_backend/sse.py` with exactly this content:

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

4. Create `backend/sightry_backend/notify/__init__.py` with exactly this content:

```python
"""Notification layer: notify.yaml config, webhook and Apprise senders, background notifier."""
```

5. Create `backend/sightry_backend/notify/config.py` with exactly this content:

```python
"""Load <data_dir>/notify.yaml into a NotifyConfig. Implemented by card T005."""

from __future__ import annotations

from pathlib import Path

from ..contracts import NotifyConfig


def load_notify_config(path: Path) -> NotifyConfig:
    raise NotImplementedError("T005")
```

6. Create `backend/sightry_backend/notify/webhook.py` with exactly this content:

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

7. Create `backend/sightry_backend/notify/apprise_sender.py` with exactly this content:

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

8. Create `backend/sightry_backend/notify/notifier.py` with exactly this content:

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

9. Edit `backend/sightry_backend/main.py`. Make exactly these five insertions and change nothing else.

   a. In `create_app`, inside `lifespan`, insert the start anchor after the library scan start and the stop anchor after the library scan stop.

      Before:

```python
        app_instance.state.library_scan_service.start()
        try:
            yield
        finally:
            app_instance.state.library_scan_service.stop()
```

      After:

```python
        app_instance.state.library_scan_service.start()
        # @seam:lifespan-start
        try:
            yield
        finally:
            app_instance.state.library_scan_service.stop()
            # @seam:lifespan-stop
```

   b. Insert the compose anchor directly below `app.state.library_scan_service = library_scan_service`.

      Before:

```python
    app.state.library_scan_service = library_scan_service

    templates = Jinja2Templates(directory=str(PACKAGE_DIR / "templates"))
```

      After:

```python
    app.state.library_scan_service = library_scan_service
    # @seam:compose

    templates = Jinja2Templates(directory=str(PACKAGE_DIR / "templates"))
```

   c. In `create_alert` (route `POST /alerts`), name the created sighting and add the after-alert anchor.

      Before:

```python
        return repo.create_sighting(sighting)
```

      After:

```python
        created = repo.create_sighting(sighting)
        # @seam:after-alert
        return created
```

   d. Insert the routes anchor directly above the single line `    return app` at the end of `create_app`.

      Before:

```python
            ],
        }

    return app
```

      After:

```python
            ],
        }

    # @seam:routes
    return app
```

10. Edit `backend/sightry_backend/config.py`.

    a. In class `Settings`, add one field directly below `library_scan_interval_seconds: float = 30.0`:

```python
    notify_config_path: Path | None = None
```

    b. In `Settings.from_env`, add one keyword argument directly below the `library_scan_interval_seconds=...` line, formatted exactly like this:

```python
            notify_config_path=Path(
                _env("NOTIFY_PATH", str(data_dir / "notify.yaml"))
            ).expanduser(),
```

11. Edit `pyproject.toml`: in `[project] dependencies`, add `"apprise>=1.9.0",` as the first entry, directly above `"customtkinter>=5.2.2",`.

12. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL import every v0.2 backend module and expose its contract names (test: "test_v02_modules_import_and_expose_their_names")
- THE SYSTEM SHALL contain each of the five seam anchors exactly once in main.py (test: "test_main_has_every_seam_anchor_exactly_once")
- WHEN SIGHTRY_NOTIFY_PATH is unset THE SYSTEM SHALL resolve notify_config_path to <data_dir>/notify.yaml (test: "test_settings_resolve_the_notify_path")
- THE SYSTEM SHALL declare apprise>=1.9.0 as a dependency (test: "test_apprise_is_a_declared_dependency")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T001`.
The last line must be `GATE PASS T001`. On `GATE FAIL T001 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not implement any stub body; every stub keeps `raise NotImplementedError("T00x")`.
- Do not move, rename or reformat any other line of main.py or config.py.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T001` prints `GATE PASS T001`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T001: Create the backend v0.2 skeleton: stubs, seam anchors and settings
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
