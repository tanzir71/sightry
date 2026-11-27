# T020: Render the Watch panel

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T020 (build), phase 4 |
| Depends on | T018 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8, R9, R13 |

**Create:** `site/app/tests/views-watch.test.js`

**Modify:** `site/app/js/views/watch.js`

**Read only:** `site/app/js/views/shell.js`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T020`):

1. `node --test --test-reporter=tap site/app/tests/views-watch.test.js` -> exit 0, output contains `# pass 3`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/views/watch.js` is implemented and `site/app/tests/views-watch.test.js` passes (3 tests).

## Context

Phase 4. The Watch route shows the camera with face boxes and this panel. `sightings` is newest first; times are local ISO strings (`YYYY-MM-DDTHH:MM:SS`), shown as HH:MM. The slider range comes from MATCH.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const MATCH = Object.freeze({
  threshold: 0.40,
  minThreshold: 0.30,
  maxThreshold: 0.60,
  windowSize: 3,
  requiredHits: 2,
  cooldownMs: 60000,
  maxPhotosPerPerson: 5,
});

 * @typedef {{id:string, name:string, embeddings:number[][], createdAt:string}} Person
 * @typedef {{personId:string, name:string, score:number}} Match
 * @typedef {{at:string, personId:string, name:string, score:number}} Sighting
```

## Current state

`site/app/js/views/watch.js` is the stub from T002:

```js
// Watch panel: sightings this session, dropped counter, threshold and notifications. Implemented by card T020.

export function renderWatch({ sightings, threshold, notify, dropped, running }) {
  throw new Error('T020');
}
```

## Steps

1. Create `site/app/tests/views-watch.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderWatch } from '../js/views/watch.js';

const sighting = { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.861 };

test('renderWatch shows the empty state, threshold bounds and pause action', () => {
  const html = renderWatch({ sightings: [], threshold: 0.4, notify: false, dropped: 0, running: true });
  assert.match(html, /Nobody recognized yet\./);
  assert.match(html, /<input id="threshold" type="range" min="0.30" max="0.60" step="0.01" value="0.40">/);
  assert.match(html, /data-action="pause">Pause</);
  assert.doesNotMatch(html, /checked/);
});

test('renderWatch lists sightings with score and time', () => {
  const html = renderWatch({ sightings: [sighting], threshold: 0.45, notify: true, dropped: 7, running: false });
  assert.match(html, /<span class="sighting-name">Ada<\/span><span class="sighting-meta">0.86<\/span><time class="sighting-time" datetime="2026-11-28T08:24:10">08:24<\/time>/);
  assert.match(html, /<b id="dropped-count">7<\/b>/);
  assert.match(html, /data-action="notify" checked/);
  assert.match(html, /data-action="resume">Resume</);
});

test('renderWatch shows at most 20 sightings', () => {
  const many = Array.from({ length: 25 }, () => sighting);
  const html = renderWatch({ sightings: many, threshold: 0.4, notify: false, dropped: 0, running: true });
  assert.equal((html.match(/class="sighting"/g) || []).length, 20);
});
```

2. Replace the whole content of `site/app/js/views/watch.js` with exactly this content:

```js
// Watch panel: sightings this session, dropped counter, threshold and notifications.
import { MATCH } from '../contracts.js';
import { escapeHtml } from './shell.js';

export function renderWatch({ sightings, threshold, notify, dropped, running }) {
  const list = sightings.length === 0
    ? '<p class="empty">Nobody recognized yet.</p>'
    : `<ul class="sightings">${sightings.slice(0, 20).map((s) => `<li class="sighting"><span class="avatar" aria-hidden="true">${escapeHtml(s.name.slice(0, 1).toUpperCase())}</span><span class="sighting-name">${escapeHtml(s.name)}</span><span class="sighting-meta">${s.score.toFixed(2)}</span><time class="sighting-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul>`;
  const toggle = running
    ? '<button type="button" class="btn btn-secondary" data-action="pause">Pause</button>'
    : '<button type="button" class="btn btn-secondary" data-action="resume">Resume</button>';
  return '<h2>Seen this session</h2>'
    + list
    + `<p class="counter">Unknown faces dropped: <b id="dropped-count">${dropped}</b></p>`
    + `<div class="setting"><label for="threshold">Match threshold</label><output id="threshold-value">${threshold.toFixed(2)}</output></div>`
    + `<input id="threshold" type="range" min="${MATCH.minThreshold.toFixed(2)}" max="${MATCH.maxThreshold.toFixed(2)}" step="0.01" value="${threshold.toFixed(2)}">`
    + '<div class="setting-scale"><span>More alerts</span><span>Fewer false matches</span></div>'
    + `<label class="toggle"><input type="checkbox" data-action="notify"${notify ? ' checked' : ''}> Browser notifications</label>`
    + '<p class="fine">Only while this tab is open. For phone alerts, install the local app.</p>'
    + `<div class="actions">${toggle}<button type="button" class="btn btn-secondary" data-action="export">Export session</button></div>`;
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHERE nobody was recognised THE SYSTEM SHALL show the empty state, a 0.30-0.60 threshold slider and Pause (test: "renderWatch shows the empty state, threshold bounds and pause action")
- THE SYSTEM SHALL list sightings with score to 2 decimals and HH:MM time, the dropped count and the notify toggle (test: "renderWatch lists sightings with score and time")
- THE SYSTEM SHALL show at most 20 sightings (test: "renderWatch shows at most 20 sightings")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T020`.
The last line must be `GATE PASS T020`. On `GATE FAIL T020 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not redefine `escapeHtml`; import it from `./shell.js`.
- Do not import from any file except `./contracts.js` and the modules this card names.
- Do not use `document`, `window` or `navigator` in this module; it must run in Node tests.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T020` prints `GATE PASS T020`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T020: Render the Watch panel
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
