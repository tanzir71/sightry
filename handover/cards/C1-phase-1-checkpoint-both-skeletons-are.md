# C1: Phase 1 checkpoint: both skeletons are green

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C1 (checkpoint), phase 1 |
| Depends on | T001, T002 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `.gitignore`, `backend/sightry_backend/config.py`, `backend/sightry_backend/events.py`, `backend/sightry_backend/main.py`, `backend/sightry_backend/notify/__init__.py`, `backend/sightry_backend/notify/apprise_sender.py`, `backend/sightry_backend/notify/config.py`, `backend/sightry_backend/notify/notifier.py`, `backend/sightry_backend/notify/webhook.py`, `backend/sightry_backend/sse.py`, `backend/tests/test_v02_skeleton.py`, `pyproject.toml`, `site/app/app.css`, `site/app/index.html`, `site/app/js/align.js`, `site/app/js/app.js`, `site/app/js/decode.js`, `site/app/js/match.js`, `site/app/js/pipeline.js`, `site/app/js/preprocess.js`, `site/app/js/report.js`, `site/app/js/runtime.js`, `site/app/js/store.js`, `site/app/js/views/people.js`, `site/app/js/views/report.js`, `site/app/js/views/shell.js`, `site/app/js/views/watch.js`, `site/app/package.json`, `site/app/tests/skeleton.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C1`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
4. `node --test --test-reporter=tap site/app/tests/skeleton.test.js` -> exit 0, output contains `# pass 2`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

The full backend suite, lint and the web skeleton test pass together.

## Phase summary

| Card | Delivered |
|---|---|
| T001 | Backend stubs, five seam anchors, Settings.notify_config_path, apprise dependency |
| T002 | Sightry Web page, stylesheet placeholder, module stubs, skeleton test |

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C1`.
The last line must be `GATE PASS C1`. On `GATE FAIL C1 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

If a gate fails, fix code only inside the files listed under Modify in the scope block, and only to make an existing test pass as written. Anything else: STOP and write a BLOCKED entry.

## Do NOT

- Do not implement stubs or add features.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card C1` prints `GATE PASS C1`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C1: Phase 1 checkpoint: both skeletons are green
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
