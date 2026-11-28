# T112: Fill the works-with strip and the privacy rule section

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T112 (build), phase 7 |
| Depends on | T111 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T112`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `7 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the works-with strip and the paper-coloured privacy section with the kept/never ledger table and the mobile never-list, matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (7 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:privacy -->`, `/* slot:privacy */`, `/* slot:privacy-1023 */`, `/* slot:privacy-767 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110 plus the sections filled by the earlier landing cards. The slot lines named above are still present. `backend/tests/test_landing.py` has 6 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:privacy -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="works d-only" aria-label="Works with">
  <p class="t-caps c-tertiary">Works with</p>
  <ul class="works-list t-label-m c-secondary">
    <li>Any RTSP camera</li><li>Reolink</li><li>TP-Link Tapo</li><li>UniFi via RTSP</li><li>go2rtc</li><li>Frigate</li><li>Home Assistant</li><li>USB webcam</li>
  </ul>
</section>

<section class="privacy" id="privacy">
  <div class="privacy-head">
    <div class="privacy-title">
      <p class="t-caps c-ink-2">The privacy rule</p>
      <h2 class="t-h1 c-ink d-only">Most face recognition keeps a little of everyone. Sightry keeps only the people you asked for.</h2>
      <h2 class="t-h2 c-ink m-only">Sightry keeps only the people you asked for.</h2>
    </div>
    <div class="privacy-side">
      <p class="t-body-l c-ink-2 d-only">A frame lives in memory just long enough to find a face and compare it. If the face is not in your library, it is dropped on the spot. No crop, no embedding, no log line.</p>
      <p class="t-body-m c-ink-2 m-only">Frames live in memory just long enough to compare a face. Unknown faces are dropped: no crop, no embedding, no log line.</p>
      <a class="t-label-m c-ink d-only" href="https://github.com/tanzir71/sightry#privacy">Read the privacy design →</a>
    </div>
  </div>

  <div class="ledger d-only" role="table" aria-label="What gets written to disk">
    <div class="ledger-row ledger-headrow" role="row">
      <span class="t-caps c-ink-2" role="columnheader">What gets written to disk</span>
      <span class="t-caps c-ink ledger-us" role="columnheader">Sightry</span>
      <span class="t-caps c-ink-2" role="columnheader">Typical NVR face recognition</span>
      <span class="t-caps c-ink-2" role="columnheader">Cloud doorbell plans</span>
    </div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Raw video</span><span class="ledger-us ledger-never" role="cell"><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</span><span role="cell">Recorded, by design</span><span role="cell">Uploaded, per plan</span></div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Frames with passers-by</span><span class="ledger-us ledger-never" role="cell"><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</span><span role="cell">Recorded</span><span role="cell">Uploaded</span></div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Unknown face crops</span><span class="ledger-us ledger-never" role="cell"><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</span><span role="cell">Kept for training (Frigate: last 200 attempts)</span><span role="cell">"Unfamiliar faces" library (Ring: removed after 30 days)</span></div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Unknown face embeddings</span><span class="ledger-us ledger-never" role="cell"><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</span><span role="cell">Depends on the tool</span><span role="cell">Processed in the cloud</span></div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Your reference photos</span><span class="ledger-us t-label-m c-ink" role="cell">In a folder you choose</span><span role="cell">Local</span><span role="cell">Cloud</span></div>
    <div class="ledger-row" role="row"><span class="t-label-m c-ink" role="rowheader">Confirmed-match thumbnail</span><span class="ledger-us t-label-m c-ink" role="cell">Optional, per person</span><span role="cell">Kept with recordings</span><span role="cell">Cloud</span></div>
  </div>
  <p class="privacy-source t-body-s c-ink-2 d-only">Based on public documentation checked in November 2026: Frigate face recognition docs (save_attempts defaults to 200 recent attempts, including unknown faces); Ring support pages and statements on Familiar Faces (unidentified faces are removed after 30 days). Your setup may differ.</p>

  <ul class="never-list m-only" aria-label="Never written to disk">
    <li><span>Raw video</span><b><svg class="icon icon-16" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</b></li>
    <li><span>Passer-by frames</span><b><svg class="icon icon-16" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</b></li>
    <li><span>Unknown face crops</span><b><svg class="icon icon-16" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</b></li>
    <li><span>Unknown embeddings</span><b><svg class="icon icon-16" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Never</b></li>
    <li><span>Reference photos</span><b>Your folder</b></li>
    <li><span>Match thumbnail</span><b>Optional</b></li>
  </ul>
  <a class="t-label-m c-ink m-only" href="#compare">Compare with NVRs and cloud doorbells →</a>
</section>
```

2. In `site/landing.css`, find the line `/* slot:privacy */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Works with */
.works { display: flex; align-items: center; gap: 40px; padding: 8px 120px 72px; }
.works-list { display: flex; flex-wrap: wrap; gap: 16px 40px; }

/* Privacy rule (paper section) */
.privacy { display: flex; flex-direction: column; gap: 64px; padding: 128px 120px; background: var(--bg-paper); color: var(--text-ink); }
.privacy-head { display: flex; gap: 80px; max-width: 1200px; }
.privacy-title { display: flex; flex-direction: column; gap: 20px; flex: 0 1 720px; }
.privacy-side { display: flex; flex-direction: column; gap: 16px; flex: 0 1 400px; }
.ledger { max-width: 1200px; }
.ledger-row { display: grid; grid-template-columns: 344fr 284fr 286fr 286fr; border-top: 1px solid var(--line-paper); }
.ledger-headrow { border-top: 0; }
.ledger-row > span { display: flex; align-items: center; gap: 10px; padding: 20px; font: 400 15px/1.55 var(--font-sans); color: var(--text-ink-secondary); }
.ledger-headrow > span { padding: 14px 20px; }
.ledger-row > span.t-label-m { font: 500 14px/1.3 var(--font-sans); color: var(--text-ink); }
.ledger-headrow > span { font: 500 11px/1.4 var(--font-mono); letter-spacing: 0.07em; text-transform: uppercase; color: var(--text-ink-secondary); }
.ledger-headrow > span.ledger-us { color: var(--text-ink); }
.ledger-row > .ledger-us { background: var(--bg-paper-raised); }
.ledger-row > .ledger-never { font: 500 14px/1.3 var(--font-sans); color: var(--text-ink); }
.privacy-source { max-width: 900px; }
```

3. In `site/landing.css`, find the line `/* slot:privacy-1023 */` (inside `@media (max-width: 1023px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .privacy-head { flex-direction: column; gap: 40px; }
  .privacy-title, .privacy-side { flex: none; }
  .ledger { overflow-x: auto; }
  .ledger-row { min-width: 880px; }
```

4. In `site/landing.css`, find the line `/* slot:privacy-767 */` (inside `@media (max-width: 767px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .privacy { gap: 24px; padding: 56px 20px; }
  .privacy-head { gap: 24px; }
  .privacy-title, .privacy-side { gap: 24px; }
  .never-list { display: flex !important; flex-direction: column; }
  .never-list li { display: flex; align-items: center; gap: 8px; padding: 14px 0; border-top: 1px solid var(--line-paper); }
  .never-list li span { flex: 1; font: 400 15px/1.55 var(--font-sans); color: var(--text-ink-secondary); }
  .never-list li b { display: inline-flex; align-items: center; gap: 8px; font: 500 14px/1.3 var(--font-sans); color: var(--text-ink); }
```

5. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_privacy_card_sections():
    _has_section("works", [], [])
    _has_section(
        "privacy",
        [
            "Most face recognition keeps a little of everyone.",
            "Sightry keeps only the people you asked for.",
        ],
        [".works", ".privacy", ".ledger", ".ledger-row"],
    )
```

## Acceptance criteria

- THE landing SHALL render the works-with strip and the paper-coloured privacy section with the kept/never ledger table and the mobile never-list, with the Figma copy and the section's styles (test: "test_privacy_card_sections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T112`.
The last line must be `GATE PASS T112`. On `GATE FAIL T112 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not touch any other slot line.
- Do not edit the nav, the footer or sections filled by other cards.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T112` prints `GATE PASS T112`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T112: Fill the works-with strip and the privacy rule section
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
