# T124: Restyle the watch panel, counters, alert and mobile sheet

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T124 (build), phase 8 |
| Depends on | T123 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R25 |

**Create:** none

**Modify:** `site/app/js/views/watch.js`, `site/app/tests/views-watch.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T124`):

1. `node --test --test-reporter=tap site/app/tests/views-watch.test.js` -> exit 0, output contains `# pass 6`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`views/watch.js` renders the Figma watch panel, the seen/dropped counters, the on-camera alert card, the mobile bottom sheet and the pause button; `views-watch.test.js` passes.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
 * @typedef {{at:string, personId:string, name:string, score:number, camera?:string}} Sighting  camera defaults to 'Webcam'
```

```js
// site/app/js/contracts.js
export const MATCH = Object.freeze({ threshold: 0.40, minThreshold: 0.30, maxThreshold: 0.60, ... });
```

## Current state

`site/app/js/views/watch.js` is the v0.2 view (renderWatch only). This card replaces it and its test.

## Steps

1. Replace the whole content of `site/app/js/views/watch.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Watch: side panel, stage counters, the stage alert card and the mobile sheet (Figma "Web · 3 Watch", "Web · 5 Mobile watch").
import { MATCH } from '../contracts.js';
import { escapeHtml, icon, initial, snapshot } from './shell.js';

// "now" within a minute of nowIso, otherwise HH:MM from the local ISO timestamp.
export function shortTime(at, nowIso) {
  const age = (Date.parse(nowIso) - Date.parse(at)) / 1000;
  return age >= 0 && age < 60 ? 'now' : String(at).slice(11, 16);
}

export function renderWatch({ sightings, threshold, notify, now }) {
  const rows = sightings.length === 0
    ? '<p class="t-body-s c-tertiary empty">Nobody recognized yet.</p>'
    : `<ul class="sightings">${sightings.slice(0, 20).map((s) => `<li class="event-row"><span class="avatar">${initial(s.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(s.name)}</span><span class="event-meta">${escapeHtml(s.camera || 'Webcam')} · ${s.score.toFixed(2)}</span></span><time class="event-time" datetime="${escapeHtml(s.at)}">${escapeHtml(shortTime(s.at, now))}</time></li>`).join('')}</ul>`;
  return '<p class="t-caps c-tertiary">Seen today</p>'
    + rows
    + '<hr class="divider">'
    + '<p class="t-caps c-tertiary">Alerts</p>'
    + `<label class="setting-row"><span class="t-label-m">Browser notifications</span><input type="checkbox" class="toggle" data-action="notify"${notify ? ' checked' : ''}></label>`
    + '<p class="t-body-s c-tertiary">Only while this tab is open. For phone alerts when you are away, install the local app.</p>'
    + '<hr class="divider">'
    + `<div class="threshold"><div class="setting-row"><label class="t-label-m" for="threshold">Match threshold</label><output class="t-mono-m c-known" id="threshold-value">${threshold.toFixed(2)}</output></div>`
    + `<input id="threshold" class="slider" type="range" min="${MATCH.minThreshold.toFixed(2)}" max="${MATCH.maxThreshold.toFixed(2)}" step="0.01" value="${threshold.toFixed(2)}">`
    + '<div class="setting-scale"><span>More alerts</span><span>Fewer false matches</span></div></div>'
    + '<div class="panel-spacer"></div>'
    + `<button type="button" class="btn btn-s btn-secondary panel-export" data-action="export">Export session (.json)${icon('download')}</button>`;
}

export function renderCounters({ seen, dropped }) {
  return `<span>Seen&nbsp;&nbsp;${seen}</span><span>Dropped&nbsp;&nbsp;${dropped}</span><span>Saved to disk&nbsp;&nbsp;0</span>`;
}

export function renderAlert(sighting, index) {
  if (!sighting) return '';
  return `<div class="alert-card">${snapshot(index, 'size-48')}<div class="alert-body"><p class="alert-title">${escapeHtml(sighting.name)} is here</p><p class="alert-meta">${sighting.score.toFixed(2)} · ${MATCH.requiredHits} of ${MATCH.windowSize} samples · now</p></div><button type="button" class="icon-button" data-action="dismiss-alert" aria-label="Dismiss">${icon('x')}</button></div>`;
}

export function renderSheet({ sighting, index, running }) {
  const toggle = running
    ? `<button type="button" class="btn btn-secondary" data-action="pause">Pause${icon('pause')}</button>`
    : `<button type="button" class="btn btn-secondary" data-action="resume">Resume${icon('webcam')}</button>`;
  return (sighting ? renderAlert(sighting, index) : '<p class="t-body-s c-tertiary">Recognized people appear here.</p>')
    + '<span class="chip chip-warn">Keep the screen on while watching</span>'
    + `<div class="sheet-actions">${toggle}<button type="button" class="btn btn-secondary" data-action="route" data-route="people">People</button></div>`;
}

export function renderPauseButton(running) {
  return running
    ? `<button type="button" class="btn btn-s btn-secondary" data-action="pause">Pause${icon('pause')}</button>`
    : `<button type="button" class="btn btn-s btn-secondary" data-action="resume">Resume${icon('webcam')}</button>`;
}
```

2. Replace the whole content of `site/app/tests/views-watch.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderAlert, renderCounters, renderPauseButton, renderSheet, renderWatch, shortTime } from '../js/views/watch.js';

const sam = { at: '2026-11-27T12:00:00', personId: 's', name: 'Sam', score: 0.881, camera: 'Webcam' };
const ada = { at: '2026-11-27T11:02:00', personId: 'a', name: 'Ada', score: 0.84 };

test('shortTime says now within a minute, otherwise HH:MM', () => {
  assert.equal(shortTime(sam.at, '2026-11-27T12:00:30'), 'now');
  assert.equal(shortTime(ada.at, '2026-11-27T12:00:30'), '11:02');
});

test('renderWatch lists sightings with camera, score and time', () => {
  const html = renderWatch({ sightings: [sam, ada], threshold: 0.45, notify: true, now: '2026-11-27T12:00:10' });
  assert.match(html, /<span class="event-name">Sam<\/span><span class="event-meta">Webcam · 0.88<\/span><\/span><time class="event-time" datetime="2026-11-27T12:00:00">now<\/time>/);
  assert.match(html, /<span class="event-meta">Webcam · 0.84<\/span>/);
  assert.match(html, /class="toggle" data-action="notify" checked/);
  assert.match(html, /<input id="threshold" class="slider" type="range" min="0.30" max="0.60" step="0.01" value="0.45">/);
  assert.match(html, /data-action="export">Export session \(.json\)<svg/);
});

test('renderWatch shows the empty state and at most 20 rows', () => {
  assert.match(renderWatch({ sightings: [], threshold: 0.4, notify: false, now: 'x' }), /Nobody recognized yet\./);
  const many = Array.from({ length: 25 }, () => ada);
  assert.equal((renderWatch({ sightings: many, threshold: 0.4, notify: false, now: 'x' }).match(/class="event-row"/g) || []).length, 20);
});

test('renderCounters always reports zero saved to disk', () => {
  assert.equal(renderCounters({ seen: 3, dropped: 41 }), '<span>Seen&nbsp;&nbsp;3</span><span>Dropped&nbsp;&nbsp;41</span><span>Saved to disk&nbsp;&nbsp;0</span>');
});

test('renderAlert and renderSheet show the latest sighting with its gate evidence', () => {
  assert.equal(renderAlert(null, 0), '');
  const alert = renderAlert(sam, 0);
  assert.match(alert, /<p class="alert-title">Sam is here<\/p><p class="alert-meta">0.88 · 2 of 3 samples · now<\/p>/);
  assert.match(alert, /data-action="dismiss-alert"/);
  const sheet = renderSheet({ sighting: sam, index: 0, running: false });
  assert.match(sheet, /Keep the screen on while watching/);
  assert.match(sheet, /data-action="resume">Resume<svg/);
  assert.match(sheet, /data-route="people">People</);
});

test('renderPauseButton toggles between Pause and Resume', () => {
  assert.match(renderPauseButton(true), /data-action="pause">Pause<svg/);
  assert.match(renderPauseButton(false), /data-action="resume">Resume<svg/);
});
```

## Acceptance criteria

- THE code SHALL satisfy: shortTime says now within a minute, otherwise HH:MM (test: "shortTime says now within a minute, otherwise HH:MM")
- THE code SHALL satisfy: renderWatch lists sightings with camera, score and time (test: "renderWatch lists sightings with camera, score and time")
- THE code SHALL satisfy: renderWatch shows the empty state and at most 20 rows (test: "renderWatch shows the empty state and at most 20 rows")
- THE code SHALL satisfy: renderCounters always reports zero saved to disk (test: "renderCounters always reports zero saved to disk")
- THE code SHALL satisfy: renderAlert and renderSheet show the latest sighting with its gate evidence (test: "renderAlert and renderSheet show the latest sighting with its gate evidence")
- THE code SHALL satisfy: renderPauseButton toggles between Pause and Resume (test: "renderPauseButton toggles between Pause and Resume")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T124`.
The last line must be `GATE PASS T124`. On `GATE FAIL T124 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T124` prints `GATE PASS T124`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T124: Restyle the watch panel, counters, alert and mobile sheet
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
