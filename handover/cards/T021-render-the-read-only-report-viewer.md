# T021: Render the read-only report viewer

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T021 (build), phase 4 |
| Depends on | T018, T019, T020 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R11, R13 |

**Create:** `site/app/tests/views-report.test.js`, `site/app/tests/views-flat.test.js`

**Modify:** `site/app/js/views/report.js`

**Read only:** `site/app/js/views/shell.js`, `site/app/js/views/people.js`, `site/app/js/views/watch.js`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T021`):

1. `node --test --test-reporter=tap site/app/tests/views-report.test.js site/app/tests/views-flat.test.js` -> exit 0, output contains `# pass 4`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/views/report.js` is implemented; `views-report.test.js` (3 tests) and `views-flat.test.js` (1 test) pass.

## Context

Phase 4, last view. The Report route works without models or a camera: the user opens an exported JSON file and sees totals, sightings and per-person bars (`<progress>` elements, because inline width styles are blocked by the CSP). A second test file checks that no view emits inline styles, scripts or italic elements.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
 * @typedef {{format:string, exportedAt:string, people:{id:string, name:string}[],
 *            sightings:Sighting[], dropped:number}} Report
```

## Current state

`site/app/js/views/report.js` is the stub from T002:

```js
// Read-only viewer for an exported session report. Implemented by card T021.

export function renderReport({ report, error }) {
  throw new Error('T021');
}
```

## Steps

1. Create `site/app/tests/views-report.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderReport } from '../js/views/report.js';

const report = {
  format: 'sightry-report/v1',
  exportedAt: '2026-11-28T09:00:00',
  people: [{ id: 'p1', name: 'Ada' }, { id: 'p2', name: 'Bo' }],
  sightings: [
    { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.86 },
    { at: '2026-11-28T08:30:00', personId: 'p2', name: 'Bo', score: 0.51 },
    { at: '2026-11-28T08:40:00', personId: 'p1', name: 'Ada', score: 0.8 },
  ],
  dropped: 12,
};

test('renderReport without a report shows the open prompt', () => {
  const html = renderReport({ report: null, error: null });
  assert.match(html, /Open a Sightry report/);
  assert.match(html, /data-action="open-report"/);
  assert.doesNotMatch(html, /class="stats"/);
});

test('renderReport shows totals and per-person bars sorted by count', () => {
  const html = renderReport({ report, error: null });
  assert.match(html, /<h1>3 sightings<\/h1>/);
  assert.match(html, /<dt>Unknown dropped<\/dt><dd>12<\/dd>/);
  assert.match(html, /<dt>Images in file<\/dt><dd>0<\/dd>/);
  assert.match(html, /<span class="bar-name">Ada<\/span><span class="bar-count">2<\/span><progress max="2" value="2"><\/progress>/);
  assert.ok(html.indexOf('bar-name">Ada') < html.indexOf('bar-name">Bo'));
});

test('renderReport shows an escaped error', () => {
  assert.match(renderReport({ report: null, error: 'Bad <file>' }), /role="alert">Bad &lt;file&gt;</);
});
```

2. Replace the whole content of `site/app/js/views/report.js` with exactly this content:

```js
// Read-only viewer for an exported session report.
import { escapeHtml } from './shell.js';

function byPerson(report) {
  const counts = new Map();
  for (const s of report.sightings) counts.set(s.name, (counts.get(s.name) || 0) + 1);
  return [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}

export function renderReport({ report, error }) {
  const head = '<div class="report-head"><div><p class="eyebrow">Session report · read-only</p>'
    + `<h1>${report ? `${report.sightings.length} sightings` : 'Open a Sightry report'}</h1>`
    + (report ? `<p class="fine">Exported ${escapeHtml(report.exportedAt)}</p>` : '')
    + '</div><button type="button" class="btn btn-secondary" data-action="open-report">Open a report file</button></div>';
  const err = error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '';
  if (!report) {
    return `<div class="report-inner">${head}${err}<p class="empty">Exports contain names, times and scores. Never faces or frames. Opening one here does not upload it anywhere.</p></div>`;
  }
  const rows = byPerson(report);
  const max = rows.length ? rows[0][1] : 1;
  const stats = '<dl class="stats">'
    + `<div><dt>Sightings</dt><dd>${report.sightings.length}</dd></div>`
    + `<div><dt>People</dt><dd>${report.people.length}</dd></div>`
    + `<div><dt>Unknown dropped</dt><dd>${report.dropped}</dd></div>`
    + '<div><dt>Images in file</dt><dd>0</dd></div></dl>';
  const list = `<ul class="sightings">${report.sightings.map((s) => `<li class="sighting"><span class="avatar" aria-hidden="true">${escapeHtml(s.name.slice(0, 1).toUpperCase())}</span><span class="sighting-name">${escapeHtml(s.name)}</span><span class="sighting-meta">${s.score.toFixed(2)}</span><time class="sighting-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul>`;
  const bars = `<ul class="bars">${rows.map(([name, count]) => `<li class="bar"><span class="bar-name">${escapeHtml(name)}</span><span class="bar-count">${count}</span><progress max="${max}" value="${count}"></progress></li>`).join('')}</ul>`;
  return `<div class="report-inner">${head}${err}${stats}<div class="report-grid"><section class="report-card"><h2>Sightings</h2>${list}</section><section class="report-card"><h2>By person</h2>${bars}</section></div></div>`;
}
```

3. Create `site/app/tests/views-flat.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderFirstRun, renderTopbar } from '../js/views/shell.js';
import { renderPeople } from '../js/views/people.js';
import { renderWatch } from '../js/views/watch.js';
import { renderReport } from '../js/views/report.js';

const sighting = { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.86 };
const outputs = [
  renderTopbar({ route: 'watch', requests: 0, watching: true }),
  renderFirstRun({ steps: [{ id: 'a', label: 'A', detail: 'b', state: 'loading' }], error: 'x', ready: false }),
  renderPeople({ people: [{ id: 'p1', name: 'Ada', embeddings: [[1]], createdAt: 't' }], draft: { name: '', personId: null, shots: 1 }, message: 'm' }),
  renderWatch({ sightings: [sighting], threshold: 0.4, notify: true, dropped: 1, running: true }),
  renderReport({ report: { format: 'sightry-report/v1', exportedAt: 't', people: [], sightings: [sighting], dropped: 0 }, error: null }),
];

test('no view emits inline styles, scripts or italic elements', () => {
  for (const html of outputs) {
    assert.doesNotMatch(html, /style=|<script|<i>|<i |<em>/);
  }
});
```

4. Run the gate (see Verify).

## Acceptance criteria

- WHERE no report is open THE SYSTEM SHALL show the Open a Sightry report prompt (test: "renderReport without a report shows the open prompt")
- WHEN a report is open THE SYSTEM SHALL show totals and per-person progress bars sorted by count (test: "renderReport shows totals and per-person bars sorted by count")
- IF a report fails to parse THEN THE SYSTEM SHALL show the escaped error (test: "renderReport shows an escaped error")
- THE SYSTEM SHALL emit no `style=`, `<script`, `<i>` or `<em>` from any view (test: "no view emits inline styles, scripts or italic elements")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T021`.
The last line must be `GATE PASS T021`. On `GATE FAIL T021 <step>`, open the log the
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

- `verify.ps1 -Card T021` prints `GATE PASS T021`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T021: Render the read-only report viewer
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
