# C120: Phase 8 checkpoint: Sightry Web matches the Figma web app page

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C120 (checkpoint), phase 8 |
| Depends on | T120, T121, T122, T123, T124, T125, T126, S102 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/tests/test_web_app_style.py`, `site/app/app.css`, `site/app/index.html`, `site/app/js/app.js`, `site/app/js/quality.js`, `site/app/js/report.js`, `site/app/js/views/people.js`, `site/app/js/views/report.js`, `site/app/js/views/shell.js`, `site/app/js/views/watch.js`, `site/app/tests/app-imports.test.js`, `site/app/tests/quality.test.js`, `site/app/tests/report.test.js`, `site/app/tests/views-flat.test.js`, `site/app/tests/views-people.test.js`, `site/app/tests/views-report.test.js`, `site/app/tests/views-shell.test.js`, `site/app/tests/views-watch.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C120`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
4. `node --test --test-reporter=tap "site/app/tests/*.test.js"` -> exit 0, output contains `# pass 79`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

Every gate below passes, proving phase 8 is complete and the repo is green.

## Phase summary

T120 added `quality.js`; T121 added `camera` to reports; T122-T125 restyled the four view modules; T126 rewrote `app.css`; S102 recomposed `app.js` and `index.html`. Manual smoke (optional, for the user): serve `site/` with `python -m http.server 8765 --directory site` and open http://localhost:8765/app/ in Chrome; the first-run screen lists three assets, then the pill reads 0 requests.

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C120`.
The last line must be `GATE PASS C120`. On `GATE FAIL C120 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

Only files listed in this card's scope block (the files this phase's cards created or modified). A failure almost always means one of them differs from the content its card gave: open that card in `handover/cards/`, compare, and copy the card's content again. If the cause is outside these files, or a contract looks wrong, write a BLOCKED entry and stop.

## Do NOT

- Do not change a test to make it pass.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card C120` prints `GATE PASS C120`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C120: Phase 8 checkpoint: Sightry Web matches the Figma web app page
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
