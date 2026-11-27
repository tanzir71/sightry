# C3: Phase 3 checkpoint: the web core runs on real models

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C3 (checkpoint), phase 3 |
| Depends on | T009, T010, T011, T012, T013, T014, T015, T016, T017, S004 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/tests/test_fetch_web_assets.py`, `scripts/fetch_web_assets.py`, `site/app/js/align.js`, `site/app/js/decode.js`, `site/app/js/match.js`, `site/app/js/pipeline.js`, `site/app/js/preprocess.js`, `site/app/js/report.js`, `site/app/js/runtime.js`, `site/app/js/store.js`, `site/app/tests/align.test.js`, `site/app/tests/decode.test.js`, `site/app/tests/match.test.js`, `site/app/tests/pipeline.test.js`, `site/app/tests/preprocess.test.js`, `site/app/tests/report.test.js`, `site/app/tests/runtime.test.js`, `site/app/tests/smoke-models.test.js`, `site/app/tests/store.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C3`):

1. `python scripts/fetch_web_assets.py` -> exit 0, output does not contain `mismatch`
2. `node --test --test-reporter=tap site/app/tests/skeleton.test.js site/app/tests/decode.test.js site/app/tests/preprocess.test.js site/app/tests/align.test.js site/app/tests/match.test.js site/app/tests/store.test.js site/app/tests/report.test.js site/app/tests/runtime.test.js site/app/tests/pipeline.test.js site/app/tests/smoke-models.test.js` -> exit 0, output contains `# pass 45`, output contains `# fail 0`
3. `python -m pytest backend/tests/test_fetch_web_assets.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
4. `python -m ruff check scripts/fetch_web_assets.py backend/tests/test_fetch_web_assets.py` -> exit 0
5. `python -m ruff format --check scripts/fetch_web_assets.py backend/tests/test_fetch_web_assets.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

Every web core test, the real-model smoke test and the asset fetcher tests pass together (45 Node tests, 5 pytest tests).

## Phase summary

| Card | Delivered |
|---|---|
| T009 | scripts/fetch_web_assets.py (pinned, hash-checked) |
| T010 | decodeYunet, nms |
| T011 | letterboxScale, toBgrPlanes, toRgbPlanes, scaleDetection |
| T012 | similarityTransform, l2normalize |
| T013 | cosine, bestMatch, createAlertGate |
| T014 | createMemoryBackend, createIdbBackend, createLibrary |
| T015 | buildReport, parseReport |
| T016 | loadRuntime, createRequestCounter |
| T017 | createPipeline |
| S004 | Real runtime + models smoke test |

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C3`.
The last line must be `GATE PASS C3`. On `GATE FAIL C3 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

If a gate fails, fix code only inside the files listed under Modify in the scope block, and only to make an existing test pass as written. If the fix needs any other file, a contract change, or a test change, STOP and write a BLOCKED entry.

## Do NOT

- Do not add features, refactor, or change behaviour that already passes.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card C3` prints `GATE PASS C3`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C3: Phase 3 checkpoint: the web core runs on real models
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
