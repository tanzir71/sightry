# T015: Build and parse session reports

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T015 (build), phase 3 |
| Depends on | C2 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R11 |

**Create:** `site/app/tests/report.test.js`

**Modify:** `site/app/js/report.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T015`):

1. `node --test --test-reporter=tap site/app/tests/report.test.js` -> exit 0, output contains `# pass 5`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/report.js` is implemented and `site/app/tests/report.test.js` passes (5 tests).

## Context

Phase 3. Reports carry names, times, scores and the dropped count, never embeddings or images. The report viewer (T021) shows the result of `parseReport`; its error messages are shown to the user as written.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const REPORT_FORMAT = 'sightry-report/v1';

export const ERROR_CODES = Object.freeze({
  BAD_REPORT: 'BAD_REPORT',
  NOT_FOUND: 'NOT_FOUND',
  TOO_MANY_PHOTOS: 'TOO_MANY_PHOTOS',
  EMPTY_NAME: 'EMPTY_NAME',
  ASSET_FAILED: 'ASSET_FAILED',
});

// report.js     buildReport({people, sightings, dropped, now}) -> Report
//               parseReport(text: string) -> Report
```

## Current state

`site/app/js/report.js` is the stub from T002:

```js
// Session report export and import. Reports never contain embeddings or images. Implemented by card T015.

export function buildReport({ people, sightings, dropped, now }) {
  throw new Error('T015');
}

export function parseReport(text) {
  throw new Error('T015');
}
```

## Steps

1. Create `site/app/tests/report.test.js` with exactly this content:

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
    sightings: [{ at: '2026-11-28T08:24:00Z', personId: 'a', name: 'Ada', score: 0.86 }],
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
```

2. Replace the whole content of `site/app/js/report.js` with exactly this content:

```js
// Session report export and import. Reports never contain embeddings or images.
import { ERROR_CODES, REPORT_FORMAT, SightryError } from './contracts.js';

export function buildReport({ people, sightings, dropped, now }) {
  return {
    format: REPORT_FORMAT,
    exportedAt: now,
    people: people.map((p) => ({ id: p.id, name: p.name })),
    sightings: sightings.map((s) => ({ at: s.at, personId: s.personId, name: s.name, score: Math.round(s.score * 100) / 100 })),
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
    if (typeof s.at !== 'string' || typeof s.personId !== 'string' || typeof s.name !== 'string' || typeof s.score !== 'number') {
      throw new SightryError(ERROR_CODES.BAD_REPORT, 'This report has a malformed sighting.');
    }
  }
  return data;
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN a session is exported THE SYSTEM SHALL write sightry-report/v1 with scores to 2 decimals and no embeddings (test: "buildReport writes the format, rounds scores and strips embeddings")
- WHEN a built report is parsed THE SYSTEM SHALL return the same data (test: "parseReport round-trips a built report")
- IF the file is not JSON THEN THE SYSTEM SHALL throw BAD_REPORT 'This file is not JSON.' (test: "parseReport rejects text that is not JSON")
- IF the format is not sightry-report/v1 THEN THE SYSTEM SHALL throw BAD_REPORT (test: "parseReport rejects JSON with another format")
- IF a sighting is malformed THEN THE SYSTEM SHALL throw BAD_REPORT (test: "parseReport rejects a malformed sighting")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T015`.
The last line must be `GATE PASS T015`. On `GATE FAIL T015 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not import from any file except `./contracts.js` and the modules this card names.
- Do not use `document`, `window` or `navigator` in this module; it must run in Node tests.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T015` prints `GATE PASS T015`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T015: Build and parse session reports
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
