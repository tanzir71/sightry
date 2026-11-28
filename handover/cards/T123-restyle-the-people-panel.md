# T123: Restyle the people panel

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T123 (build), phase 8 |
| Depends on | T122 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R25 |

**Create:** none

**Modify:** `site/app/js/views/people.js`, `site/app/tests/views-people.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T123`):

1. `node --test --test-reporter=tap site/app/tests/views-people.test.js` -> exit 0, output contains `# pass 4`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`views/people.js` renders the Figma enroll panel (shot slots, capture button, photo drop zone, folder import, lock note, people in this browser); `views-people.test.js` passes.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
 * @typedef {{id:string, name:string, embeddings:number[][], createdAt:string}} Person
```

```js
// site/app/js/contracts.js
export const MATCH = Object.freeze({ ... maxPhotosPerPerson: 5 });
```

## Current state

`site/app/js/views/people.js` is the v0.2 view. This card replaces it and its test.

## Steps

1. Replace the whole content of `site/app/js/views/people.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// People panel: enroll from the camera, from photos or from a library folder (Figma "Web · 2 Enroll").
import { MATCH } from '../contracts.js';
import { escapeHtml, icon, initial, snapshot } from './shell.js';

function slots(shots) {
  const out = [];
  for (let i = 0; i < MATCH.maxPhotosPerPerson; i += 1) {
    if (i < shots) out.push(snapshot(i, 'size-60 shot'));
    else out.push(`<span class="slot${i === shots ? ' is-next' : ''}"></span>`);
  }
  return out.join('');
}

export function renderPeople({ people, draft, message, folderSupported = false }) {
  const max = MATCH.maxPhotosPerPerson;
  const full = draft.shots >= max;
  const capture = full
    ? `<button type="button" class="btn btn-primary btn-grow" data-action="capture" disabled>All ${max} shots taken${icon('webcam')}</button>`
    : `<button type="button" class="btn btn-primary btn-grow" data-action="capture">Capture shot ${draft.shots + 1}${icon('webcam')}</button>`;
  const done = draft.shots > 0 ? '<button type="button" class="btn btn-secondary" data-action="new-person">Done</button>' : '';
  const folder = folderSupported
    ? `<button type="button" class="drop" data-action="pick-folder">${icon('folder', 'icon-20')}<span class="drop-text"><span class="t-label-m">Choose a library folder</span><span class="t-mono-s c-tertiary">library/&lt;Person Name&gt;/*.jpg<br>Chrome and Edge only</span></span></button>`
    : `<p class="drop is-disabled">${icon('folder', 'icon-20')}<span class="drop-text"><span class="t-label-m">Choose a library folder</span><span class="t-mono-s c-tertiary">library/&lt;Person Name&gt;/*.jpg<br>Needs Chrome or Edge</span></span></p>`;
  const library = people.length === 0
    ? '<p class="t-body-s c-tertiary">Nobody enrolled yet.</p>'
    : `<ul class="people">${people.map((p) => `<li class="event-row"><span class="avatar">${initial(p.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(p.name)}</span><span class="event-meta">${p.embeddings.length} of ${max} shots</span></span><button type="button" class="btn btn-s btn-ghost" data-action="remove-person" data-id="${escapeHtml(p.id)}">Remove</button></li>`).join('')}</ul>`;
  return '<h2 class="t-h3">Enroll a person</h2>'
    + `<label class="field"><span class="field-label">Name</span><input class="input input-sans" id="enroll-name" name="name" value="${escapeHtml(draft.name)}" autocomplete="off" maxlength="60" placeholder="Their first name"></label>`
    + `<div class="shots-block"><span class="field-label">Shots</span><div class="shots" aria-label="${draft.shots} of ${max} shots">${slots(draft.shots)}</div><p class="t-body-s c-tertiary">Change the angle a little between shots. Five is enough.</p></div>`
    + `<div class="actions">${capture}${done}</div>`
    + (message ? `<p class="message" role="status">${escapeHtml(message)}</p>` : '')
    + '<hr class="divider">'
    + '<p class="field-label">Or add photos</p>'
    + `<button type="button" class="drop" data-action="add-photos" id="drop-zone">${icon('upload', 'icon-20')}<span class="drop-text"><span class="t-label-m">Drop photos here</span><span class="t-mono-s c-tertiary">JPG or PNG, one face per photo</span></span></button>`
    + folder
    + `<p class="lock-note">${icon('lock', 'icon-16')}<span>Photos never leave this browser. Remove a person to delete their shots.</span></p>`
    + '<p class="t-caps c-tertiary">In this browser</p>'
    + library;
}
```

2. Replace the whole content of `site/app/tests/views-people.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderPeople } from '../js/views/people.js';

const ada = { id: 'p1', name: 'Ada', embeddings: [[1], [2]], createdAt: 't' };
const draft = (shots, name = 'Sam') => ({ name, personId: shots ? 'p2' : null, shots });

test('renderPeople shows filled shots, the next slot and empty slots', () => {
  const html = renderPeople({ people: [], draft: draft(3), message: null });
  assert.equal((html.match(/class="snapshot/g) || []).length, 3);
  assert.equal((html.match(/class="slot is-next"/g) || []).length, 1);
  assert.equal((html.match(/class="slot"/g) || []).length, 1);
  assert.match(html, /data-action="capture">Capture shot 4<svg/);
  assert.match(html, /data-action="new-person">Done</);
});

test('renderPeople disables capture at five shots and hides Done before the first shot', () => {
  assert.match(renderPeople({ people: [], draft: draft(5), message: null }), /data-action="capture" disabled>All 5 shots taken/);
  assert.doesNotMatch(renderPeople({ people: [], draft: draft(0), message: null }), /new-person/);
});

test('renderPeople offers photos always and the library folder only when supported', () => {
  const yes = renderPeople({ people: [], draft: draft(0), message: null, folderSupported: true });
  assert.match(yes, /data-action="add-photos" id="drop-zone"/);
  assert.match(yes, /data-action="pick-folder"/);
  const no = renderPeople({ people: [], draft: draft(0), message: null, folderSupported: false });
  assert.doesNotMatch(no, /data-action="pick-folder"/);
  assert.match(no, /Needs Chrome or Edge/);
});

test('renderPeople lists enrolled people with a remove action and escapes input', () => {
  const html = renderPeople({ people: [ada], draft: draft(0, '<b>'), message: 'No face found.' });
  assert.match(html, /<span class="event-name">Ada<\/span><span class="event-meta">2 of 5 shots<\/span>/);
  assert.match(html, /data-action="remove-person" data-id="p1"/);
  assert.match(html, /value="&lt;b&gt;"/);
  assert.match(html, /role="status">No face found\.</);
  assert.match(renderPeople({ people: [], draft: draft(0), message: null }), /Nobody enrolled yet\./);
});
```

## Acceptance criteria

- THE code SHALL satisfy: renderPeople shows filled shots, the next slot and empty slots (test: "renderPeople shows filled shots, the next slot and empty slots")
- THE code SHALL satisfy: renderPeople disables capture at five shots and hides Done before the first shot (test: "renderPeople disables capture at five shots and hides Done before the first shot")
- THE code SHALL satisfy: renderPeople offers photos always and the library folder only when supported (test: "renderPeople offers photos always and the library folder only when supported")
- THE code SHALL satisfy: renderPeople lists enrolled people with a remove action and escapes input (test: "renderPeople lists enrolled people with a remove action and escapes input")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T123`.
The last line must be `GATE PASS T123`. On `GATE FAIL T123 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T123` prints `GATE PASS T123`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T123: Restyle the people panel
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
