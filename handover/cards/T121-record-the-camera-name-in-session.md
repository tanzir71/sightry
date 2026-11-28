# T121: Record the camera name in session reports

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T121 (build), phase 8 |
| Depends on | T120 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R24 |

**Create:** none

**Modify:** `site/app/js/report.js`, `site/app/tests/report.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T121`):

1. `node --test --test-reporter=tap site/app/tests/report.test.js` -> exit 0, output contains `# pass 6`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

Exported reports keep each sighting's camera (default `Webcam`), parsing rejects a non-string camera, and `site/app/tests/report.test.js` passes.

## Context

Phase 8. The Figma "Report viewer" frame titles a report by its cameras and day ("Front door, Hallway and webcam, 27 November"), so sightings now carry an optional `camera` string. Reports written by v0.2 (no camera) still parse. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
 * @typedef {{at:string, personId:string, name:string, score:number, camera?:string}} Sighting  camera defaults to 'Webcam'
```

```js
// site/app/js/contracts.js
export const REPORT_FORMAT = 'sightry-report/v1';
```

## Current state

`site/app/js/report.js` exports `buildReport` and `parseReport` from v0.2 without a camera field. This card replaces the whole file and its test with the content below.

## Steps

1. Replace the whole content of `site/app/js/report.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Session report export and import. Reports never contain embeddings or images.
import { ERROR_CODES, REPORT_FORMAT, SightryError } from './contracts.js';

export function buildReport({ people, sightings, dropped, now }) {
  return {
    format: REPORT_FORMAT,
    exportedAt: now,
    people: people.map((p) => ({ id: p.id, name: p.name })),
    sightings: sightings.map((s) => ({ at: s.at, personId: s.personId, name: s.name, score: Math.round(s.score * 100) / 100, camera: s.camera || 'Webcam' })),
    dropped,
  };
}

export function parseReport(text) {
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new SightryError(ERROR_CODES.BAD_REPORT, 'This file is not JSON.');
  }
  if (!data || data.format !== REPORT_FORMAT) throw new SightryError(ERROR_CODES.BAD_REPORT, 'This is not a Sightry report.');
  if (!Array.isArray(data.people) || !Array.isArray(data.sightings) || typeof data.dropped !== 'number') {
    throw new SightryError(ERROR_CODES.BAD_REPORT, 'This report is incomplete.');
  }
  for (const s of data.sightings) {
    if (typeof s.at !== 'string' || typeof s.personId !== 'string' || typeof s.name !== 'string' || typeof s.score !== 'number'
      || (s.camera !== undefined && typeof s.camera !== 'string')) {
      throw new SightryError(ERROR_CODES.BAD_REPORT, 'This report has a malformed sighting.');
    }
  }
  return data;
}
```

2. Replace the whole content of `site/app/tests/report.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildReport, parseReport } from '../js/report.js';
import { REPORT_FORMAT } from '../js/contracts.js';

const people = [{ id: 'a', name: 'Ada', embeddings: [[0.1, 0.2]], createdAt: '2026-11-28' }];
const sightings = [{ at: '2026-11-28T08:24:00Z', personId: 'a', name: 'Ada', score: 0.8634 }];

test('buildReport writes the format, rounds scores and strips embeddings', () => {
  const r = buildReport({ people, sightings, dropped: 41, now: '2026-11-28T09:00:00Z' });
  assert.deepEqual(r, {
    format: REPORT_FORMAT,
    exportedAt: '2026-11-28T09:00:00Z',
    people: [{ id: 'a', name: 'Ada' }],
    sightings: [{ at: '2026-11-28T08:24:00Z', personId: 'a', name: 'Ada', score: 0.86, camera: 'Webcam' }],
    dropped: 41,
  });
  assert.equal(JSON.stringify(r).includes('embeddings'), false);
});

test('parseReport round-trips a built report', () => {
  const r = buildReport({ people, sightings, dropped: 3, now: 'x' });
  assert.deepEqual(parseReport(JSON.stringify(r)), r);
});

test('parseReport rejects text that is not JSON', () => {
  assert.throws(() => parseReport('not json'), (e) => e.code === 'BAD_REPORT' && e.message === 'This file is not JSON.');
});

test('parseReport rejects JSON with another format', () => {
  assert.throws(() => parseReport('{"format":"other"}'), (e) => e.message === 'This is not a Sightry report.');
});

test('parseReport rejects a malformed sighting', () => {
  const bad = JSON.stringify({ format: REPORT_FORMAT, exportedAt: 'x', people: [], sightings: [{ at: 1 }], dropped: 0 });
  assert.throws(() => parseReport(bad), (e) => e.message === 'This report has a malformed sighting.');
});

test('buildReport keeps the camera and parseReport rejects a non-string camera', () => {
  const r = buildReport({ people, sightings: [{ ...sightings[0], camera: 'Video file' }], dropped: 0, now: 'x' });
  assert.equal(r.sightings[0].camera, 'Video file');
  const bad = JSON.stringify({ ...r, sightings: [{ ...r.sightings[0], camera: 3 }] });
  assert.throws(() => parseReport(bad), (e) => e.code === 'BAD_REPORT');
});
```

## Acceptance criteria

- THE code SHALL satisfy: buildReport writes the format, rounds scores and strips embeddings (test: "buildReport writes the format, rounds scores and strips embeddings")
- THE code SHALL satisfy: parseReport round-trips a built report (test: "parseReport round-trips a built report")
- THE code SHALL satisfy: parseReport rejects text that is not JSON (test: "parseReport rejects text that is not JSON")
- THE code SHALL satisfy: parseReport rejects JSON with another format (test: "parseReport rejects JSON with another format")
- THE code SHALL satisfy: parseReport rejects a malformed sighting (test: "parseReport rejects a malformed sighting")
- THE code SHALL satisfy: buildReport keeps the camera and parseReport rejects a non-string camera (test: "buildReport keeps the camera and parseReport rejects a non-string camera")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T121`.
The last line must be `GATE PASS T121`. On `GATE FAIL T121 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T121` prints `GATE PASS T121`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T121: Record the camera name in session reports
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
