# C110: Phase 7 checkpoint: the landing page matches the Figma page

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C110 (checkpoint), phase 7 |
| Depends on | T111, T112, T113, T114, T115, T116 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/tests/test_landing.py`, `backend/tests/test_site_paths.py`, `site/index.html`, `site/landing.css`, `site/main.js`, `site/styles.css`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C110`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
4. `node --test --test-reporter=tap "site/app/tests/*.test.js"` -> exit 0, output contains `# pass 66`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

Every gate below passes, proving phase 7 is complete and the repo is green.

## Phase summary

T110 built the landing shell and removed `site/styles.css`; T111-T116 filled the hero, works-with, privacy, try, ways, alerts, accuracy, compare, scope and FAQ sections and wrote `site/main.js`. Manual smoke (optional, for the user): open `site/index.html` in a browser at full width and at 390 px.

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C110`.
The last line must be `GATE PASS C110`. On `GATE FAIL C110 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card C110` prints `GATE PASS C110`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C110: Phase 7 checkpoint: the landing page matches the Figma page
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
