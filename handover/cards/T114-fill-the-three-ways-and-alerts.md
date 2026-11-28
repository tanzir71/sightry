# T114: Fill the three-ways and alerts sections

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T114 (build), phase 7 |
| Depends on | T113 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21 |

**Create:** none

**Modify:** `site/index.html`, `site/landing.css`, `backend/tests/test_landing.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T114`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `9 passed`
2. `python -m ruff check backend/tests/test_landing.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_landing.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page shows the three ways to run Sightry and the alerts section with the phone mock, matching the Figma page "Landing" at desktop and mobile widths, and `backend/tests/test_landing.py` passes (9 tests).

## Context

Phase 7 (landing). The shell from T110 has one slot line per landing card. This card replaces exactly these slot lines: `<!-- slot:ways -->`, `/* slot:ways */`, `/* slot:ways-1279 */`, `/* slot:ways-1023 */`, `/* slot:ways-767 */`. Each replacement keeps the surrounding lines untouched. Breakpoint rules go inside the `@media` block that held the slot. Icons use `assets/icons.svg#NAME`; portraits are `assets/portraits/*.svg`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` and `site/landing.css` contain the shell from T110 plus the sections filled by the earlier landing cards. The slot lines named above are still present. `backend/tests/test_landing.py` has 8 tests.

## Steps

1. In `site/index.html`, find the line `<!-- slot:ways -->`. It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```html
<section class="ways" id="integrations">
  <div class="section-head">
    <p class="t-caps c-known">Fits your setup</p>
    <h2 class="t-h1 d-only">Run it on its own, or as the face layer for what you already use.</h2>
  </div>
  <div class="ways-cards">
    <article class="card way">
      <svg class="icon c-known" aria-hidden="true"><use href="assets/icons.svg#terminal"></use></svg>
      <div class="way-text"><h3 class="t-h3">Standalone</h3><p class="t-body-m c-secondary d-only">Any Windows, macOS or Linux machine. Point it at RTSP cameras, a webcam or a video file.</p><p class="t-body-s c-secondary m-only">Windows, macOS or Linux. RTSP, webcam or video file.</p></div>
      <pre class="code d-only">uvx sightry
# or
docker compose up -d</pre>
      <p class="way-chips d-only"><span class="chip">No GPU needed</span><span class="chip">Windows installer</span></p>
    </article>
    <article class="card way">
      <svg class="icon c-known" aria-hidden="true"><use href="assets/icons.svg#viewfinder"></use></svg>
      <div class="way-text"><h3 class="t-h3">Beside Frigate</h3><p class="t-body-m c-secondary d-only">Listens to frigate/events, recognizes the person in memory and writes the name back as a sub_label. It covers what Double Take did, without a GPU.</p><p class="t-body-s c-secondary m-only">Writes the name back as a sub_label. No GPU.</p></div>
      <pre class="code d-only">frigate:
  url: http://frigate.local:5000
  write_sub_label: true</pre>
      <p class="way-chips d-only"><span class="chip chip-warn">Turn off Frigate face_recognition</span></p>
    </article>
    <article class="card way">
      <svg class="icon c-known" aria-hidden="true"><use href="assets/icons.svg#home"></use></svg>
      <div class="way-text"><h3 class="t-h3">With Home Assistant</h3><p class="t-body-m c-secondary d-only">MQTT discovery creates a sensor for each person and camera, so automations work without a custom integration.</p><p class="t-body-s c-secondary m-only">MQTT discovery: a sensor for each person.</p></div>
      <pre class="code d-only">binary_sensor.ada_seen: on
sensor.ada_last_camera: front_door</pre>
      <p class="way-chips d-only"><span class="chip">MQTT discovery</span><span class="chip">Node-RED ready</span></p>
    </article>
  </div>
</section>

<section class="alerts d-only">
  <div class="alerts-copy">
    <div class="alerts-head">
      <p class="t-caps c-known">Alerts</p>
      <h2 class="t-h1">Alerts on your phone, with nothing new to sign up for.</h2>
      <p class="t-body-l c-secondary">Sightry sends through Apprise, so ntfy, Gotify, Pushover, Telegram, Discord, email and plain webhooks all work. Alerts are text-only by default. You choose, per destination, whether a thumbnail goes with them.</p>
    </div>
    <ul class="targets">
      <li><svg class="icon icon-20" aria-hidden="true"><use href="assets/icons.svg#bell"></use></svg><span>ntfy, self-hosted</span><span class="chip chip-known">Stays on your network</span></li>
      <li><svg class="icon icon-20" aria-hidden="true"><use href="assets/icons.svg#home"></use></svg><span>Home Assistant</span><span class="chip chip-known">Stays on your network</span></li>
      <li><svg class="icon icon-20" aria-hidden="true"><use href="assets/icons.svg#plug"></use></svg><span>MQTT and webhooks</span><span class="chip chip-known">Stays on your network</span></li>
      <li><svg class="icon icon-20" aria-hidden="true"><use href="assets/icons.svg#send"></use></svg><span>Telegram, Pushover, Discord</span><span class="chip chip-warn">Leaves your machine</span></li>
    </ul>
  </div>
  <div class="phone" aria-hidden="true">
    <div class="phone-screen">
      <p class="t-label-m c-secondary phone-date">Friday 27 November</p>
      <p class="t-display-l phone-time">08:24</p>
      <div class="notif n1"><p class="notif-top t-mono-s c-tertiary"><span>SIGHTRY · NTFY</span><span>now</span></p><p class="t-label-m">Ada is at the front door</p><p class="t-body-s c-secondary">Front door · score 0.86</p></div>
      <div class="notif n2"><p class="notif-top t-mono-s c-tertiary"><span>SIGHTRY · NTFY</span><span>14m ago</span></p><p class="t-label-m">Sam arrived</p><p class="t-body-s c-secondary">Driveway · score 0.81</p></div>
      <p class="t-caps c-tertiary phone-caption">Text-only by default</p>
    </div>
  </div>
</section>
```

2. In `site/landing.css`, find the line `/* slot:ways */` (top level). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
/* Three ways to run */
.ways { display: flex; flex-direction: column; gap: 48px; padding: 64px 120px 128px; }
.ways-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; max-width: 1200px; }
.way { display: flex; flex-direction: column; gap: 20px; }
.way-text { display: flex; flex-direction: column; gap: 20px; }
.way-chips { display: flex; flex-wrap: wrap; gap: 8px; }

/* Alerts */
.alerts { display: flex; align-items: center; gap: 96px; padding: 128px 120px; background: var(--bg-surface); }
.alerts-copy { display: flex; flex-direction: column; gap: 32px; flex: 1 1 784px; }
.alerts-head { display: flex; flex-direction: column; gap: 20px; max-width: 600px; }
.targets { display: flex; flex-direction: column; gap: 8px; }
.targets li { display: flex; align-items: center; gap: 12px; padding: 14px 16px; border-radius: var(--radius-m); background: var(--bg-raised); font: 500 14px/1.3 var(--font-sans); }
.targets li .icon { color: var(--text-secondary); }
.targets li span:nth-of-type(1) { flex: 1; }
.phone { position: relative; flex: none; width: 320px; height: 620px; border-radius: 48px; background: var(--bg-canvas); }
.phone-screen { position: absolute; inset: 8px; border-radius: 40px; background: var(--bg-surface); }
.phone-screen > * { position: absolute; }
.phone-date { left: 0; right: 0; top: 56px; text-align: center; }
.phone-time { left: 0; right: 0; top: 72px; text-align: center; }
.notif { left: 12px; width: 280px; display: flex; flex-direction: column; gap: 4px; padding: 12px 14px; border-radius: var(--radius-l); background: var(--bg-overlay); }
.notif.n1 { top: 300px; }
.notif.n2 { top: 396px; }
.notif-top { display: flex; justify-content: space-between; gap: 8px; }
.phone-caption { left: 84px; top: 548px; }
```

3. In `site/landing.css`, find the line `/* slot:ways-1279 */` (inside `@media (max-width: 1279px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .alerts .phone { display: none; }
```

4. In `site/landing.css`, find the line `/* slot:ways-1023 */` (inside `@media (max-width: 1023px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .ways-cards { grid-template-columns: 1fr; }
```

5. In `site/landing.css`, find the line `/* slot:ways-767 */` (inside `@media (max-width: 767px)`). It appears exactly once. Replace that whole line with exactly these lines, keeping their indentation:

```css
  .ways { gap: 12px; padding: 24px 20px 56px; }
  .way { flex-direction: row; gap: 14px; padding: 18px; border-radius: var(--radius-l); }
  .way .icon { width: 22px; height: 22px; }
  .way-text { gap: 4px; }
  .way-text .t-h3 { font: 600 16px/1.35 var(--font-sans); letter-spacing: -0.002em; }
```

6. Append exactly this text to the end of `backend/tests/test_landing.py` (keep the blank lines at its start, so there are two blank lines before each new `def`):

```python


def test_ways_card_sections():
    _has_section("ways", [], [])
    _has_section(
        "alerts",
        [
            "Run it on its own, or as the face layer for what you already use.",
            "Alerts on your phone, with nothing new to sign up for.",
        ],
        [".ways", ".way", ".alerts", ".phone"],
    )
```

## Acceptance criteria

- THE landing SHALL render the three ways to run Sightry and the alerts section with the phone mock, with the Figma copy and the section's styles (test: "test_ways_card_sections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T114`.
The last line must be `GATE PASS T114`. On `GATE FAIL T114 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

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

- `verify.ps1 -Card T114` prints `GATE PASS T114`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T114: Fill the three-ways and alerts sections
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
