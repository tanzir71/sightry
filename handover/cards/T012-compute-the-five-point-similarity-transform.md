# T012: Compute the five-point similarity transform and L2 normalisation

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T012 (build), phase 3 |
| Depends on | C2 |
| Effort | max |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8 |

**Create:** `site/app/tests/align.test.js`

**Modify:** `site/app/js/align.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T012`):

1. `node --test --test-reporter=tap site/app/tests/align.test.js` -> exit 0, output contains `# pass 5`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/align.js` is implemented and `site/app/tests/align.test.js` passes (5 tests).

## Context

Phase 3. `similarityTransform(landmarks, SFACE_REFERENCE)` returns `[a, b, -b, a, e, f]`, the canvas `setTransform` arguments that map the face into the 112x112 SFace crop. It is a least-squares fit of x' = a*x - b*y + e, y' = b*x + a*y + f.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
// SFace alignment target: 5 landmarks in the 112x112 crop, in YuNet landmark order
// (image-left eye, image-right eye, nose tip, image-left mouth corner, image-right mouth corner).
export const SFACE_REFERENCE = Object.freeze([
  [38.2946, 51.6963],
  [73.5318, 51.5014],
  [56.0252, 71.7366],
  [41.5493, 92.3655],
  [70.7299, 92.2041],
]);

// align.js      similarityTransform(src: number[][], dst: number[][]) -> [a, b, c, d, e, f]
//               l2normalize(vector: ArrayLike<number>) -> number[]
```

## Current state

`site/app/js/align.js` is the stub from T002:

```js
// Five-point face alignment and vector normalisation. Implemented by card T012.

export function similarityTransform(src, dst) {
  throw new Error('T012');
}

export function l2normalize(vector) {
  throw new Error('T012');
}
```

## Steps

1. Create `site/app/tests/align.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { similarityTransform, l2normalize } from '../js/align.js';
import { SFACE_REFERENCE } from '../js/contracts.js';

const apply = ([a, b, c, d, e, f], [x, y]) => [a * x + c * y + e, b * x + d * y + f];
const close = (actual, expected, eps = 1e-6) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('similarityTransform of identical points is the identity', () => {
  const t = similarityTransform(SFACE_REFERENCE, SFACE_REFERENCE);
  [1, 0, 0, 1, 0, 0].forEach((v, i) => close(t[i], v));
});

test('similarityTransform undoes scale and translation', () => {
  const src = SFACE_REFERENCE.map(([x, y]) => [x * 2 + 10, y * 2 + 20]);
  const t = similarityTransform(src, SFACE_REFERENCE);
  close(t[0], 0.5); close(t[1], 0); close(t[4], -5); close(t[5], -10);
});

test('similarityTransform undoes a 90 degree rotation', () => {
  const src = SFACE_REFERENCE.map(([x, y]) => [-y + 300, x + 40]);
  const t = similarityTransform(src, SFACE_REFERENCE);
  src.forEach((p, i) => {
    const [x, y] = apply(t, p);
    close(x, SFACE_REFERENCE[i][0], 1e-6); close(y, SFACE_REFERENCE[i][1], 1e-6);
  });
});

test('l2normalize returns a unit vector', () => {
  const v = l2normalize(new Float32Array([3, 4]));
  close(v[0], 0.6); close(v[1], 0.8);
  assert.ok(Array.isArray(v));
});

test('l2normalize leaves a zero vector at zero', () => {
  assert.deepEqual(l2normalize([0, 0, 0]), [0, 0, 0]);
});
```

2. Replace the whole content of `site/app/js/align.js` with exactly this content:

```js
// Least-squares 2D similarity transform (rotation, uniform scale, translation) and L2 normalisation.

export function similarityTransform(src, dst) {
  const n = src.length;
  let msx = 0, msy = 0, mdx = 0, mdy = 0;
  for (let i = 0; i < n; i++) {
    msx += src[i][0]; msy += src[i][1]; mdx += dst[i][0]; mdy += dst[i][1];
  }
  msx /= n; msy /= n; mdx /= n; mdy /= n;
  let den = 0, re = 0, im = 0;
  for (let i = 0; i < n; i++) {
    const sx = src[i][0] - msx, sy = src[i][1] - msy;
    const dx = dst[i][0] - mdx, dy = dst[i][1] - mdy;
    den += sx * sx + sy * sy;
    re += sx * dx + sy * dy;
    im += sx * dy - sy * dx;
  }
  const a = re / den;
  const b = im / den;
  const e = mdx - (a * msx - b * msy);
  const f = mdy - (b * msx + a * msy);
  return [a, b, -b, a, e, f];
}

export function l2normalize(vector) {
  let sum = 0;
  for (const value of vector) sum += value * value;
  const norm = Math.sqrt(sum) || 1;
  return Array.from(vector, (value) => value / norm);
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN source and target points are equal THE SYSTEM SHALL return the identity transform (test: "similarityTransform of identical points is the identity")
- THE SYSTEM SHALL recover scale and translation between point sets (test: "similarityTransform undoes scale and translation")
- THE SYSTEM SHALL recover rotation between point sets (test: "similarityTransform undoes a 90 degree rotation")
- THE SYSTEM SHALL scale a vector to length 1 (test: "l2normalize returns a unit vector")
- IF the vector is all zeros THEN THE SYSTEM SHALL return zeros (test: "l2normalize leaves a zero vector at zero")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T012`.
The last line must be `GATE PASS T012`. On `GATE FAIL T012 <step>`, open the log the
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

- `verify.ps1 -Card T012` prints `GATE PASS T012`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T012: Compute the five-point similarity transform and L2 normalisation
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
