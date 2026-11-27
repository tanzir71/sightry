# S001: Publish a sighting event on every recorded alert

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S001 (seam), phase 2 |
| Depends on | T003 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S001: events -> api (wire-call): InMemoryEventBus, event_from_sighting |
| Requirements | R1 |

**Create:** `backend/tests/test_v02_alerts_events.py`

**Modify:** `backend/sightry_backend/main.py`

**Read only:** `backend/sightry_backend/events.py`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S001`):

1. `python -m pytest backend/tests/test_v02_alerts_events.py -p no:cacheprovider` -> exit 0, output contains `2 passed`
2. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
3. `python -m ruff check backend/sightry_backend/main.py backend/tests/test_v02_alerts_events.py` -> exit 0
4. `python -m ruff format --check backend/sightry_backend/main.py backend/tests/test_v02_alerts_events.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`create_app` owns one `InMemoryEventBus` at `app.state.event_bus`, and every `POST /alerts` publishes a `SightingEvent` carrying the person's display name.

## Context

Seam events -> api (wire-call). T003 built `InMemoryEventBus` and `event_from_sighting(sighting, person_name)`. T001 placed `# @seam:compose` and `# @seam:after-alert`. S002 and S003 reuse the local `event_bus` variable created here. `repo.get_person(person_id)` returns a `Person` (with `display_name`) or `None`.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
class EventBusPort(Protocol):
    """In-process publish/subscribe for SightingEvent. Implemented by events.InMemoryEventBus."""

    def publish(self, event: SightingEvent) -> int:
        """Deliver to every subscriber queue (dropping when a queue is full) and call every
        listener. Return the number of subscriber queues that received the event."""
```

From T003 (`backend/sightry_backend/events.py`): `class InMemoryEventBus` and `def event_from_sighting(sighting: Sighting, person_name: str) -> SightingEvent`.

## Touch list

### backend/sightry_backend/main.py (modify)

1. Anchor `    # @seam:compose` (inside `create_app`). Insert directly above it:

```python
    from .events import InMemoryEventBus, event_from_sighting

    event_bus = InMemoryEventBus()
    app.state.event_bus = event_bus
```

2. Anchor `        # @seam:after-alert` (inside `create_alert`). Insert directly above it:

```python
        person = repo.get_person(created.person_id)
        person_name = person.display_name if person else created.person_id
        event_bus.publish(event_from_sighting(created, person_name))
```

After, around the alert route:

```python
    @app.post("/alerts", response_model=Sighting, status_code=status.HTTP_201_CREATED)
    def create_alert(sighting: SightingCreate) -> Sighting:
        crop_path = _store_crop_if_enabled(sighting, resolved_settings)
        if crop_path is not None:
            sighting = sighting.model_copy(update={"crop_path": str(crop_path)})
        created = repo.create_sighting(sighting)
        person = repo.get_person(created.person_id)
        person_name = person.display_name if person else created.person_id
        event_bus.publish(event_from_sighting(created, person_name))
        # @seam:after-alert
        return created
```

## Steps

1. Create `backend/tests/test_v02_alerts_events.py` with exactly this content:

```python
from __future__ import annotations

import base64
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.main import create_app
from sightry_backend.models import PersonCreate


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


def test_posting_an_alert_publishes_a_sighting_event_with_the_person_name(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    person = app.state.repository.create_person(PersonCreate(display_name="Ada"))
    subscriber = app.state.event_bus.subscribe()
    response = client.post(
        "/alerts",
        json={
            "person_id": person.person_id,
            "camera_id": "front_door",
            "timestamp": "2026-11-28T08:24:00+00:00",
            "score": 0.86,
            "face_crop_jpg_base64": base64.b64encode(b"jpg").decode("ascii"),
        },
    )
    assert response.status_code == 201
    event = subscriber.get(timeout=1.0)
    assert event.sighting_id == response.json()["sighting_id"]
    assert event.person_name == "Ada"
    assert event.camera_id == "front_door"
    assert event.has_crop is False


def test_an_alert_for_an_unknown_person_uses_the_id_as_name(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    subscriber = app.state.event_bus.subscribe()
    client.post(
        "/alerts",
        json={
            "person_id": "ghost",
            "camera_id": "hall",
            "timestamp": "2026-11-28T08:24:00+00:00",
            "score": 0.5,
            "face_crop_jpg_base64": "eA==",
        },
    )
    assert subscriber.get(timeout=1.0).person_name == "ghost"
```

2. Apply every insertion in the Touch list to `backend/sightry_backend/main.py`. Keep every anchor line.

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN POST /alerts records a sighting for a known person THE SYSTEM SHALL publish a SightingEvent with that person's display name (test: "test_posting_an_alert_publishes_a_sighting_event_with_the_person_name")
- IF the person id is unknown THEN THE SYSTEM SHALL use the id as person_name (test: "test_an_alert_for_an_unknown_person_uses_the_id_as_name")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S001`.
The last line must be `GATE PASS S001`. On `GATE FAIL S001 <step>`, open the log the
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

- `verify.ps1 -Card S001` prints `GATE PASS S001`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S001: Publish a sighting event on every recorded alert
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
