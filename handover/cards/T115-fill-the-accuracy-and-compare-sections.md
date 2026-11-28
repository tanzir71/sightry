# T115: Fill the accuracy and compare sections

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T115 (build), phase 7 |
| Depends on | T114 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T115`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `10 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the accuracy section (sample vote and bars) and the compare section (prices and the switching table), matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (10 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:compare -->`, `/* slot:compare */`, `/* slot:compare-1279 */`, `/* slot:compare-1023 */`, `/* slot:compare-767 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110 plus the sections filled by the earlier landing cards. The slot lines named above are still present. `backend/tests/test_landing.py` has 9 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:compare -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="accuracy d-only">
  <div class="section-head accuracy-head">
    <p class="t-caps c-known">Accuracy</p>
    <h2 class="t-h1">Built to be right on an ordinary CPU.</h2>
    <p class="t-body-l c-secondary">One good-looking frame is not enough evidence. Sightry checks every face for quality, weighs several samples, and only then sends an alert.</p>
  </div>
  <div class="accuracy-row">
    <div class="card vote">
      <p class="vote-top"><span class="t-caps c-tertiary">Front door · last 6 samples</span><span class="t-mono-s c-known">threshold 0.62</span></p>
      <div class="bars" aria-label="Six samples: two skipped by the quality gate, three above the threshold">
        <span class="bars-threshold"></span>
        <span class="bar b1"></span><span class="bar-label l1 c-tertiary">Too small</span>
        <span class="bar bar-good b2"></span><span class="bar-label l2">0.81</span>
        <span class="bar b3"></span><span class="bar-label l3 c-tertiary">Blurry</span>
        <span class="bar bar-good b4"></span><span class="bar-label l4">0.86</span>
        <span class="bar b5"></span><span class="bar-label l5 c-tertiary">0.55</span>
        <span class="bar bar-good b6"></span><span class="bar-label l6">0.88</span>
      </div>
      <p class="vote-result"><span class="chip chip-known">Confirmed: Ada</span><span class="t-body-s c-secondary">3 good samples agree · 2 skipped by the quality gate</span></p>
    </div>
    <div class="features">
      <div class="feature"><svg class="icon icon-22 c-known" aria-hidden="true"><use href="assets/icons.svg#viewfinder"></use></svg><div><h3 class="t-h4">Quality gate</h3><p class="t-body-m c-secondary">Faces that are too small, blurred or turned away are skipped before they can cause a false match.</p></div></div>
      <div class="feature"><svg class="icon icon-22 c-known" aria-hidden="true"><use href="assets/icons.svg#refresh"></use></svg><div><h3 class="t-h4">Multi-frame vote</h3><p class="t-body-m c-secondary">A single lucky frame never sends an alert. Several good samples have to agree first.</p></div></div>
      <div class="feature"><svg class="icon icon-22 c-known" aria-hidden="true"><use href="assets/icons.svg#sliders"></use></svg><div><h3 class="t-h4">Per-camera tuning</h3><p class="t-body-m c-secondary">Each camera gets its own threshold and minimum face size, because a doorbell and a driveway see faces differently.</p></div></div>
      <div class="feature"><svg class="icon icon-22 c-known" aria-hidden="true"><use href="assets/icons.svg#users"></use></svg><div><h3 class="t-h4">Learns from confirmed matches</h3><p class="t-body-m c-secondary">Add a confirmed match to someone's library with one click. Near-misses are never written to disk.</p></div></div>
      <p class="t-body-s c-tertiary">Default models: YuNet and SFace, which allow commercial use. InsightFace buffalo_l is an optional download for personal, non-commercial use.</p>
    </div>
  </div>
</section>

<section class="compare" id="compare">
  <div class="section-head">
    <p class="t-caps c-known d-only">Compare</p>
    <h2 class="t-h1 d-only">Keep your cameras. Drop the face-recognition subscription.</h2>
    <h2 class="t-h2 m-only">Keep your cameras. Drop the subscription.</h2>
  </div>
  <div class="prices">
    <div class="price price-us"><p class="price-amount">$0</p><p class="price-name">Sightry</p><p class="t-body-s c-secondary d-only">Every feature, on cameras you already own.</p></div>
    <div class="price"><p class="price-amount">$10/mo</p><p class="price-name"><span class="d-only">Google Home Premium Standard</span><span class="m-only">Google</span></p><p class="t-body-s c-secondary d-only">Required for Familiar Faces alerts.</p></div>
    <div class="price"><p class="price-amount">$19.99/mo</p><p class="price-name">Ring Pro</p><p class="t-body-s c-secondary d-only">Required for Familiar Faces, which is not offered in Illinois, Texas, Portland (OR) or Quebec.</p></div>
  </div>
  <p class="t-body-s c-tertiary"><span class="d-only">Prices from the Google and Ring sites, checked November 2026. Plans change, so check current pricing.</span><span class="m-only">Familiar-face plans, checked November 2026.</span></p>
  <div class="switching d-only">
    <div class="switch"><h3 class="t-h3">Coming from Double Take?</h3><p class="t-body-m c-secondary">Double Take is no longer maintained. Sightry reads Frigate events and writes sub_labels the same way, and it does not need a separate CompreFace or CodeProject.AI server.</p><a class="t-label-m c-known" href="https://github.com/tanzir71/sightry#frigate">Migration guide →</a></div>
    <div class="switch"><h3 class="t-h3">Coming from Blue Iris?</h3><p class="t-body-m c-secondary">Sightry uses the same folder-per-person layout as Blue Iris 6, so you can point it at your existing faces folder and keep your RTSP restreams.</p><a class="t-label-m c-known" href="https://github.com/tanzir71/sightry#blue-iris">Blue Iris setup →</a></div>
  </div>
</section>
```

2. In `site/landing.css`, find the line `/* slot:compare */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Accuracy */
.accuracy { display: flex; flex-direction: column; gap: 56px; padding: 128px 120px; }
.accuracy-head { max-width: 760px; }
.accuracy-head .t-body-l { max-width: 640px; }
.accuracy-row { display: flex; align-items: flex-start; gap: 72px; max-width: 1200px; }
.vote { display: flex; flex-direction: column; gap: 24px; flex: 0 1 600px; }
.vote-top { display: flex; justify-content: space-between; align-items: center; }
.bars { position: relative; height: 220px; }
.bars > * { position: absolute; }
.bars-threshold { left: 0; right: 0; top: 84.6px; height: 1px; background: var(--known); }
.bar { width: 56px; bottom: 30px; border-radius: var(--radius-s); background: var(--bg-overlay); }
.bar-good { background: var(--known); }
.bar-label { top: 200px; font: 400 12px/1.45 var(--font-mono); color: var(--text-primary); }
.b1, .l1 { left: 0; }
.b2, .l2 { left: 17.9%; }
.b3, .l3 { left: 35.8%; }
.b4, .l4 { left: 53.7%; }
.b5, .l5 { left: 71.6%; }
.b6, .l6 { left: 89.55%; }
.b1 { height: 71.4px; }
.b2 { height: 137.7px; }
.b3 { height: 64.6px; }
.b4 { height: 146.2px; }
.b5 { height: 93.5px; }
.b6 { height: 149.6px; }
.vote-result { display: flex; align-items: center; gap: 12px; }
.features { display: flex; flex-direction: column; gap: 32px; flex: 0 1 528px; }
.feature { display: flex; gap: 16px; }
.feature > div { display: flex; flex-direction: column; gap: 6px; }

/* Compare */
.compare { display: flex; flex-direction: column; gap: 48px; padding: 64px 120px 128px; }
.prices { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; max-width: 1200px; }
.price { display: flex; flex-direction: column; gap: 12px; padding: 32px; border-radius: var(--radius-xl); background: var(--bg-surface); }
.price-us { background: var(--known-bg); }
.price-amount { font: 600 56px/1.04 var(--font-sans); letter-spacing: -0.026em; }
.price-name { font: 600 16px/1.35 var(--font-sans); letter-spacing: -0.002em; }
.switching { display: grid; grid-template-columns: 1fr 1fr; gap: 48px; max-width: 1200px; }
.switch { display: flex; flex-direction: column; align-items: flex-start; gap: 12px; padding-top: 28px; border-top: 1px solid var(--line-subtle); }
```

3. In `site/landing.css`, find the line `/* slot:compare-1279 */` (inside `@media (max-width: 1279px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .accuracy-row { flex-direction: column; gap: 48px; }
  .vote { width: 100%; max-width: 600px; }
```

4. In `site/landing.css`, find the line `/* slot:compare-1023 */` (inside `@media (max-width: 1023px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .prices { grid-template-columns: 1fr; }
  .switching { grid-template-columns: 1fr; }
```

5. In `site/landing.css`, find the line `/* slot:compare-767 */` (inside `@media (max-width: 767px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .compare { gap: 16px; padding: 24px 20px 56px; }
  .prices { grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .price { gap: 4px; padding: 14px; border-radius: var(--radius-m); }
  .price-amount { font: 600 16px/1.35 var(--font-sans); letter-spacing: -0.002em; }
  .price-us .price-amount { color: var(--known); }
  .price-name { font: 400 13px/1.5 var(--font-sans); color: var(--text-secondary); }
```

6. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_compare_card_sections():
    _has_section("accuracy", [], [])
    _has_section(
        "compare",
        [
            "Built to be right on an ordinary CPU.",
            "Keep your cameras. Drop the face-recognition subscription.",
        ],
        [".accuracy", ".vote", ".compare", ".prices"],
    )
```

## Acceptance criteria

- THE landing SHALL render the accuracy section (sample vote and bars) and the compare section (prices and the switching table), with the Figma copy and the section's styles (test: "test_compare_card_sections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T115`.
The last line must be `GATE PASS T115`. On `GATE FAIL T115 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card T115` prints `GATE PASS T115`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T115: Fill the accuracy and compare sections
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
