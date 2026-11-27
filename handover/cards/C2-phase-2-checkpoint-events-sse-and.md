# C2: Phase 2 checkpoint: events, SSE and notifications are wired

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C2 (checkpoint), phase 2 |
| Depends on | T003, T004, T005, T006, T007, T008, S001, S002, S003 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/sightry_backend/events.py`, `backend/sightry_backend/main.py`, `backend/sightry_backend/notify/apprise_sender.py`, `backend/sightry_backend/notify/config.py`, `backend/sightry_backend/notify/notifier.py`, `backend/sightry_backend/notify/webhook.py`, `backend/sightry_backend/sse.py`, `backend/tests/test_events.py`, `backend/tests/test_notifier.py`, `backend/tests/test_notify_apprise.py`, `backend/tests/test_notify_config.py`, `backend/tests/test_notify_webhook.py`, `backend/tests/test_sse.py`, `backend/tests/test_v02_alerts_events.py`, `backend/tests/test_v02_notify_wiring.py`, `backend/tests/test_v02_sse_route.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C2`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The whole backend suite (v0.1 tests plus every v0.2 test) and lint pass together.

## Phase summary

| Card | Delivered |
|---|---|
| T003 | InMemoryEventBus, event_from_sighting |
| T004 | format_sse, stream_events |
| T005 | load_notify_config |
| T006 | sign_body, build_body, WebhookSender |
| T007 | format_message, AppriseSender |
| T008 | Notifier, build_senders |
| S001 | POST /alerts publishes a SightingEvent |
| S002 | GET /api/events/stream |
| S003 | notify.yaml loaded, notifier started in the lifespan |

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C2`.
The last line must be `GATE PASS C2`. On `GATE FAIL C2 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

If a gate fails, fix code only inside the files listed under Modify in the scope block (the files this phase created or changed), and only to make an existing test pass as written. If the fix needs any other file, a contract change, or a test change, STOP and write a BLOCKED entry.

## Do NOT

- Do not add features, refactor, or change behaviour that already passes.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card C2` prints `GATE PASS C2`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C2: Phase 2 checkpoint: events, SSE and notifications are wired
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
