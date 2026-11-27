# C0: Baseline: the existing test suite and lint pass

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C0 (checkpoint), phase 0 |
| Depends on | F001 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/tests/test_spec_completion_backend.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C0`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

Prove the repo is green before any v0.2 card runs: the whole pytest suite, `ruff check` and `ruff format --check` on `backend client scripts` pass.

## Phase summary

| Card | Delivered |
|---|---|
| (none) | Existing Sightry v0.1 backend, client, dashboard and site, plus the two planner contract files |

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C0`.
The last line must be `GATE PASS C0`. On `GATE FAIL C0 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

None. This card changes no file. If any gate fails, write a BLOCKED entry that quotes the failing test names or lint lines and stop. Typical causes are environment problems (missing Python 3.11+, `pip install -e ".[dev]"` not run, tkinter missing).

## Do NOT

- Do not change any file to make the baseline pass.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card C0` prints `GATE PASS C0`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C0: Baseline: the existing test suite and lint pass
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
