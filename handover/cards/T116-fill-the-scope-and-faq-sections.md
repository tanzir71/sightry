# T116: Fill the scope and FAQ sections and add the page script

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T116 (build), phase 7 |
| Depends on | T115 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `site/main.js`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T116`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `13 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the scope section, the FAQ (one answer open at a time) and `site/main.js` (mobile menu and FAQ behaviour), matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (13 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:faq -->`, `/* slot:faq */`, `/* slot:faq-1279 */`, `/* slot:faq-1023 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110 plus the sections filled by the earlier landing cards. The slot lines named above are still present. `backend/tests/test_landing.py` has 10 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:faq -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="scope d-only">
  <div class="section-head">
    <p class="t-caps c-known">Honest scope</p>
    <h2 class="t-h1">A face alert, not a surveillance system.</h2>
  </div>
  <div class="scope-row">
    <div class="scope-col">
      <p class="t-caps c-tertiary">What it is</p>
      <ul>
        <li><svg class="icon icon-20 c-known" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Alerts for people you enrolled</li>
        <li><svg class="icon icon-20 c-known" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>Local and free, with the source on GitHub</li>
        <li><svg class="icon icon-20 c-known" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>RTSP, webcam and video file input</li>
        <li><svg class="icon icon-20 c-known" aria-hidden="true"><use href="assets/icons.svg#check"></use></svg>A recognition layer for Frigate and Home Assistant</li>
      </ul>
    </div>
    <div class="scope-col">
      <p class="t-caps c-tertiary">What it is not</p>
      <ul>
        <li><svg class="icon icon-20 c-tertiary" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg>A 24/7 recorder or NVR</li>
        <li><svg class="icon icon-20 c-tertiary" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg>A cloud service or account</li>
        <li><svg class="icon icon-20 c-tertiary" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg>Access control. It has no liveness check, so never use it to unlock a door.</li>
        <li><svg class="icon icon-20 c-tertiary" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg>A way to identify strangers</li>
      </ul>
    </div>
    <div class="responsible">
      <svg class="icon c-known" aria-hidden="true"><use href="assets/icons.svg#shield"></use></svg>
      <h3 class="t-h4">Use it responsibly</h3>
      <p class="t-body-m c-secondary">Enroll only people who have agreed. Point cameras at your own property. Face scans are regulated in places like Illinois (BIPA) and the EU (GDPR), even at home.</p>
      <a class="t-label-m c-known" href="https://github.com/tanzir71/sightry#responsible-use">Responsible use guide →</a>
    </div>
  </div>
</section>

<section class="faq d-only">
  <div class="faq-head">
    <p class="t-caps c-known">FAQ</p>
    <h2 class="t-h1">Before you add a camera.</h2>
  </div>
  <div class="faq-list">
    <details open><summary><span class="t-h4">Do I need a GPU?</span><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#x"></use></svg></summary><p class="t-body-m c-secondary">No. The default models run on an ordinary CPU. If you have an Intel, AMD or NVIDIA GPU, Sightry can use it through OpenVINO, DirectML or CUDA.</p></details>
    <details><summary><span class="t-h4">Can it run on a Raspberry Pi or a NAS?</span><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></summary><p class="t-body-m c-secondary">Yes, on a Raspberry Pi 5 or a NAS with an x86 or ARM64 CPU, using Docker. Sample fewer frames per second on smaller machines.</p></details>
    <details><summary><span class="t-h4">What if my internet goes down?</span><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></summary><p class="t-body-m c-secondary">Recognition keeps working. Only alerts that go through outside services, like Telegram or Pushover, wait until the connection is back. Local ntfy, MQTT and Home Assistant keep working.</p></details>
    <details><summary><span class="t-h4">Does the browser version upload anything?</span><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></summary><p class="t-body-m c-secondary">No. After the two models load from this site, the page makes no network requests, and it shows the count so you can check.</p></details>
    <details><summary><span class="t-h4">Is it free?</span><svg class="icon icon-18" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></summary><p class="t-body-m c-secondary">Yes. Sightry is open source and has no paid tier. The default models allow commercial use.</p></details>
  </div>
</section>
```

2. In `site/landing.css`, find the line `/* slot:faq */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Scope */
.scope { display: flex; flex-direction: column; gap: 48px; padding: 128px 120px; background: var(--bg-surface); }
.scope-row { display: grid; grid-template-columns: 338.7fr 338.7fr 394.7fr; gap: 64px; max-width: 1200px; align-items: start; }
.scope-col { display: flex; flex-direction: column; gap: 16px; }
.scope-col ul { display: flex; flex-direction: column; gap: 16px; }
.scope-col li { display: flex; gap: 12px; font: 400 15px/1.55 var(--font-sans); color: var(--text-primary); }
.scope-col li .icon { margin-top: 1px; }
.responsible { display: flex; flex-direction: column; align-items: flex-start; gap: 16px; padding: 28px; border-radius: var(--radius-xl); background: var(--bg-raised); }

/* FAQ */
.faq { display: flex; gap: 96px; padding: 128px 120px; }
.faq-head { display: flex; flex-direction: column; gap: 16px; flex: 0 0 360px; }
.faq-list { flex: 0 1 744px; border-top: 1px solid var(--line-subtle); }
.faq-list details { border-bottom: 1px solid var(--line-subtle); padding: 24px 0; }
.faq-list summary { display: flex; align-items: center; justify-content: space-between; gap: 16px; cursor: pointer; list-style: none; }
.faq-list summary::-webkit-details-marker { display: none; }
.faq-list summary .icon { color: var(--text-tertiary); }
.faq-list details > p { margin-top: 10px; }
```

3. In `site/landing.css`, find the line `/* slot:faq-1279 */` (inside `@media (max-width: 1279px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .faq { gap: 48px; }
```

4. In `site/landing.css`, find the line `/* slot:faq-1023 */` (inside `@media (max-width: 1023px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .scope-row { grid-template-columns: 1fr; gap: 40px; }
  .faq { flex-direction: column; gap: 40px; }
  .faq-head, .faq-list { flex: none; }
```

5. Replace the whole content of `site/main.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Landing page behaviour: the mobile menu and a one-open-at-a-time FAQ.
const nav = document.querySelector('.nav');
const menu = document.querySelector('.nav-menu');
if (nav && menu) {
  menu.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    menu.setAttribute('aria-expanded', String(open));
  });
}

for (const detail of document.querySelectorAll('.faq-list details')) {
  detail.addEventListener('toggle', () => {
    const use = detail.querySelector('summary use');
    if (use) use.setAttribute('href', `assets/icons.svg#${detail.open ? 'x' : 'arrow-right'}`);
    if (!detail.open) return;
    for (const other of document.querySelectorAll('.faq-list details[open]')) {
      if (other !== detail) other.open = false;
    }
  });
}
```

6. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_faq_card_sections():
    _has_section("scope", [], [])
    _has_section(
        "faq",
        ["A face alert, not a surveillance system.", "Before you add a camera."],
        [".scope", ".scope-row", ".faq", ".faq-list"],
    )


def test_sections_follow_the_figma_order():
    names = re.findall(r'<section class="([a-z-]+)', HTML)
    assert names == [
        "hero",
        "works",
        "privacy",
        "try",
        "ways",
        "alerts",
        "accuracy",
        "compare",
        "scope",
        "faq",
        "final",
    ]
    assert {"privacy", "how", "integrations", "compare"} <= set(_parsed().ids)


def test_no_slot_markers_are_left():
    assert "slot:" not in HTML
    assert "slot:" not in CSS
```

## Acceptance criteria

- THE landing SHALL render the scope section, the FAQ (one answer open at a time) and `site/main.js` (mobile menu and FAQ behaviour), with the Figma copy and the section's styles (test: "test_faq_card_sections")
- THE landing SHALL list its sections in the Figma order (test: "test_sections_follow_the_figma_order")
- WHEN every landing card is done, THE page and stylesheet SHALL contain no slot markers (test: "test_no_slot_markers_are_left")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T116`.
The last line must be `GATE PASS T116`. On `GATE FAIL T116 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card T116` prints `GATE PASS T116`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T116: Fill the scope and FAQ sections and add the page script
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
