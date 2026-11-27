# S002: Register the SSE route GET /api/events/stream

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S002 (seam), phase 2 |
| Depends on | T004, S001 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S002: sse -> api (register): stream_events |
| Requirements | R2 |

**Create:** `backend/tests/test_v02_sse_route.py`

**Modify:** `backend/sightry_backend/main.py`

**Read only:** `backend/sightry_backend/sse.py`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S002`):

1. `python -m pytest backend/tests/test_v02_sse_route.py -p no:cacheprovider` -> exit 0, output contains `1 passed`
2. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
3. `python -m ruff check backend/sightry_backend/main.py backend/tests/test_v02_sse_route.py` -> exit 0
4. `python -m ruff format --check backend/sightry_backend/main.py backend/tests/test_v02_sse_route.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`GET /api/events/stream` streams every published `SightingEvent` as Server-Sent Events, starting with a keep-alive comment; `?limit=N` closes the stream after N events (used by tests).

## Context

Seam sse -> api (register). T004 built `stream_events(bus, *, keepalive_seconds, limit)`. S001 created `event_bus` inside `create_app`. The route function is sync, so Starlette iterates the generator in a worker thread.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
SSE_ROUTE = "/api/events/stream"

SSE_MEDIA_TYPE = "text/event-stream"
```

From T004 (`backend/sightry_backend/sse.py`): `def stream_events(bus: EventBusPort, *, keepalive_seconds: float = SSE_KEEPALIVE_SECONDS, limit: int | None = None) -> Iterator[str]`.

## Touch list

### backend/sightry_backend/main.py (modify)

1. Anchor `    # @seam:routes` (the line directly above `    return app`). Insert directly above it:

```python
    from fastapi.responses import StreamingResponse

    from .contracts import SSE_MEDIA_TYPE, SSE_ROUTE
    from .sse import stream_events

    @app.get(SSE_ROUTE)
    def events_stream(limit: int | None = None) -> StreamingResponse:
        return StreamingResponse(stream_events(event_bus, limit=limit), media_type=SSE_MEDIA_TYPE)
```

After, at the end of `create_app`:

```python
    from fastapi.responses import StreamingResponse

    from .contracts import SSE_MEDIA_TYPE, SSE_ROUTE
    from .sse import stream_events

    @app.get(SSE_ROUTE)
    def events_stream(limit: int | None = None) -> StreamingResponse:
        return StreamingResponse(stream_events(event_bus, limit=limit), media_type=SSE_MEDIA_TYPE)

    # @seam:routes
    return app
```

`event_bus` is the local variable S001 created at `# @seam:compose`.

## Steps

1. Create `backend/tests/test_v02_sse_route.py` with exactly this content:

```python
from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.contracts import SSE_ROUTE, SightingEvent
from sightry_backend.main import create_app


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        data_dir=tmp_path,
        database_path=tmp_path / "sightry.sqlite3",
        library_dir=tmp_path / "library",
        sightings_dir=tmp_path / "sightings",
        camera_config_path=tmp_path / "cameras.yaml",
        repository_mode="memory",
        embedder="mock",
        model_dir=tmp_path / "models",
        host="127.0.0.1",
        port=8420,
        match_threshold=0.45,
        cooldown_seconds=60,
        store_crops=False,
    )


def test_event_stream_delivers_a_published_event_as_sse(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    event = SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.86,
        timestamp="2026-11-28T08:24:00+00:00",
    )
    done = threading.Event()

    def publish_until_done() -> None:
        deadline = time.monotonic() + 5.0
        while not done.is_set() and time.monotonic() < deadline:
            app.state.event_bus.publish(event)
            time.sleep(0.05)

    worker = threading.Thread(target=publish_until_done, daemon=True)
    worker.start()
    with client.stream("GET", f"{SSE_ROUTE}?limit=1") as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())
    done.set()
    worker.join(timeout=2.0)
    assert body.startswith(": keep-alive\n\n")
    data_line = next(line for line in body.splitlines() if line.startswith("data: "))
    assert json.loads(data_line[len("data: ") :])["person_name"] == "Ada"
    assert "event: sighting" in body
```

2. Apply every insertion in the Touch list to `backend/sightry_backend/main.py`. Keep every anchor line.

3. Run the gate (see Verify).

## Acceptance criteria

- WHILE a client reads GET /api/events/stream?limit=1 THE SYSTEM SHALL send a keep-alive comment and then the published event as `event: sighting` (test: "test_event_stream_delivers_a_published_event_as_sse")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S002`.
The last line must be `GATE PASS S002`. On `GATE FAIL S002 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not add imports at the top of main.py. Each seam imports what it uses inside `create_app`, so the file stays import-sorted and lint-clean.
- Do not remove or move any `# @seam:` anchor line.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card S002` prints `GATE PASS S002`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S002: Register the SSE route GET /api/events/stream
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
