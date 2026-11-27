# T018: Render the top bar and first-run screen, and write the full stylesheet

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T018 (build), phase 4 |
| Depends on | C3 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R7, R13 |

**Create:** `site/app/tests/views-shell.test.js`

**Modify:** `site/app/js/views/shell.js`, `site/app/app.css`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T018`):

1. `node --test --test-reporter=tap site/app/tests/views-shell.test.js` -> exit 0, output contains `# pass 5`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/views/shell.js` is implemented and `site/app/tests/views-shell.test.js` passes (5 tests).

## Context

Phase 4. Views are pure functions returning HTML strings; `app.js` (S005) puts them into the page and handles every `data-action` click. `escapeHtml` is shared by all views. `app.css` follows the Figma file "Sightry" (page "Web app · GitHub Pages"): flat colour fills only, no gradients, no shadows, no italics, no inline styles (the page CSP forbids them).

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ROUTES = Object.freeze(['watch', 'people', 'report']);
```

## Current state

`site/app/js/views/shell.js` is the stub from T002:

```js
// Top bar and first-run screen. Implemented by card T018.

export function escapeHtml(value) {
  throw new Error('T018');
}

export function renderTopbar({ route, requests, watching }) {
  throw new Error('T018');
}

export function renderFirstRun({ steps, error, ready }) {
  throw new Error('T018');
}
```

`site/app/app.css` is the placeholder from T002:

```css
/* Sightry Web styles. Written in full by card T018. */
```

## Steps

1. Create `site/app/tests/views-shell.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { escapeHtml, renderTopbar, renderFirstRun } from '../js/views/shell.js';

test('escapeHtml escapes the five HTML characters', () => {
  assert.equal(escapeHtml(`<a href="x">'&'</a>`), '&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;');
});

test('renderTopbar marks the active route and shows the request count', () => {
  const html = renderTopbar({ route: 'people', requests: 0, watching: false });
  assert.match(html, /class="tab is-active" data-action="route" data-route="people">People</);
  assert.match(html, /0 requests since models loaded/);
  assert.doesNotMatch(html, /Keep this tab open/);
});

test('renderTopbar shows the keep-open chip while watching', () => {
  assert.match(renderTopbar({ route: 'watch', requests: 3, watching: true }), /Keep this tab open/);
});

test('renderFirstRun disables the start buttons until ready', () => {
  const steps = [{ id: 'runtime', label: 'Runtime', detail: '0.4 MB', state: 'done' }];
  const waiting = renderFirstRun({ steps, error: null, ready: false });
  assert.match(waiting, /data-action="start-camera" disabled/);
  assert.match(waiting, /class="asset is-done"/);
  const ready = renderFirstRun({ steps, error: null, ready: true });
  assert.doesNotMatch(ready, /disabled/);
});

test('renderFirstRun escapes and shows an error', () => {
  const html = renderFirstRun({ steps: [], error: 'Could not load <x>.', ready: false });
  assert.match(html, /role="alert">Could not load &lt;x&gt;\.</);
});
```

2. Replace the whole content of `site/app/js/views/shell.js` with exactly this content:

```js
// Top bar and first-run screen.
import { ROUTES } from '../contracts.js';

const ROUTE_LABELS = { watch: 'Watch', people: 'People', report: 'Report' };
const STEP_LABELS = { waiting: 'Queued', loading: 'Loading', done: 'Ready' };

export function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function renderTopbar({ route, requests, watching }) {
  const tabs = ROUTES.map((r) => `<button type="button" class="tab${r === route ? ' is-active' : ''}" data-action="route" data-route="${r}">${ROUTE_LABELS[r]}</button>`).join('');
  const keepOpen = watching ? '<span class="chip chip-warn">Keep this tab open</span>' : '';
  return `<a class="brand" href="../" aria-label="Sightry home"><span class="mark" aria-hidden="true"></span><b>Sightry</b></a>`
    + `<nav class="tabs" aria-label="Sections">${tabs}</nav>`
    + `<div class="status">${keepOpen}<span class="chip chip-known" id="network-pill">${requests} requests since models loaded</span></div>`;
}

export function renderFirstRun({ steps, error, ready }) {
  const items = steps.map((s) => `<li class="asset is-${s.state}"><span class="asset-name">${escapeHtml(s.label)}</span><span class="asset-detail">${escapeHtml(s.detail)}</span><span class="asset-state">${STEP_LABELS[s.state]}</span></li>`).join('');
  const disabled = ready ? '' : ' disabled';
  return '<div class="firstrun-inner">'
    + '<span class="mark mark-lg" aria-hidden="true"></span>'
    + '<p class="eyebrow">Sightry Web</p>'
    + '<h1>Everything happens in this tab.</h1>'
    + '<p class="lead">Sightry downloads two small face models from this site, once. After that, recognition runs on your device and the page makes no network requests.</p>'
    + `<ul class="assets">${items}</ul>`
    + '<ul class="promises"><li>Camera frames stay in memory and are never saved.</li><li>People you enroll are stored in this browser only.</li><li>Unknown faces are dropped the moment they are compared.</li></ul>'
    + (error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '')
    + `<div class="actions"><button type="button" class="btn btn-primary" data-action="start-camera"${disabled}>Allow camera and continue</button><button type="button" class="btn btn-secondary" data-action="use-video-file"${disabled}>Use a video file instead</button></div>`
    + '<p class="fine">Already running Sightry on this computer? Your local dashboard is at http://127.0.0.1:8420.</p>'
    + '</div>';
}
```

3. Replace the whole content of `site/app/app.css` with exactly this content:

```css
/* Sightry Web. Flat colour fills only. Tokens mirror the Figma file "Sightry", page "Web app". */
:root {
  --bg-canvas: #0b0e10;
  --bg-surface: #12171a;
  --bg-raised: #1a2125;
  --bg-overlay: #242c31;
  --line-subtle: #283135;
  --text-primary: #edf0ee;
  --text-secondary: #a3adb1;
  --text-tertiary: #6e797e;
  --known: #86efc5;
  --known-bg: #163a2e;
  --on-known: #05231a;
  --warn: #f0c56e;
  --warn-bg: #372d16;
  --radius-s: 6px;
  --radius-m: 10px;
  --radius-l: 16px;
  --sans: "Host Grotesk", system-ui, -apple-system, "Segoe UI", sans-serif;
  --mono: "Geist Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;
}
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; height: 100%; }
body { background: var(--bg-canvas); color: var(--text-primary); font: 400 13px/1.5 var(--sans); -webkit-font-smoothing: antialiased; }
em, i, cite, var, address { font-style: normal; }
[hidden] { display: none !important; }
h1, h2, h3 { margin: 0; font-weight: 600; letter-spacing: -0.02em; }
h1 { font-size: 34px; line-height: 1.2; }
h2 { font-size: 20px; line-height: 1.3; }
h3 { font-size: 12px; font-family: var(--mono); font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-tertiary); margin-top: 24px; }
p { margin: 0; }
button, input { font: inherit; color: inherit; }
:focus-visible { outline: 2px solid var(--known); outline-offset: 2px; }

.topbar { height: 58px; display: flex; align-items: center; gap: 32px; padding: 0 24px; border-bottom: 1px solid var(--line-subtle); }
.brand { display: flex; align-items: center; gap: 10px; color: var(--text-primary); text-decoration: none; font-size: 16px; }
.mark { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line-subtle); background: var(--bg-raised); display: inline-grid; place-items: center; }
.mark::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--known); }
.mark-lg { width: 40px; height: 40px; }
.tabs { display: flex; gap: 4px; }
.tab { border: 0; background: transparent; color: var(--text-secondary); padding: 8px 14px; border-radius: var(--radius-s); font-weight: 500; font-size: 14px; cursor: pointer; }
.tab:hover { color: var(--text-primary); }
.tab.is-active { background: var(--bg-raised); color: var(--text-primary); }
.status { margin-left: auto; display: flex; gap: 8px; align-items: center; }
.chip { display: inline-flex; align-items: center; height: 24px; padding: 0 10px; border-radius: 999px; font: 500 12px/1 var(--mono); background: var(--bg-raised); color: var(--text-secondary); }
.chip-known { background: var(--known-bg); color: var(--known); }
.chip-warn { background: var(--warn-bg); color: var(--warn); }

.btn { height: 42px; padding: 0 18px; border-radius: var(--radius-m); border: 1px solid transparent; font-weight: 500; font-size: 14px; cursor: pointer; }
.btn[disabled] { opacity: 0.45; cursor: not-allowed; }
.btn-primary { background: var(--known); color: var(--on-known); }
.btn-secondary { background: var(--bg-raised); border-color: var(--line-subtle); color: var(--text-primary); }
.btn-ghost { background: transparent; color: var(--text-secondary); height: 32px; padding: 0 10px; }
.btn-ghost:hover { color: var(--text-primary); }
.actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }

.firstrun { min-height: calc(100% - 58px); display: grid; place-items: center; padding: 48px 24px; }
.firstrun-inner { width: min(600px, 100%); }
.eyebrow { font: 500 11px/1.4 var(--mono); text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-tertiary); margin-top: 28px; }
.firstrun h1 { margin-top: 12px; }
.lead { font-size: 16px; line-height: 1.6; color: var(--text-secondary); margin-top: 12px; }
.assets { list-style: none; padding: 0; margin: 28px 0 0; display: grid; gap: 8px; }
.asset { display: grid; grid-template-columns: auto 1fr auto; gap: 12px; align-items: center; padding: 14px 16px; background: var(--bg-surface); border: 1px solid var(--line-subtle); border-radius: var(--radius-m); }
.asset-name { font-weight: 500; font-size: 14px; }
.asset-detail, .asset-state { font: 400 12px/1.45 var(--mono); color: var(--text-tertiary); }
.asset.is-loading .asset-state { color: var(--warn); }
.asset.is-done .asset-state { color: var(--known); }
.promises { list-style: none; padding: 0; margin: 28px 0 0; display: grid; gap: 10px; color: var(--text-secondary); font-size: 14px; }
.promises li { padding-left: 22px; position: relative; }
.promises li::before { content: ""; position: absolute; left: 2px; top: 6px; width: 8px; height: 8px; border-radius: 2px; background: var(--known); }
.fine { font-size: 12px; color: var(--text-tertiary); margin-top: 16px; }
.error { margin-top: 16px; padding: 10px 14px; border-radius: var(--radius-s); background: var(--warn-bg); color: var(--warn); }

.workspace { display: grid; grid-template-columns: 1fr 360px; gap: 16px; padding: 16px 24px 24px; height: calc(100% - 58px); }
.stage { position: relative; background: var(--bg-surface); border: 1px solid var(--line-subtle); border-radius: var(--radius-l); overflow: hidden; min-height: 320px; }
.stage video, .stage .overlay { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
.hud { position: absolute; left: 20px; bottom: 16px; font: 500 11px/1.4 var(--mono); text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-secondary); background: var(--bg-canvas); padding: 4px 8px; border-radius: var(--radius-s); }
.panel { background: var(--bg-surface); border: 1px solid var(--line-subtle); border-radius: var(--radius-l); padding: 20px; overflow-y: auto; }
.empty { color: var(--text-tertiary); margin-top: 12px; }
.message { margin-top: 12px; color: var(--warn); }
.hint { color: var(--text-tertiary); margin-top: 10px; }
.field { display: grid; gap: 6px; margin-top: 20px; font-size: 12px; color: var(--text-secondary); }
.field input { height: 42px; padding: 0 12px; border-radius: var(--radius-m); border: 1px solid var(--line-subtle); background: var(--bg-canvas); font-size: 14px; color: var(--text-primary); }
.shots { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-top: 16px; }
.shot { aspect-ratio: 1; border-radius: var(--radius-s); border: 1px dashed var(--line-subtle); }
.shot.is-filled { border: 1px solid var(--known); background: var(--known-bg); }

.people, .sightings { list-style: none; padding: 0; margin: 12px 0 0; display: grid; gap: 2px; }
.person, .sighting { display: grid; grid-template-columns: 32px 1fr auto auto; gap: 12px; align-items: center; padding: 10px 8px; border-radius: var(--radius-s); }
.person:hover, .sighting:hover { background: var(--bg-raised); }
.avatar { width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center; background: var(--bg-overlay); color: var(--text-secondary); font: 500 13px/1 var(--mono); }
.person-name, .sighting-name { font-weight: 500; font-size: 14px; }
.person-meta, .sighting-meta, .sighting-time { font: 400 12px/1.45 var(--mono); color: var(--text-tertiary); }
.sighting-meta { color: var(--known); }
.counter { margin-top: 16px; font: 400 12px/1.45 var(--mono); color: var(--text-tertiary); }
.counter b { color: var(--text-primary); font-weight: 500; }
.setting { display: flex; justify-content: space-between; margin-top: 24px; font-weight: 500; font-size: 14px; }
.setting output { font-family: var(--mono); color: var(--known); }
input[type="range"] { width: 100%; margin-top: 10px; accent-color: var(--known); }
.setting-scale { display: flex; justify-content: space-between; font-size: 12px; color: var(--text-tertiary); }
.toggle { display: flex; align-items: center; gap: 10px; margin-top: 24px; font-weight: 500; font-size: 14px; }
.toggle input { accent-color: var(--known); width: 18px; height: 18px; }

.report { padding: 32px 24px; }
.report-inner { width: min(1200px, 100%); margin: 0 auto; }
.report-head { display: flex; justify-content: space-between; align-items: end; gap: 24px; }
.report-head .eyebrow { margin-top: 0; }
.report-head h1 { margin-top: 8px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 32px 0 0; }
.stats div { background: var(--bg-surface); border: 1px solid var(--line-subtle); border-radius: var(--radius-m); padding: 24px; }
.stats dt { font: 500 11px/1.4 var(--mono); text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-tertiary); }
.stats dd { margin: 8px 0 0; font-size: 28px; font-weight: 600; }
.report-grid { display: grid; grid-template-columns: 1.8fr 1fr; gap: 16px; margin-top: 16px; }
.report-card { background: var(--bg-surface); border: 1px solid var(--line-subtle); border-radius: var(--radius-m); padding: 20px; }
.report-card h2 { font: 500 11px/1.4 var(--mono); text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-tertiary); }
.bars { list-style: none; padding: 0; margin: 16px 0 0; display: grid; gap: 18px; }
.bar { display: grid; grid-template-columns: 1fr auto; gap: 8px; }
.bar-name { font-weight: 500; font-size: 14px; }
.bar-count { font-family: var(--mono); color: var(--text-secondary); }
.bar progress { grid-column: 1 / -1; width: 100%; height: 8px; appearance: none; border: 0; border-radius: 999px; background: var(--bg-raised); overflow: hidden; }
.bar progress::-webkit-progress-bar { background: var(--bg-raised); }
.bar progress::-webkit-progress-value { background: var(--known); }
.bar progress::-moz-progress-bar { background: var(--known); }

@media (max-width: 900px) {
  .topbar { gap: 16px; padding: 0 16px; }
  .brand b, #network-pill { display: none; }
  .workspace { grid-template-columns: 1fr; height: auto; padding: 12px 16px; }
  .stage { aspect-ratio: 3 / 4; }
  .stats { grid-template-columns: repeat(2, 1fr); }
  .report-grid { grid-template-columns: 1fr; }
  .report-head { flex-direction: column; align-items: start; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
```

4. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL escape &, <, >, double and single quotes in every user-supplied string (test: "escapeHtml escapes the five HTML characters")
- THE SYSTEM SHALL mark the active tab and show the number of requests since the models loaded (test: "renderTopbar marks the active route and shows the request count")
- WHILE watching THE SYSTEM SHALL show the Keep this tab open chip (test: "renderTopbar shows the keep-open chip while watching")
- WHILE the models are loading THE SYSTEM SHALL disable both start buttons and show each asset's state (test: "renderFirstRun disables the start buttons until ready")
- IF loading fails THEN THE SYSTEM SHALL show the escaped error as an alert (test: "renderFirstRun escapes and shows an error")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T018`.
The last line must be `GATE PASS T018`. On `GATE FAIL T018 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not use gradients, box-shadow or italic text anywhere in app.css.
- Do not import from any file except `./contracts.js` and the modules this card names.
- Do not use `document`, `window` or `navigator` in this module; it must run in Node tests.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T018` prints `GATE PASS T018`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T018: Render the top bar and first-run screen, and write the full stylesheet
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
