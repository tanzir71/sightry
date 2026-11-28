# T125: Restyle the report viewer

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T125 (build), phase 8 |
| Depends on | T124 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R25 |

**Create:** none

**Modify:** `site/app/js/views/report.js`, `site/app/tests/views-report.test.js`, `site/app/tests/views-flat.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T125`):

1. `node --test --test-reporter=tap site/app/tests/views-report.test.js` -> exit 0, output contains `# pass 4`, output contains `# fail 0`
2. `node --test --test-reporter=tap site/app/tests/views-flat.test.js` -> exit 0, output contains `# pass 1`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`views/report.js` renders the Figma report viewer (title from cameras and day, stat cards, sightings newest first, sightings per person); `views-report.test.js` and `views-flat.test.js` pass.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. `views-flat.test.js` renders every view and checks none emits inline styles, scripts or italic elements. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
 * @typedef {{at:string, personId:string, name:string, score:number, camera?:string}} Sighting  camera defaults to 'Webcam'
```

## Current state

`site/app/js/views/report.js` is the v0.2 view. This card replaces it and both tests.

## Steps

1. Replace the whole content of `site/app/js/views/report.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Read-only viewer for an exported session report (Figma "Web · 4 Report viewer").
import { escapeHtml, icon, initial } from './shell.js';

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

export function reportTitle(report) {
  const cameras = [...new Set(report.sightings.map((s) => s.camera || 'Webcam'))];
  const names = cameras.length === 0 ? 'Webcam' : cameras.length === 1 ? cameras[0] : `${cameras.slice(0, -1).join(', ')} and ${cameras[cameras.length - 1].toLowerCase()}`;
  const day = String(report.exportedAt).slice(0, 10).split('-');
  const date = day.length === 3 ? `${Number(day[2])} ${MONTHS[Number(day[1]) - 1]}` : '';
  return date ? `${names}, ${date}` : names;
}

function byPerson(report) {
  const counts = new Map();
  for (const s of report.sightings) counts.set(s.name, (counts.get(s.name) || 0) + 1);
  return [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}

export function renderReport({ report, error, fileName }) {
  const err = error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '';
  if (!report) {
    return '<div class="report-inner"><div class="report-head"><div class="report-title"><p class="t-caps c-known">Session report · read-only</p><h1 class="t-h1">Open a Sightry report</h1>'
      + '<p class="t-mono-s c-tertiary">Exports contain names, cameras, times and scores. Never faces or frames.</p></div>'
      + `<button type="button" class="btn btn-secondary" data-action="open-report">Open a report file${icon('upload')}</button></div>${err}</div>`;
  }
  const rows = byPerson(report);
  const max = rows.length ? rows[0][1] : 1;
  const cameras = new Set(report.sightings.map((s) => s.camera || 'Webcam')).size;
  const stat = (value, label) => `<div class="stat-card"><div class="stat"><span class="stat-value">${value}</span><span class="stat-label">${label}</span></div></div>`;
  const newest = [...report.sightings].sort((a, b) => b.at.localeCompare(a.at));
  return '<div class="report-inner">'
    + '<div class="report-head"><div class="report-title"><p class="t-caps c-known">Session report · read-only</p>'
    + `<h1 class="t-h1">${escapeHtml(reportTitle(report))}</h1>`
    + `<p class="t-mono-s c-tertiary">${escapeHtml(fileName || 'sightry-session.json')} · opened from a file on this computer</p></div>`
    + '<span class="chip">No images inside</span></div>'
    + err
    + `<div class="stats">${stat(report.sightings.length, 'Sightings')}${stat(report.people.length, 'People')}${stat(cameras, 'Cameras')}${stat(0, 'Images in file')}</div>`
    + '<div class="report-grid">'
    + `<section class="report-card report-sightings"><h2 class="t-caps c-tertiary">Sightings</h2><ul>${newest.map((s) => `<li class="event-row"><span class="avatar">${initial(s.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(s.name)}</span><span class="event-meta">${escapeHtml(s.camera || 'Webcam')} · ${s.score.toFixed(2)}</span></span><time class="event-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul></section>`
    + `<section class="report-card report-people"><h2 class="t-caps c-tertiary">By person</h2><ul class="bars">${rows.map(([name, count]) => `<li><span class="bar-row"><span class="t-label-m">${escapeHtml(name)}</span><span class="t-mono-m c-secondary">${count}</span></span><progress class="bar bar-8" max="${max}" value="${count}"></progress></li>`).join('')}</ul>`
    + '<p class="t-body-s c-tertiary">Exports contain names, cameras, times and scores. Never faces or frames. Opening one here does not upload it anywhere.</p></section>'
    + '</div></div>';
}
```

2. Replace the whole content of `site/app/tests/views-report.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderReport, reportTitle } from '../js/views/report.js';

const report = {
  format: 'sightry-report/v1',
  exportedAt: '2026-11-27T19:00:00',
  people: [{ id: 'p1', name: 'Ada' }, { id: 'p2', name: 'Bo' }],
  sightings: [
    { at: '2026-11-27T08:24:10', personId: 'p1', name: 'Ada', score: 0.86, camera: 'Front door' },
    { at: '2026-11-27T18:42:00', personId: 'p2', name: 'Bo', score: 0.51, camera: 'Hallway' },
    { at: '2026-11-27T12:40:00', personId: 'p1', name: 'Ada', score: 0.8 },
  ],
  dropped: 12,
};

test('reportTitle names the cameras and the export day', () => {
  assert.equal(reportTitle(report), 'Front door, Hallway and webcam, 27 November');
  assert.equal(reportTitle({ ...report, sightings: [] }), 'Webcam, 27 November');
});

test('renderReport without a report shows the open prompt', () => {
  const html = renderReport({ report: null, error: null });
  assert.match(html, /<h1 class="t-h1">Open a Sightry report<\/h1>/);
  assert.match(html, /data-action="open-report">Open a report file<svg/);
  assert.doesNotMatch(html, /class="stats"/);
});

test('renderReport shows stats, newest sightings first and bars sorted by count', () => {
  const html = renderReport({ report, error: null, fileName: 'sightry-export-2026-11-27.json' });
  assert.match(html, /sightry-export-2026-11-27.json · opened from a file on this computer/);
  assert.match(html, /<span class="stat-value">3<\/span><span class="stat-label">Sightings<\/span>/);
  assert.match(html, /<span class="stat-value">3<\/span><span class="stat-label">Cameras<\/span>/);
  assert.match(html, /<span class="stat-value">0<\/span><span class="stat-label">Images in file<\/span>/);
  assert.ok(html.indexOf('datetime="2026-11-27T18:42:00"') < html.indexOf('datetime="2026-11-27T08:24:10"'));
  assert.match(html, /<span class="t-label-m">Ada<\/span><span class="t-mono-m c-secondary">2<\/span><\/span><progress class="bar bar-8" max="2" value="2">/);
  assert.ok(html.indexOf('t-label-m">Ada') < html.indexOf('t-label-m">Bo'));
});

test('renderReport shows an escaped error', () => {
  assert.match(renderReport({ report: null, error: 'Bad <file>' }), /role="alert">Bad &lt;file&gt;</);
});
```

3. Replace the whole content of `site/app/tests/views-flat.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderFirstRun, renderTopbar } from '../js/views/shell.js';
import { renderPeople } from '../js/views/people.js';
import { renderAlert, renderCounters, renderPauseButton, renderSheet, renderWatch } from '../js/views/watch.js';
import { renderReport } from '../js/views/report.js';

const sighting = { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.86 };
const outputs = [
  renderTopbar({ route: 'watch', requests: 0, watching: true }),
  renderTopbar({ route: 'report', requests: 0, watching: false, canOpenReport: true }),
  renderFirstRun({ steps: [{ id: 'a', label: 'A', detail: 'b', state: 'loading', percent: 5 }], error: 'x', ready: false }),
  renderPeople({ people: [{ id: 'p1', name: 'Ada', embeddings: [[1]], createdAt: 't' }], draft: { name: '', personId: null, shots: 1 }, message: 'm', folderSupported: true }),
  renderWatch({ sightings: [sighting], threshold: 0.4, notify: true, now: 'x' }),
  renderCounters({ seen: 1, dropped: 2 }),
  renderAlert(sighting, 1),
  renderSheet({ sighting, index: 1, running: true }),
  renderPauseButton(true),
  renderReport({ report: { format: 'sightry-report/v1', exportedAt: 't', people: [], sightings: [sighting], dropped: 0 }, error: null }),
];

test('no view emits inline styles, scripts or italic elements', () => {
  for (const html of outputs) {
    assert.doesNotMatch(html, /style=|<script|<i>|<i |<em>/);
  }
});
```

## Acceptance criteria

- THE code SHALL satisfy: reportTitle names the cameras and the export day (test: "reportTitle names the cameras and the export day")
- THE code SHALL satisfy: renderReport without a report shows the open prompt (test: "renderReport without a report shows the open prompt")
- THE code SHALL satisfy: renderReport shows stats, newest sightings first and bars sorted by count (test: "renderReport shows stats, newest sightings first and bars sorted by count")
- THE code SHALL satisfy: renderReport shows an escaped error (test: "renderReport shows an escaped error")
- THE code SHALL satisfy: no view emits inline styles, scripts or italic elements (test: "no view emits inline styles, scripts or italic elements")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T125`.
The last line must be `GATE PASS T125`. On `GATE FAIL T125 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T125` prints `GATE PASS T125`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T125: Restyle the report viewer
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
