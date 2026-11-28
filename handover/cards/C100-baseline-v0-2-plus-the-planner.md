# C100: Baseline: v0.2 plus the planner's design assets are green

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | C100 (checkpoint), phase 5 |
| Depends on | C4 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** none

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C100`):

1. `python -m pytest -p no:cacheprovider` -> exit 0, output contains ` passed`
2. `python -m ruff check backend client scripts` -> exit 0
3. `python -m ruff format --check backend client scripts` -> exit 0
4. `node --test --test-reporter=tap "site/app/tests/*.test.js"` -> exit 0, output contains `# pass 66`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

Every gate below passes, proving phase 5 is complete and the repo is green.

## Phase summary

The planner has placed the v0.3 art and one contract change before this card:

- `site/assets/fonts/` (Host Grotesk 400/500/600, Geist Mono 400/500, OFL licences), `site/assets/icons.svg` (35 Figma icons as `<symbol>`s), `site/assets/portraits/*.svg` (pixel-mosaic portraits), `site/assets/logo.svg`, `site/assets/logo-mark.svg`, `site/assets/MANIFEST.json`.
- `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-192.png`, `site/icon-512.png`, `site/icon-maskable-512.png`, `site/og.png`, `site/site.webmanifest`.
- `backend/tests/test_ui_assets.py`, which checks every art file against the SHA-256 in MANIFEST.json.
- `site/app/js/contracts.js`: APP_VERSION 0.3.0, `camera?` on Sighting, module map for quality.js and the restyled views.

This checkpoint proves all of that leaves the repo green before any v0.3 card runs.

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C100`.
The last line must be `GATE PASS C100`. On `GATE FAIL C100 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Allowed fixes

None. This card changes no file. If a gate fails, write a BLOCKED entry with the failing command and the last 30 lines of its log, and stop.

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

- `verify.ps1 -Card C100` prints `GATE PASS C100`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### C100: Baseline: v0.2 plus the planner's design assets are green
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
