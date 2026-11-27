# C4: Phase 4 checkpoint: Sightry Web and the Pages site are complete

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C4 (checkpoint), phase 4 |
| Depends on | T018, T019, T020, T021, S005, T022 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `.github/workflows/pages.yml`, `backend/tests/test_site_paths.py`, `site/app/app.css`, `site/app/js/app.js`, `site/app/js/views/people.js`, `site/app/js/views/report.js`, `site/app/js/views/shell.js`, `site/app/js/views/watch.js`, `site/app/tests/app-imports.test.js`, `site/app/tests/views-flat.test.js`, `site/app/tests/views-people.test.js`, `site/app/tests/views-report.test.js`, `site/app/tests/views-shell.test.js`, `site/app/tests/views-watch.test.js`, `site/demo/index.html`, `site/index.html`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C4`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
4. `python scripts/fetch_web_assets.py` -> exit 0, output does not contain `mismatch`
5. `node --test --test-reporter=tap "site/app/tests/*.test.js"` -> exit 0, output contains `# pass 66`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

Everything passes together: the whole pytest suite, lint, the asset fetcher and all 66 Sightry Web tests.

## Phase summary

| Card | Delivered |
|---|---|
| T018 | renderTopbar, renderFirstRun, escapeHtml, full app.css |
| T019 | renderPeople |
| T020 | renderWatch |
| T021 | renderReport, views-flat test |
| S005 | app.js composition root |
| T022 | Relative site links, Web app link, GitHub Pages workflow |

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C4`.
The last line must be `GATE PASS C4`. On `GATE FAIL C4 <step>`, open the log the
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

- `verify.ps1 -Card C4` prints `GATE PASS C4`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C4: Phase 4 checkpoint: Sightry Web and the Pages site are complete
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
