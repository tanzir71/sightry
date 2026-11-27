# T005: Load notify.yaml into a NotifyConfig

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T005 (build), phase 2 |
| Depends on | C1 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R3, R4, R5 |

**Create:** `backend/tests/test_notify_config.py`

**Modify:** `backend/sightry_backend/notify/config.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T005`):

1. `python -m pytest backend/tests/test_notify_config.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
2. `python -m ruff check backend/sightry_backend/notify/config.py backend/tests/test_notify_config.py` -> exit 0
3. `python -m ruff format --check backend/sightry_backend/notify/config.py backend/tests/test_notify_config.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/sightry_backend/notify/config.py` is implemented and `backend/tests/test_notify_config.py` passes (5 tests).

## Context

Phase 2, backend. S003 calls `load_notify_config(<data_dir>/notify.yaml)` once in `create_app` and catches `ValueError`. PyYAML is already a dependency (`import yaml`).

## Contracts (do not modify)

```python
# backend/sightry_backend/contracts.py
class AppriseTarget(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1)
    attach_thumbnail: bool = False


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

class NotifyConfig(BaseModel):
    """Contents of <data_dir>/notify.yaml. A missing file means an empty config."""

    apprise: list[AppriseTarget] = Field(default_factory=list)
    webhooks: list[WebhookTarget] = Field(default_factory=list)
```

## Current state

`backend/sightry_backend/notify/config.py` is the stub from T001:

```python
"""Load <data_dir>/notify.yaml into a NotifyConfig. Implemented by card T005."""

from __future__ import annotations

from pathlib import Path

from ..contracts import NotifyConfig


def load_notify_config(path: Path) -> NotifyConfig:
    raise NotImplementedError("T005")
```

## Steps

1. Create `backend/tests/test_notify_config.py` with exactly this content:

```python
from __future__ import annotations

import pytest
from sightry_backend.contracts import NotifyConfig
from sightry_backend.notify.config import load_notify_config


def test_missing_file_gives_an_empty_config(tmp_path):
    assert load_notify_config(tmp_path / "notify.yaml") == NotifyConfig()


def test_empty_file_gives_an_empty_config(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("", encoding="utf-8")
    assert load_notify_config(path) == NotifyConfig()


def test_reads_apprise_and_webhook_targets(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text(
        "apprise:\n"
        "  - name: phone\n"
        "    url: ntfy://ntfy.local/sightry\n"
        "webhooks:\n"
        "  - name: n8n\n"
        "    url: http://n8n.local/webhook/sightry\n"
        "    secret: s3cret\n"
        "    attach_thumbnail: true\n",
        encoding="utf-8",
    )
    config = load_notify_config(path)
    assert [t.name for t in config.apprise] == ["phone"]
    assert config.apprise[0].attach_thumbnail is False
    assert config.webhooks[0].secret == "s3cret"
    assert config.webhooks[0].attach_thumbnail is True


def test_rejects_a_webhook_without_http_scheme(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("webhooks:\n  - name: bad\n    url: ftp://x\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_notify_config(path)


def test_rejects_a_file_that_is_not_a_mapping(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("- just\n- a list\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must contain a mapping"):
        load_notify_config(path)
```

2. Replace the whole content of `backend/sightry_backend/notify/config.py` with exactly this content:

```python
"""Load <data_dir>/notify.yaml into a NotifyConfig."""

from __future__ import annotations

from pathlib import Path

import yaml

from ..contracts import NotifyConfig


def load_notify_config(path: Path) -> NotifyConfig:
    if not path.exists():
        return NotifyConfig()
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data is None:
        return NotifyConfig()
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a mapping with 'apprise' and 'webhooks' lists")
    return NotifyConfig.model_validate(data)
```

3. Run the gate (see Verify).

## Acceptance criteria

- IF notify.yaml does not exist THEN THE SYSTEM SHALL return an empty NotifyConfig (test: "test_missing_file_gives_an_empty_config")
- IF notify.yaml is empty THEN THE SYSTEM SHALL return an empty NotifyConfig (test: "test_empty_file_gives_an_empty_config")
- WHEN notify.yaml lists apprise and webhooks entries THE SYSTEM SHALL return them as typed targets (test: "test_reads_apprise_and_webhook_targets")
- IF a webhook url does not start with http:// or https:// THEN THE SYSTEM SHALL raise ValueError (test: "test_rejects_a_webhook_without_http_scheme")
- IF notify.yaml is not a mapping THEN THE SYSTEM SHALL raise ValueError naming the expected lists (test: "test_rejects_a_file_that_is_not_a_mapping")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T005`.
The last line must be `GATE PASS T005`. On `GATE FAIL T005 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not catch the pydantic `ValidationError` here; it is a `ValueError` and S003 handles it.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T005` prints `GATE PASS T005`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T005: Load notify.yaml into a NotifyConfig
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
