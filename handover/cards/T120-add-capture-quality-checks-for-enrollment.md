# T120: Add capture-quality checks for enrollment

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T120 (build), phase 8 |
| Depends on | C110 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R23 |

**Create:** `site/app/js/quality.js`, `site/app/tests/quality.test.js`

**Modify:** none

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T120`):

1. `node --test --test-reporter=tap site/app/tests/quality.test.js` -> exit 0, output contains `# pass 4`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/quality.js` returns the enroll-screen quality chips and the next pose prompt, and `site/app/tests/quality.test.js` passes.

## Context

Phase 8 (Sightry Web restyle). The Figma frame "Enroll" shows chips under the camera ("Face size good", "Light is low", "One face only") and a prompt per shot ("Look straight at the camera", then small turns). The module is pure: `app.js` (seam S102) passes the detected faces, the frame height, the mean brightness of the face box and the number of shots taken. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
// quality.js    qualityChecks({faces, frameHeight, luma, shots}) -> {tone:'known'|'warn', text}[]
//               nextPrompt(shots) -> string, isGoodShot(checks) -> boolean, meanLuma(rgba, width, box) -> number
```

## Current state

`site/app/js/quality.js` and its test do not exist.

## Steps

1. Create `site/app/js/quality.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Enrollment quality checks for the largest face in view (Figma "Quality checks" chips).
export const PROMPTS = Object.freeze([
  'Look straight ahead',
  'Turn slightly left',
  'Turn slightly right',
  'Tilt your chin up a little',
  'Look straight ahead',
]);

export const MIN_FACE_RATIO = 0.2;
export const MIN_LUMA = 60;
export const MAX_LUMA = 210;

export function nextPrompt(shots) {
  return PROMPTS[Math.max(0, Math.min(shots, PROMPTS.length - 1))];
}

// faces: detections in frame pixels; frameHeight: height of the visible frame in the same pixels;
// luma: mean brightness 0..255 inside the largest face box; shots: shots taken so far.
export function qualityChecks({ faces, frameHeight, luma, shots }) {
  if (faces.length === 0) return [{ tone: 'warn', text: 'No face found' }];
  if (faces.length > 1) return [{ tone: 'warn', text: 'One face only' }];
  const ratio = faces[0].box.height / frameHeight;
  const size = ratio >= MIN_FACE_RATIO ? { tone: 'known', text: 'Face size good' } : { tone: 'warn', text: 'Move closer' };
  let light = { tone: 'known', text: 'Light good' };
  if (luma < MIN_LUMA) light = { tone: 'warn', text: 'Too dark' };
  else if (luma > MAX_LUMA) light = { tone: 'warn', text: 'Too bright' };
  return [size, light, { tone: 'warn', text: nextPrompt(shots) }];
}

export function isGoodShot(checks) {
  return checks.length === 3 && checks[0].tone === 'known' && checks[1].tone === 'known';
}

// Mean Rec.601 luma of an RGBA buffer region (x, y, w, h in pixels of a width-wide image).
export function meanLuma(rgba, width, box) {
  const x0 = Math.max(0, Math.floor(box.x));
  const y0 = Math.max(0, Math.floor(box.y));
  const x1 = Math.min(width, Math.ceil(box.x + box.width));
  const y1 = Math.ceil(box.y + box.height);
  let sum = 0;
  let n = 0;
  for (let y = y0; y < y1; y += 2) {
    for (let x = x0; x < x1; x += 2) {
      const i = (y * width + x) * 4;
      if (i + 2 >= rgba.length) continue;
      sum += 0.299 * rgba[i] + 0.587 * rgba[i + 1] + 0.114 * rgba[i + 2];
      n += 1;
    }
  }
  return n ? sum / n : 0;
}
```

2. Create `site/app/tests/quality.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PROMPTS, isGoodShot, meanLuma, nextPrompt, qualityChecks } from '../js/quality.js';

const face = (height) => ({ box: { x: 0, y: 0, width: height * 0.8, height } });

test('nextPrompt walks through five angles and stays on the last', () => {
  assert.equal(nextPrompt(0), 'Look straight ahead');
  assert.equal(nextPrompt(1), 'Turn slightly left');
  assert.equal(nextPrompt(9), PROMPTS[4]);
});

test('qualityChecks asks for one face', () => {
  assert.deepEqual(qualityChecks({ faces: [], frameHeight: 360, luma: 120, shots: 0 }), [{ tone: 'warn', text: 'No face found' }]);
  assert.deepEqual(qualityChecks({ faces: [face(100), face(90)], frameHeight: 360, luma: 120, shots: 0 }), [{ tone: 'warn', text: 'One face only' }]);
});

test('qualityChecks rates size and light and adds the next prompt', () => {
  const good = qualityChecks({ faces: [face(120)], frameHeight: 360, luma: 120, shots: 3 });
  assert.deepEqual(good, [{ tone: 'known', text: 'Face size good' }, { tone: 'known', text: 'Light good' }, { tone: 'warn', text: 'Tilt your chin up a little' }]);
  assert.equal(isGoodShot(good), true);
  const poor = qualityChecks({ faces: [face(40)], frameHeight: 360, luma: 30, shots: 0 });
  assert.deepEqual(poor.slice(0, 2), [{ tone: 'warn', text: 'Move closer' }, { tone: 'warn', text: 'Too dark' }]);
  assert.equal(isGoodShot(poor), false);
  assert.equal(qualityChecks({ faces: [face(120)], frameHeight: 360, luma: 240, shots: 0 })[1].text, 'Too bright');
});

test('meanLuma averages a region of an RGBA buffer', () => {
  const width = 4;
  const rgba = new Uint8ClampedArray(width * 4 * 4).fill(255);
  assert.equal(Math.round(meanLuma(rgba, width, { x: 0, y: 0, width: 4, height: 4 })), 255);
  assert.equal(meanLuma(rgba, width, { x: 10, y: 10, width: 2, height: 2 }), 0);
});
```

## Acceptance criteria

- THE code SHALL satisfy: nextPrompt walks through five angles and stays on the last (test: "nextPrompt walks through five angles and stays on the last")
- THE code SHALL satisfy: qualityChecks asks for one face (test: "qualityChecks asks for one face")
- THE code SHALL satisfy: qualityChecks rates size and light and adds the next prompt (test: "qualityChecks rates size and light and adds the next prompt")
- THE code SHALL satisfy: meanLuma averages a region of an RGBA buffer (test: "meanLuma averages a region of an RGBA buffer")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T120`.
The last line must be `GATE PASS T120`. On `GATE FAIL T120 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T120` prints `GATE PASS T120`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T120: Add capture-quality checks for enrollment
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
