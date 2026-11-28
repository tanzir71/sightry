# T111: Fill the landing hero

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T111 (build), phase 7 |
| Depends on | T110 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T111`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `6 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the hero: eyebrow, two-line title, lead, two calls to action, the desktop face stream (pixel portraits with detection boxes) and the mobile stream, matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (6 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:hero -->`, `/* slot:hero */`, `/* slot:hero-1279 */`, `/* slot:hero-1023 */`, `/* slot:hero-767 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110. The slot lines named above are still present. `backend/tests/test_landing.py` has 5 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:hero -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="hero">
  <p class="t-caps c-known"><span class="m-only">Local face alerts</span><span class="d-only">Local face alerts for the cameras you already have</span></p>
  <h1 class="hero-title">Recognizes the people you choose. <span class="c-tertiary">Forgets everyone else.</span></h1>
  <p class="hero-lead d-only">Sightry watches your existing cameras for the people you have enrolled, like family, a carer or the dog walker, and tells you when they arrive. Every other face is compared in memory and dropped. No video archive, no cloud account, no subscription.</p>
  <p class="hero-lead m-only">Sightry watches your cameras for the people you enrolled and tells you when they arrive. Every other face is compared in memory and dropped.</p>
  <div class="hero-ctas">
    <a class="btn btn-primary" href="app/">Try it in your browser<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></a>
    <a class="btn btn-secondary" href="https://github.com/tanzir71/sightry#install">Install on your PC<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#download"></use></svg></a>
    <code class="command d-only">uvx sightry</code>
  </div>
  <p class="hero-note t-body-s c-tertiary d-only">The browser version needs no install or sign-up. It runs from GitHub Pages, loads its models once, and then makes no network requests.</p>

  <div class="stream d-only" aria-label="How a frame is handled: compared in memory, kept only if it matches someone you enrolled">
    <p class="t-caps c-tertiary stream-incoming">Incoming · front door · 1 of every 5 frames</p>
    <div class="snapshot size-104 stream-in s1"><img src="assets/portraits/pose-1.svg" alt=""></div>
    <div class="snapshot size-104 stream-in s2"><img src="assets/portraits/pose-2.svg" alt=""></div>
    <div class="snapshot snapshot-alt size-104 stream-in s3"><img src="assets/portraits/pose-3.svg" alt=""></div>
    <div class="snapshot size-104 stream-in s4"><img src="assets/portraits/pose-1.svg" alt=""></div>
    <div class="stream-gate"></div>
    <div class="stream-gate-label"><span class="t-caps c-known">Compare in memory</span><span class="t-mono-s c-tertiary">~40 ms on CPU</span></div>
    <div class="stream-tick t1"></div>
    <div class="stream-tick t2"></div>
    <p class="t-caps c-known stream-kept">Kept · 1 event</p>
    <div class="snapshot size-112 stream-match"><img src="assets/portraits/pose-2.svg" alt=""></div>
    <div class="detection stream-detection"><span class="detection-tag">0.86</span><span class="detection-box"></span></div>
    <div class="alert-card stream-alert">
      <div class="snapshot"><img src="assets/portraits/pose-1.svg" alt=""></div>
      <div class="alert-body"><p class="alert-title">Ada is at the front door</p><p class="alert-meta">0.86 · 2 of 3 samples · 08:24</p></div>
      <svg class="icon" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg>
    </div>
    <p class="t-caps c-tertiary stream-forgotten">Forgotten · 3 faces</p>
    <div class="snapshot size-88 stream-gone g1"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="snapshot size-88 stream-gone g2"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="snapshot size-88 stream-gone g3"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="stream-note"><p class="t-label-m">Not in your library</p><p class="t-mono-s c-tertiary">dropped in memory<br>0 bytes written</p></div>
    <p class="t-caps c-secondary stream-ledger"><span>Frames written&nbsp;&nbsp;0</span><span>Unknown faces kept&nbsp;&nbsp;0</span><span>Alerts sent&nbsp;&nbsp;1</span></p>
  </div>

  <div class="stream-m m-only" aria-label="How a frame is handled">
    <p class="t-caps c-tertiary sm-incoming">Incoming</p>
    <div class="snapshot snapshot-alt size-72 sm-in i1"><img src="assets/portraits/pose-3.svg" alt=""></div>
    <div class="snapshot size-72 sm-in i2"><img src="assets/portraits/pose-1.svg" alt=""></div>
    <div class="snapshot size-72 sm-in i3"><img src="assets/portraits/pose-2.svg" alt=""></div>
    <div class="sm-gate"></div>
    <p class="t-caps c-known sm-gate-label">Compare in memory</p>
    <div class="snapshot snapshot-alt size-64 sm-match"><img src="assets/portraits/pose-3.svg" alt=""></div>
    <div class="sm-match-text"><p class="t-label-m">Ada is at the front door</p><p class="t-mono-s c-tertiary">0.86 · 2 of 3 samples</p></div>
    <div class="snapshot size-56 sm-gone d1"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="snapshot size-56 sm-gone d2"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="snapshot size-56 sm-gone d3"><img src="assets/portraits/pose-dissolved.svg" alt=""></div>
    <div class="sm-gone-text"><p class="t-label-m">3 forgotten</p><p class="t-mono-s c-tertiary">0 bytes written</p></div>
  </div>
</section>
```

2. In `site/landing.css`, find the line `/* slot:hero */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Hero */
.hero { display: flex; flex-direction: column; align-items: flex-start; gap: 32px; padding: 96px 120px; }
.hero-title { font: 600 76px/1 var(--font-sans); letter-spacing: -0.032em; color: var(--text-primary); max-width: 1200px; }
.hero-title span { display: block; }
.hero-lead { max-width: 660px; font: 400 18px/1.55 var(--font-sans); letter-spacing: -0.002em; color: var(--text-secondary); }
.hero-ctas { display: flex; gap: 12px; align-items: center; }
.hero-note { max-width: 660px; }

.stream { position: relative; width: 100%; max-width: 1200px; height: 452px; overflow: hidden; border-radius: var(--radius-xl); background: var(--bg-surface); }
.stream > * { position: absolute; }
.stream-incoming { left: 40px; top: 36px; }
.stream-in { top: 164px; }
.stream-in.s1 { left: 40px; opacity: 0.25; }
.stream-in.s2 { left: 160px; opacity: 0.45; }
.stream-in.s3 { left: 280px; opacity: 0.7; }
.stream-in.s4 { left: 400px; }
.stream-gate { left: 604px; top: 40px; width: 2px; height: 372px; background: var(--known); }
.stream-gate-label { left: 540px; top: 200px; display: flex; flex-direction: column; gap: 4px; padding: 8px 12px; border-radius: var(--radius-s); background: var(--bg-surface); }
.stream-tick { left: 610px; width: 36px; height: 1px; background: var(--line-subtle); }
.stream-tick.t1 { top: 132px; }
.stream-tick.t2 { top: 330px; }
.stream-kept { left: 660px; top: 36px; }
.stream-match { left: 660px; top: 76px; }
.stream-detection { left: 692px; top: 61px; width: 49px; height: 86px; }
.stream-alert { left: 788px; top: 104px; width: 360px; }
.stream-forgotten { left: 660px; top: 252px; }
.stream-gone { top: 286px; }
.stream-gone.g1 { left: 660px; opacity: 0.8; }
.stream-gone.g2 { left: 756px; opacity: 0.45; }
.stream-gone.g3 { left: 852px; opacity: 0.18; }
.stream-note { left: 964px; top: 300px; display: grid; gap: 4px; }
.stream-ledger { left: 40px; top: 410px; display: flex; gap: 40px; white-space: pre; }

/* Mobile stream (shown below 1280px) */
.stream-m { position: relative; width: 100%; max-width: 350px; height: 360px; overflow: hidden; border-radius: var(--radius-l); background: var(--bg-surface); }
.stream-m > * { position: absolute; }
.sm-incoming { left: 20px; top: 20px; }
.sm-in { top: 44px; }
.sm-in.i1 { left: 20px; opacity: 0.3; }
.sm-in.i2 { left: 104px; opacity: 0.6; }
.sm-in.i3 { left: 188px; }
.sm-gate { left: 20px; top: 140px; right: 20px; height: 2px; background: var(--known); }
.sm-gate-label { left: 20px; top: 152px; }
.sm-match { left: 20px; top: 184px; }
.sm-match-text { left: 100px; top: 196px; display: grid; gap: 2px; }
.sm-gone { top: 268px; }
.sm-gone.d1 { left: 20px; opacity: 0.8; }
.sm-gone.d2 { left: 84px; opacity: 0.4; }
.sm-gone.d3 { left: 148px; opacity: 0.2; }
.sm-gone-text { left: 216px; top: 276px; display: grid; gap: 2px; }
```

3. In `site/landing.css`, find the line `/* slot:hero-1279 */` (inside `@media (max-width: 1279px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .stream { display: none; }
  .stream-m.m-only { display: block !important; }
```

4. In `site/landing.css`, find the line `/* slot:hero-1023 */` (inside `@media (max-width: 1023px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .hero-title { font-size: 56px; }
```

5. In `site/landing.css`, find the line `/* slot:hero-767 */` (inside `@media (max-width: 767px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .hero { gap: 20px; padding: 48px 20px 40px; }
  .hero-title { font: 600 40px/1.1 var(--font-sans); letter-spacing: -0.02em; }
  .hero-title span { display: inline; }
  .hero-lead.m-only { font: 400 15px/1.55 var(--font-sans); letter-spacing: 0; }
  .hero-ctas { flex-direction: column; align-items: stretch; gap: 20px; width: 100%; }
  .hero-ctas .btn { width: 100%; }
  .stream-m.m-only { display: block !important; max-width: none; }
```

6. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_hero_card_sections():
    _has_section(
        "hero",
        ["Recognizes the people you choose.", "Forgets everyone else."],
        [".hero", ".hero-title", ".stream", ".stream-m"],
    )
```

## Acceptance criteria

- THE landing SHALL render the hero: eyebrow, two-line title, lead, two calls to action, the desktop face stream (pixel portraits with detection boxes) and the mobile stream, with the Figma copy and the section's styles (test: "test_hero_card_sections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T111`.
The last line must be `GATE PASS T111`. On `GATE FAIL T111 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card T111` prints `GATE PASS T111`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T111: Fill the landing hero
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
