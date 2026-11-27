# S003: Compose notify.yaml and the notifier into the app lifespan

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S003 (seam), phase 2 |
| Depends on | T005, T008, S002 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S003: notify -> api (compose): load_notify_config, Notifier, build_senders |
| Requirements | R3, R4, R5, R6 |

**Create:** `backend/tests/test_v02_notify_wiring.py`

**Modify:** `backend/sightry_backend/main.py`

**Read only:** `backend/sightry_backend/notify/config.py`, `backend/sightry_backend/notify/notifier.py`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S003`):

1. `python -m pytest backend/tests/test_v02_notify_wiring.py -p no:cacheprovider` -> exit 0, output contains `3 passed`
2. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
3. `python -m ruff check backend/sightry_backend/main.py backend/tests/test_v02_notify_wiring.py` -> exit 0
4. `python -m ruff format --check backend/sightry_backend/main.py backend/tests/test_v02_notify_wiring.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`create_app` loads `<data_dir>/notify.yaml` (or `settings.notify_config_path`), builds every sender, subscribes `Notifier.handle` to the event bus and runs the notifier thread for the app's lifetime; a broken file is ignored with a warning.

## Context

Seam notify -> api (compose). T005 built `load_notify_config`, T008 built `Notifier` and `build_senders`, S001 created `event_bus`, T001 added `Settings.notify_config_path`. This is the last backend card before checkpoint C2.

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
NOTIFY_FILE_NAME = "notify.yaml"

class NotifyConfig(BaseModel):
    """Contents of <data_dir>/notify.yaml. A missing file means an empty config."""

    apprise: list[AppriseTarget] = Field(default_factory=list)
    webhooks: list[WebhookTarget] = Field(default_factory=list)
```

From T005: `def load_notify_config(path: Path) -> NotifyConfig` (raises `ValueError` on a malformed file).
From T008: `class Notifier(senders)` with `handle(event)`, `process_pending() -> int`, `start()`, `stop()`, attribute `senders`; `def build_senders(config: NotifyConfig) -> list[SenderPort]`.

## Touch list

### backend/sightry_backend/main.py (modify)

1. Anchor `    # @seam:compose`. Insert directly above it (below the S001 lines, which stay where they are):

```python
    from .contracts import NOTIFY_FILE_NAME, NotifyConfig
    from .notify.config import load_notify_config
    from .notify.notifier import Notifier, build_senders

    notify_path = resolved_settings.notify_config_path or (
        resolved_settings.data_dir / NOTIFY_FILE_NAME
    )
    app.state.notify_warning = None
    try:
        notify_config = load_notify_config(notify_path)
    except ValueError as error:
        notify_config = NotifyConfig()
        app.state.notify_warning = f"notify.yaml ignored: {error}"
    notifier = Notifier(build_senders(notify_config))
    event_bus.add_listener(notifier.handle)
    app.state.notifier = notifier
```

2. Anchor `        # @seam:lifespan-start`. Insert directly above it:

```python
        app_instance.state.notifier.start()
```

3. Anchor `            # @seam:lifespan-stop`. Insert directly above it:

```python
            app_instance.state.notifier.stop()
```

After, the lifespan:

```python
    @asynccontextmanager
    async def lifespan(app_instance: FastAPI) -> AsyncIterator[None]:
        app_instance.state.library_scan_service.start()
        app_instance.state.notifier.start()
        # @seam:lifespan-start
        try:
            yield
        finally:
            app_instance.state.library_scan_service.stop()
            app_instance.state.notifier.stop()
            # @seam:lifespan-stop
```

`lifespan` reads `app_instance.state.notifier` when the app starts, after this compose code has run, so the order is safe.

## Steps

1. Create `backend/tests/test_v02_notify_wiring.py` with exactly this content:

```python
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.main import create_app
from sightry_backend.models import PersonCreate
from sightry_backend.notify import webhook
from sightry_backend.notify.webhook import sign_body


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


class _Response:
    status_code = 200


def _alert(person_id: str) -> dict:
    return {
        "person_id": person_id,
        "camera_id": "front_door",
        "timestamp": "2026-11-28T08:24:00+00:00",
        "score": 0.86,
        "face_crop_jpg_base64": "eA==",
    }


def test_an_alert_is_sent_to_the_configured_webhook(tmp_path, monkeypatch):
    (tmp_path / "notify.yaml").write_text(
        "webhooks:\n  - name: n8n\n    url: http://n8n.local/hook\n    secret: key\n",
        encoding="utf-8",
    )
    calls = []

    def fake_post(url, content, headers, timeout):
        calls.append((url, content, headers))
        return _Response()

    monkeypatch.setattr(webhook.httpx, "post", fake_post)
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    person = app.state.repository.create_person(PersonCreate(display_name="Ada"))
    client.post("/alerts", json=_alert(person.person_id))
    assert app.state.notifier.process_pending() == 1
    url, content, headers = calls[0]
    assert url == "http://n8n.local/hook"
    assert b'"person_name":"Ada"' in content
    assert headers["X-Sightry-Signature"] == sign_body(content, "key")


def test_a_broken_notify_file_is_ignored_with_a_warning(tmp_path):
    (tmp_path / "notify.yaml").write_text("- not a mapping\n", encoding="utf-8")
    app = create_app(settings=_settings(tmp_path))
    assert app.state.notifier.senders == []
    assert app.state.notify_warning.startswith("notify.yaml ignored:")


def test_without_a_notify_file_nothing_is_queued(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    client.post("/alerts", json=_alert("ghost"))
    assert app.state.notifier.process_pending() == 0
```

2. Apply every insertion in the Touch list to `backend/sightry_backend/main.py`. Keep every anchor line.

3. Run the gate (see Verify).

## Acceptance criteria

- WHERE notify.yaml lists a webhook with a secret THE SYSTEM SHALL POST each alert to it with a valid X-Sightry-Signature (test: "test_an_alert_is_sent_to_the_configured_webhook")
- IF notify.yaml is malformed THEN THE SYSTEM SHALL start with no senders and set notify_warning (test: "test_a_broken_notify_file_is_ignored_with_a_warning")
- WHERE there is no notify.yaml THE SYSTEM SHALL queue nothing (test: "test_without_a_notify_file_nothing_is_queued")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S003`.
The last line must be `GATE PASS S003`. On `GATE FAIL S003 <step>`, open the log the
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

- `verify.ps1 -Card S003` prints `GATE PASS S003`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S003: Compose notify.yaml and the notifier into the app lifespan
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
