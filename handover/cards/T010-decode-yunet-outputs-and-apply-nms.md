# T010: Decode YuNet outputs and apply NMS

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T010 (build), phase 3 |
| Depends on | C2 |
| Effort | max |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8 |

**Create:** `site/app/tests/decode.test.js`

**Modify:** `site/app/js/decode.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T010`):

1. `node --test --test-reporter=tap site/app/tests/decode.test.js` -> exit 0, output contains `# pass 8`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/decode.js` is implemented and `site/app/tests/decode.test.js` passes (8 tests).

## Context

Phase 3. YuNet emits, per stride 8/16/32, flat arrays over a grid of (640/stride)^2 cells. `decodeYunet` turns cells into `Detection`s in 640x640 letterbox pixels; `nms` removes overlaps. T017 calls both. This is the most error-prone math in the app: copy the code exactly.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
// YuNet 2023mar: input "input" float32 [1,3,640,640], BGR, values 0..255, no normalisation.
// Outputs per stride s in STRIDES: cls_s [1,N,1], obj_s [1,N,1], bbox_s [1,N,4], kps_s [1,N,10],
// N = (640 / s) ** 2, row-major over the grid (index = row * (640 / s) + col).
export const DETECTOR = Object.freeze({
  inputName: 'input',
  size: 640,
  strides: Object.freeze([8, 16, 32]),
  scoreThreshold: 0.6,
  nmsIou: 0.3,
  topK: 20,
  maxFaces: 5,
});

 * @typedef {{x:number, y:number, width:number, height:number}} Box
 * @typedef {{box: Box, landmarks: number[][], score: number}} Detection  landmarks: 5 [x, y] pairs
```

## Current state

`site/app/js/decode.js` is the stub from T002:

```js
// YuNet output decoding and non-maximum suppression. Implemented by card T010.
import { DETECTOR } from './contracts.js';

export function decodeYunet(outputs, options = DETECTOR) {
  throw new Error('T010');
}

export function nms(detections, iou, topK) {
  throw new Error('T010');
}
```

## Steps

1. Create `site/app/tests/decode.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { decodeYunet, nms } from '../js/decode.js';
import { DETECTOR } from '../js/contracts.js';

function makeOutputs() {
  const outputs = {};
  for (const s of DETECTOR.strides) {
    const n = (DETECTOR.size / s) ** 2;
    outputs[`cls_${s}`] = { data: new Float32Array(n), dims: [1, n, 1] };
    outputs[`obj_${s}`] = { data: new Float32Array(n), dims: [1, n, 1] };
    outputs[`bbox_${s}`] = { data: new Float32Array(n * 4), dims: [1, n, 4] };
    outputs[`kps_${s}`] = { data: new Float32Array(n * 10), dims: [1, n, 10] };
  }
  return outputs;
}

function setCell(outputs, stride, index, { cls, obj, bbox = [0, 0, 0, 0], kps = new Array(10).fill(0) }) {
  outputs[`cls_${stride}`].data[index] = cls;
  outputs[`obj_${stride}`].data[index] = obj;
  outputs[`bbox_${stride}`].data.set(bbox, index * 4);
  outputs[`kps_${stride}`].data.set(kps, index * 10);
}

const close = (actual, expected, eps = 1e-4) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('decodeYunet returns nothing when every score is zero', () => {
  assert.deepEqual(decodeYunet(makeOutputs()), []);
});

test('decodeYunet decodes a stride-8 cell into box, landmarks and score', () => {
  const outputs = makeOutputs();
  const index = 10 * 80 + 20;
  setCell(outputs, 8, index, { cls: 1, obj: 0.81, bbox: [0.5, 0.5, Math.log(4), Math.log(5)], kps: [0.25, 0.75, 1, 1, 0.5, 1.5, 0, 2, 1, 2] });
  const [d, ...rest] = decodeYunet(outputs);
  assert.equal(rest.length, 0);
  close(d.score, 0.9);
  close(d.box.x, 148); close(d.box.y, 64); close(d.box.width, 32); close(d.box.height, 40);
  assert.equal(d.landmarks.length, 5);
  close(d.landmarks[0][0], 162); close(d.landmarks[0][1], 86);
  close(d.landmarks[4][0], 168); close(d.landmarks[4][1], 96);
});

test('decodeYunet uses the grid width of each stride', () => {
  const outputs = makeOutputs();
  setCell(outputs, 32, 3 * 20 + 4, { cls: 1, obj: 1 });
  const [d] = decodeYunet(outputs);
  close(d.box.x, 128 - 16); close(d.box.y, 96 - 16); close(d.box.width, 32); close(d.box.height, 32);
});

test('decodeYunet drops cells below the score threshold', () => {
  const outputs = makeOutputs();
  setCell(outputs, 16, 5, { cls: 0.5, obj: 0.5 });
  assert.deepEqual(decodeYunet(outputs), []);
});

test('decodeYunet clamps cls and obj into 0..1', () => {
  const outputs = makeOutputs();
  setCell(outputs, 16, 7, { cls: 1.7, obj: 1 });
  close(decodeYunet(outputs)[0].score, 1);
});

const det = (x, y, w, h, score) => ({ box: { x, y, width: w, height: h }, landmarks: [], score });

test('nms keeps the higher score of two overlapping boxes', () => {
  const kept = nms([det(0, 0, 100, 100, 0.7), det(5, 5, 100, 100, 0.9)], 0.3, 20);
  assert.equal(kept.length, 1);
  assert.equal(kept[0].score, 0.9);
});

test('nms keeps boxes whose overlap is below the threshold', () => {
  const kept = nms([det(0, 0, 100, 100, 0.9), det(200, 0, 100, 100, 0.8)], 0.3, 20);
  assert.deepEqual(kept.map((d) => d.score), [0.9, 0.8]);
});

test('nms returns at most topK detections', () => {
  const many = [0, 1, 2, 3].map((i) => det(i * 200, 0, 100, 100, 0.9 - i * 0.1));
  assert.equal(nms(many, 0.3, 2).length, 2);
});
```

2. Replace the whole content of `site/app/js/decode.js` with exactly this content:

```js
// YuNet 2023mar output decoding and non-maximum suppression.
import { DETECTOR } from './contracts.js';

function clamp01(value) {
  if (value < 0) return 0;
  if (value > 1) return 1;
  return value;
}

export function decodeYunet(outputs, options = DETECTOR) {
  const { size, strides, scoreThreshold } = options;
  const detections = [];
  for (const stride of strides) {
    const cls = outputs[`cls_${stride}`].data;
    const obj = outputs[`obj_${stride}`].data;
    const bbox = outputs[`bbox_${stride}`].data;
    const kps = outputs[`kps_${stride}`].data;
    const cols = size / stride;
    for (let i = 0; i < cls.length; i++) {
      const score = Math.sqrt(clamp01(cls[i]) * clamp01(obj[i]));
      if (score < scoreThreshold) continue;
      const col = i % cols;
      const row = Math.floor(i / cols);
      const cx = (col + bbox[i * 4]) * stride;
      const cy = (row + bbox[i * 4 + 1]) * stride;
      const width = Math.exp(bbox[i * 4 + 2]) * stride;
      const height = Math.exp(bbox[i * 4 + 3]) * stride;
      const landmarks = [];
      for (let k = 0; k < 5; k++) {
        landmarks.push([(kps[i * 10 + 2 * k] + col) * stride, (kps[i * 10 + 2 * k + 1] + row) * stride]);
      }
      detections.push({ box: { x: cx - width / 2, y: cy - height / 2, width, height }, landmarks, score });
    }
  }
  return detections;
}

function boxIou(a, b) {
  const x1 = Math.max(a.x, b.x);
  const y1 = Math.max(a.y, b.y);
  const x2 = Math.min(a.x + a.width, b.x + b.width);
  const y2 = Math.min(a.y + a.height, b.y + b.height);
  const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const union = a.width * a.height + b.width * b.height - inter;
  return union <= 0 ? 0 : inter / union;
}

export function nms(detections, iou, topK) {
  const sorted = [...detections].sort((a, b) => b.score - a.score);
  const kept = [];
  for (const candidate of sorted) {
    if (kept.length >= topK) break;
    if (kept.every((k) => boxIou(k.box, candidate.box) <= iou)) kept.push(candidate);
  }
  return kept;
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- IF every cls and obj score is zero THEN THE SYSTEM SHALL return no detections (test: "decodeYunet returns nothing when every score is zero")
- WHEN a stride-8 cell scores above threshold THE SYSTEM SHALL decode its box, five landmarks and score in 640-space pixels (test: "decodeYunet decodes a stride-8 cell into box, landmarks and score")
- THE SYSTEM SHALL compute row and column with the grid width 640 / stride of each stride (test: "decodeYunet uses the grid width of each stride")
- IF sqrt(cls * obj) is below scoreThreshold THEN THE SYSTEM SHALL drop the cell (test: "decodeYunet drops cells below the score threshold")
- THE SYSTEM SHALL clamp cls and obj into 0..1 before combining them (test: "decodeYunet clamps cls and obj into 0..1")
- WHEN two boxes overlap above the IoU threshold THE SYSTEM SHALL keep only the higher score (test: "nms keeps the higher score of two overlapping boxes")
- WHEN two boxes overlap at or below the IoU threshold THE SYSTEM SHALL keep both (test: "nms keeps boxes whose overlap is below the threshold")
- THE SYSTEM SHALL return at most topK detections, best first (test: "nms returns at most topK detections")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T010`.
The last line must be `GATE PASS T010`. On `GATE FAIL T010 <step>`, open the log the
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

- `verify.ps1 -Card T010` prints `GATE PASS T010`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T010: Decode YuNet outputs and apply NMS
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
