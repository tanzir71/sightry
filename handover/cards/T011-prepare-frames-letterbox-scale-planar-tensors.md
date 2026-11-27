# T011: Prepare frames: letterbox scale, planar tensors, coordinate scaling

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T011 (build), phase 3 |
| Depends on | C2 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8 |

**Create:** `site/app/tests/preprocess.test.js`

**Modify:** `site/app/js/preprocess.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T011`):

1. `node --test --test-reporter=tap site/app/tests/preprocess.test.js` -> exit 0, output contains `# pass 5`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/preprocess.js` is implemented and `site/app/tests/preprocess.test.js` passes (5 tests).

## Context

Phase 3. The app draws each video frame into a 640x640 canvas at the top-left, scaled by `letterboxScale`. Tensors are planar (NCHW) float32 with 0..255 values: BGR for YuNet, RGB for SFace. `scaleDetection` maps detections back to video pixels.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
// preprocess.js letterboxScale(width, height, size) -> {scale, width, height}
//               toBgrPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, BGR)
//               toRgbPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, RGB)
//               scaleDetection(detection: Detection, factor: number) -> Detection     (divides coords)
```

## Current state

`site/app/js/preprocess.js` is the stub from T002:

```js
// Frame preparation: letterbox scale, RGBA to planar tensors, coordinate scaling. Implemented by card T011.

export function letterboxScale(width, height, size) {
  throw new Error('T011');
}

export function toBgrPlanes(rgba, width, height) {
  throw new Error('T011');
}

export function toRgbPlanes(rgba, width, height) {
  throw new Error('T011');
}

export function scaleDetection(detection, factor) {
  throw new Error('T011');
}
```

## Steps

1. Create `site/app/tests/preprocess.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { letterboxScale, toBgrPlanes, toRgbPlanes, scaleDetection } from '../js/preprocess.js';

test('letterboxScale fits a landscape frame by width', () => {
  assert.deepEqual(letterboxScale(1280, 720, 640), { scale: 0.5, width: 640, height: 360 });
});

test('letterboxScale fits a portrait frame by height', () => {
  assert.deepEqual(letterboxScale(480, 960, 640), { scale: 2 / 3, width: 320, height: 640 });
});

const rgba = new Uint8ClampedArray([10, 20, 30, 255, 40, 50, 60, 255]);

test('toBgrPlanes writes blue, green, red planes', () => {
  assert.deepEqual(Array.from(toBgrPlanes(rgba, 2, 1)), [30, 60, 20, 50, 10, 40]);
});

test('toRgbPlanes writes red, green, blue planes', () => {
  assert.deepEqual(Array.from(toRgbPlanes(rgba, 2, 1)), [10, 40, 20, 50, 30, 60]);
});

test('scaleDetection divides box and landmarks and keeps the score', () => {
  const d = { box: { x: 10, y: 20, width: 30, height: 40 }, landmarks: [[2, 4], [6, 8], [1, 1], [2, 2], [3, 3]], score: 0.8 };
  const s = scaleDetection(d, 0.5);
  assert.deepEqual(s.box, { x: 20, y: 40, width: 60, height: 80 });
  assert.deepEqual(s.landmarks[0], [4, 8]);
  assert.equal(s.score, 0.8);
  assert.deepEqual(d.box, { x: 10, y: 20, width: 30, height: 40 });
});
```

2. Replace the whole content of `site/app/js/preprocess.js` with exactly this content:

```js
// Frame preparation: letterbox scale, RGBA to planar tensors, coordinate scaling.

export function letterboxScale(width, height, size) {
  const scale = Math.min(size / width, size / height);
  return { scale, width: Math.round(width * scale), height: Math.round(height * scale) };
}

export function toBgrPlanes(rgba, width, height) {
  const n = width * height;
  const out = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    out[i] = rgba[i * 4 + 2];
    out[n + i] = rgba[i * 4 + 1];
    out[2 * n + i] = rgba[i * 4];
  }
  return out;
}

export function toRgbPlanes(rgba, width, height) {
  const n = width * height;
  const out = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    out[i] = rgba[i * 4];
    out[n + i] = rgba[i * 4 + 1];
    out[2 * n + i] = rgba[i * 4 + 2];
  }
  return out;
}

export function scaleDetection(detection, factor) {
  const { box } = detection;
  return {
    score: detection.score,
    box: { x: box.x / factor, y: box.y / factor, width: box.width / factor, height: box.height / factor },
    landmarks: detection.landmarks.map(([x, y]) => [x / factor, y / factor]),
  };
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN a frame is wider than tall THE SYSTEM SHALL scale it so the width fills the square (test: "letterboxScale fits a landscape frame by width")
- WHEN a frame is taller than wide THE SYSTEM SHALL scale it so the height fills the square (test: "letterboxScale fits a portrait frame by height")
- THE SYSTEM SHALL convert RGBA pixels to planar float32 in B, G, R order (test: "toBgrPlanes writes blue, green, red planes")
- THE SYSTEM SHALL convert RGBA pixels to planar float32 in R, G, B order (test: "toRgbPlanes writes red, green, blue planes")
- THE SYSTEM SHALL divide box and landmark coordinates by the scale factor and keep the score (test: "scaleDetection divides box and landmarks and keeps the score")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T011`.
The last line must be `GATE PASS T011`. On `GATE FAIL T011 <step>`, open the log the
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

- `verify.ps1 -Card T011` prints `GATE PASS T011`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T011: Prepare frames: letterbox scale, planar tensors, coordinate scaling
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
