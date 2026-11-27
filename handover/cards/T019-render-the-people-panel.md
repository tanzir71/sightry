# T019: Render the People panel

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T019 (build), phase 4 |
| Depends on | T018 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R10, R13 |

**Create:** `site/app/tests/views-people.test.js`

**Modify:** `site/app/js/views/people.js`

**Read only:** `site/app/js/views/shell.js`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T019`):

1. `node --test --test-reporter=tap site/app/tests/views-people.test.js` -> exit 0, output contains `# pass 4`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/views/people.js` is implemented and `site/app/tests/views-people.test.js` passes (4 tests).

## Context

Phase 4. The People route shows the camera on the left and this panel on the right. `draft` is `{name, personId, shots}` for the person being enrolled; `people` comes from the library (T014). The panel never shows images: photos stay as embeddings only.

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

`site/app/js/views/people.js` is the stub from T002:

```js
// People panel: enrol with the camera and manage the in-browser library. Implemented by card T019.

export function renderPeople({ people, draft, message }) {
  throw new Error('T019');
}
```

## Steps

1. Create `site/app/tests/views-people.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderPeople } from '../js/views/people.js';

const ada = { id: 'p1', name: 'Ada', embeddings: [[1], [2]], createdAt: 't' };

test('renderPeople shows the empty library message', () => {
  const html = renderPeople({ people: [], draft: { name: '', personId: null, shots: 0 }, message: null });
  assert.match(html, /Nobody enrolled yet\./);
  assert.match(html, /Capture shot 1</);
  assert.doesNotMatch(html, /Enroll someone else/);
});

test('renderPeople lists people with their shot count and a remove action', () => {
  const html = renderPeople({ people: [ada], draft: { name: 'Ada', personId: 'p1', shots: 2 }, message: null });
  assert.match(html, /<span class="person-name">Ada<\/span><span class="person-meta">2 of 5 shots<\/span>/);
  assert.match(html, /data-action="remove-person" data-id="p1"/);
  assert.equal((html.match(/class="shot is-filled"/g) || []).length, 2);
  assert.match(html, /Capture shot 3</);
  assert.match(html, /Enroll someone else/);
});

test('renderPeople disables capture at five shots', () => {
  const html = renderPeople({ people: [], draft: { name: 'Ada', personId: 'p1', shots: 5 }, message: null });
  assert.match(html, /data-action="capture" disabled>All 5 shots taken</);
});

test('renderPeople escapes names and shows the message', () => {
  const html = renderPeople({ people: [], draft: { name: '<b>', personId: null, shots: 0 }, message: 'No face found.' });
  assert.match(html, /value="&lt;b&gt;"/);
  assert.match(html, /role="status">No face found\.</);
});
```

2. Replace the whole content of `site/app/js/views/people.js` with exactly this content:

```js
// People panel: enrol with the camera and manage the in-browser library.
import { MATCH } from '../contracts.js';
import { escapeHtml } from './shell.js';

export function renderPeople({ people, draft, message }) {
  const max = MATCH.maxPhotosPerPerson;
  const shots = Array.from({ length: max }, (_, i) => `<span class="shot${i < draft.shots ? ' is-filled' : ''}"></span>`).join('');
  const full = draft.shots >= max;
  const capture = full
    ? '<button type="button" class="btn btn-primary" data-action="capture" disabled>All 5 shots taken</button>'
    : `<button type="button" class="btn btn-primary" data-action="capture">Capture shot ${draft.shots + 1}</button>`;
  const another = draft.shots > 0 ? '<button type="button" class="btn btn-ghost" data-action="new-person">Enroll someone else</button>' : '';
  const list = people.length === 0
    ? '<p class="empty">Nobody enrolled yet.</p>'
    : `<ul class="people">${people.map((p) => `<li class="person"><span class="avatar" aria-hidden="true">${escapeHtml(p.name.slice(0, 1).toUpperCase())}</span><span class="person-name">${escapeHtml(p.name)}</span><span class="person-meta">${p.embeddings.length} of ${max} shots</span><button type="button" class="btn btn-ghost" data-action="remove-person" data-id="${escapeHtml(p.id)}">Remove</button></li>`).join('')}</ul>`;
  return '<h2>Enroll a person</h2>'
    + `<label class="field"><span>Name</span><input id="enroll-name" name="name" value="${escapeHtml(draft.name)}" autocomplete="off" maxlength="60"></label>`
    + `<div class="shots" aria-label="${draft.shots} of ${max} shots">${shots}</div>`
    + '<p class="hint">Face the camera, then turn slightly between shots. Five is enough.</p>'
    + `<div class="actions">${capture}${another}</div>`
    + (message ? `<p class="message" role="status">${escapeHtml(message)}</p>` : '')
    + '<h3>Library</h3>'
    + list
    + '<p class="fine">Photos never leave this browser. Remove a person to delete their shots.</p>';
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHERE nobody is enrolled THE SYSTEM SHALL show Nobody enrolled yet and Capture shot 1 (test: "renderPeople shows the empty library message")
- THE SYSTEM SHALL list each person with `n of 5 shots`, a Remove action and filled shot slots (test: "renderPeople lists people with their shot count and a remove action")
- WHEN the draft has 5 shots THE SYSTEM SHALL disable capture (test: "renderPeople disables capture at five shots")
- THE SYSTEM SHALL escape the draft name and show the status message (test: "renderPeople escapes names and shows the message")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T019`.
The last line must be `GATE PASS T019`. On `GATE FAIL T019 <step>`, open the log the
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

- `verify.ps1 -Card T019` prints `GATE PASS T019`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T019: Render the People panel
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
