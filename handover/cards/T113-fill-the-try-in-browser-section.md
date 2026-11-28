# T113: Fill the try-in-browser section

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T113 (build), phase 7 |
| Depends on | T112 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T113`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `8 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the try-in-browser section: three steps, the call to action with the network pill, and the desktop browser mock, matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (8 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:try -->`, `/* slot:try */`, `/* slot:try-1279 */`, `/* slot:try-767 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110 plus the sections filled by the earlier landing cards. The slot lines named above are still present. `backend/tests/test_landing.py` has 7 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:try -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="try" id="how">
  <div class="try-copy">
    <div class="try-head">
      <p class="t-caps c-known"><span class="d-only">Sightry Web · runs on GitHub Pages</span><span class="m-only">Sightry Web</span></p>
      <h2 class="t-h1 d-only">Try it on your own face before you install anything.</h2>
      <h2 class="t-h2 m-only">Try it on your own face first.</h2>
      <p class="t-body-l c-secondary d-only">Open the page, enroll yourself with five webcam shots, and watch it recognize you. Detection and matching run in the tab with WebAssembly.</p>
      <p class="t-body-m c-secondary m-only">Enroll yourself with five shots from your phone or laptop camera. It all runs in the tab.</p>
    </div>
    <ol class="steps d-only">
      <li><span class="t-mono-m c-known">01</span><div><h3 class="t-h4">Load the models</h3><p class="t-body-m c-secondary">YuNet and SFace, about 11 MB, under MIT and Apache-2.0 licenses. Cached for offline use.</p></div></li>
      <li><span class="t-mono-m c-known">02</span><div><h3 class="t-h4">Enroll yourself</h3><p class="t-body-m c-secondary">Five guided shots. Photos stay in this browser and nowhere else.</p></div></li>
      <li><span class="t-mono-m c-known">03</span><div><h3 class="t-h4">Watch</h3><p class="t-body-m c-secondary">You get a name tag. Anyone else in frame is dropped.</p></div></li>
    </ol>
    <div class="try-cta">
      <a class="btn btn-primary" href="app/">Open Sightry Web<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></a>
      <span class="pill"><svg class="icon" aria-hidden="true"><use href="assets/icons.svg#shield"></use></svg>0 requests since models loaded</span>
    </div>
    <p class="t-body-s c-tertiary d-only">A browser tab cannot open RTSP cameras or keep watching after you close it. For always-on cameras, install the local app.</p>
  </div>
  <div class="browser d-only" aria-hidden="true">
    <div class="browser-chrome"><span class="dots"><i></i><i></i><i></i></span><span class="browser-url t-mono-s c-secondary">tanzir71.github.io/sightry/app</span></div>
    <div class="browser-app">
      <div class="browser-cam">
        <img class="bc-you" src="assets/portraits/pose-fine.svg" alt="">
        <img class="bc-other" src="assets/portraits/pose-fine-dissolved.svg" alt="">
        <p class="t-caps c-tertiary bc-label">Webcam · sampling 4 per second</p>
        <div class="detection bc-det-you"><span class="detection-tag">You · 0.91</span><span class="detection-box"></span></div>
        <div class="detection detection-unknown bc-det-other"><span class="detection-tag">Unknown</span><span class="detection-box"></span></div>
      </div>
      <div class="browser-side">
        <p class="t-caps c-tertiary">Seen this session</p>
        <div class="event-row"><span class="avatar">Y</span><span class="event-body"><span class="event-name">You</span><span class="event-meta">Webcam · 0.91</span></span><span class="event-time">now</span></div>
        <div class="event-row"><span class="avatar">Y</span><span class="event-body"><span class="event-name">You</span><span class="event-meta">Webcam · 0.88</span></span><span class="event-time">2m</span></div>
        <div class="event-row"><span class="avatar">Y</span><span class="event-body"><span class="event-name">You</span><span class="event-meta">Webcam · 0.86</span></span><span class="event-time">6m</span></div>
        <p class="t-mono-s c-tertiary">Unknown faces dropped: 4</p>
      </div>
    </div>
  </div>
</section>
```

2. In `site/landing.css`, find the line `/* slot:try */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Try in browser */
.try { display: flex; align-items: center; gap: 72px; padding: 128px 120px; }
.try-copy { display: flex; flex-direction: column; gap: 32px; flex: 1 1 468px; max-width: 468px; }
.try-head { display: flex; flex-direction: column; gap: 20px; max-width: 460px; }
.steps { display: flex; flex-direction: column; gap: 20px; }
.steps li { display: flex; gap: 16px; }
.steps li span { width: 16px; flex: none; }
.steps li div { display: flex; flex-direction: column; gap: 4px; }
.try-cta { display: flex; align-items: center; gap: 16px; }
.browser { flex: 0 1 660px; height: 453px; overflow: hidden; border-radius: var(--radius-l); background: var(--bg-surface); display: flex; flex-direction: column; }
.browser-chrome { display: flex; align-items: center; gap: 16px; padding: 12px 16px; background: var(--bg-raised); }
.dots { display: flex; gap: 6px; }
.dots i { width: 10px; height: 10px; border-radius: 50%; background: var(--bg-overlay); }
.browser-url { flex: 1; padding: 6px 12px; border-radius: var(--radius-s); background: var(--bg-surface); }
.browser-app { display: flex; height: 400px; }
.browser-cam { position: relative; flex: 1 1 388px; overflow: hidden; background: var(--bg-raised); }
.browser-cam > * { position: absolute; }
.bc-you { left: 35px; top: 160px; width: 240px; height: 240px; }
.bc-other { left: 241px; top: 230px; width: 170px; height: 170px; opacity: 0.5; }
.bc-label { left: 16px; top: 16px; }
.bc-det-you { left: 103px; top: 162px; width: 104px; height: 150px; }
.bc-det-other { left: 289px; top: 223px; width: 74px; height: 115px; }
.browser-side { display: flex; flex-direction: column; gap: 12px; width: 272px; flex: none; padding: 16px; background: var(--bg-surface); }
```

3. In `site/landing.css`, find the line `/* slot:try-1279 */` (inside `@media (max-width: 1279px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .browser { display: none; }
  .try-copy { max-width: 640px; }
```

4. In `site/landing.css`, find the line `/* slot:try-767 */` (inside `@media (max-width: 767px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .try { flex-direction: column; align-items: flex-start; gap: 20px; padding: 56px 20px; }
  .try-copy { flex: none; gap: 20px; max-width: none; width: 100%; }
  .try-cta { flex-direction: column; align-items: flex-start; gap: 20px; width: 100%; }
  .try-cta .btn { width: 100%; order: 2; }
  .try-cta .pill { order: 1; }
```

5. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_try_card_sections():
    _has_section(
        "try",
        ["Try it on your own face before you install anything."],
        [".try", ".steps", ".browser"],
    )
```

## Acceptance criteria

- THE landing SHALL render the try-in-browser section: three steps, the call to action with the network pill, and the desktop browser mock, with the Figma copy and the section's styles (test: "test_try_card_sections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T113`.
The last line must be `GATE PASS T113`. On `GATE FAIL T113 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card T113` prints `GATE PASS T113`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T113: Fill the try-in-browser section
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
