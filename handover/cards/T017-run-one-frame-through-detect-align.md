# T017: Run one frame through detect, align and embed

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T017 (build), phase 3 |
| Depends on | T010, T011, T012 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8 |

**Create:** `site/app/tests/pipeline.test.js`

**Modify:** `site/app/js/pipeline.js`

**Read only:** `site/app/js/decode.js`, `site/app/js/preprocess.js`, `site/app/js/align.js`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T017`):

1. `node --test --test-reporter=tap site/app/tests/pipeline.test.js` -> exit 0, output contains `# pass 2`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/pipeline.js` is implemented and `site/app/tests/pipeline.test.js` passes (2 tests).

## Context

Phase 3. Uses T010 (`decodeYunet`, `nms`), T011 (`toBgrPlanes`, `toRgbPlanes`, `scaleDetection`) and T012 (`similarityTransform`, `l2normalize`). The caller (S005) supplies `cropAligned(transform)`, which draws the frame through the transform into a 112x112 canvas and returns its RGBA bytes.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const EMBEDDER = Object.freeze({ inputName: 'data', outputName: 'fc1', size: 112, dims: 128 });

// pipeline.js   createPipeline({ort, detector, embedder}) -> {analyze(frame, cropAligned): Promise<Face[]>}
//               frame: {rgba: Uint8ClampedArray (640x640 letterboxed), scale: number}
//               cropAligned(transform: number[6]) -> Promise<Uint8ClampedArray> (112x112 RGBA)
//               Face: {detection: Detection, embedding: number[]}  (detection in source coords)
```

## Current state

`site/app/js/pipeline.js` is the stub from T002:

```js
// One frame in, recognised faces out: detect, decode, align, embed. Implemented by card T017.

export function createPipeline({ ort, detector, embedder }) {
  throw new Error('T017');
}
```

## Steps

1. Create `site/app/tests/pipeline.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createPipeline } from '../js/pipeline.js';
import { DETECTOR } from '../js/contracts.js';

class FakeTensor { constructor(type, data, dims) { this.type = type; this.data = data; this.dims = dims; } }

function detectorWithOneFace() {
  const outputs = {};
  for (const s of DETECTOR.strides) {
    const n = (DETECTOR.size / s) ** 2;
    outputs[`cls_${s}`] = { data: new Float32Array(n) };
    outputs[`obj_${s}`] = { data: new Float32Array(n) };
    outputs[`bbox_${s}`] = { data: new Float32Array(n * 4) };
    outputs[`kps_${s}`] = { data: new Float32Array(n * 10) };
  }
  const i = 2 * 20 + 3;
  outputs.cls_32.data[i] = 1; outputs.obj_32.data[i] = 1;
  outputs.kps_32.data.set([0, 0, 1, 0, 0.5, 0.5, 0, 1, 1, 1], i * 10);
  const calls = [];
  return { calls, run: async (feeds) => { calls.push(feeds); return outputs; } };
}

test('analyze runs detector then embedder and returns scaled detections with unit embeddings', async () => {
  const detector = detectorWithOneFace();
  const embedderCalls = [];
  const embedder = { run: async (feeds) => { embedderCalls.push(feeds); return { fc1: { data: new Float32Array([3, 4]) } }; } };
  const transforms = [];
  const pipeline = createPipeline({ ort: { Tensor: FakeTensor }, detector, embedder });
  const frame = { rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 0.5 };
  const faces = await pipeline.analyze(frame, async (t) => { transforms.push(t); return new Uint8ClampedArray(112 * 112 * 4); });

  assert.deepEqual(detector.calls[0].input.dims, [1, 3, 640, 640]);
  assert.equal(detector.calls[0].input.data.length, 3 * 640 * 640);
  assert.equal(faces.length, 1);
  assert.equal(transforms.length, 1);
  assert.equal(transforms[0].length, 6);
  assert.deepEqual(embedderCalls[0].data.dims, [1, 3, 112, 112]);
  assert.deepEqual(faces[0].embedding.map((v) => Math.round(v * 10) / 10), [0.6, 0.8]);
  assert.equal(faces[0].detection.box.x, (3 * 32 - 16) / 0.5);
  assert.equal(faces[0].detection.landmarks[0][0], (3 * 32) / 0.5);
});

test('analyze returns no faces and never calls the embedder on an empty frame', async () => {
  const detector = { run: async () => {
    const o = {};
    for (const s of DETECTOR.strides) { const n = (640 / s) ** 2; o[`cls_${s}`] = { data: new Float32Array(n) }; o[`obj_${s}`] = { data: new Float32Array(n) }; o[`bbox_${s}`] = { data: new Float32Array(n * 4) }; o[`kps_${s}`] = { data: new Float32Array(n * 10) }; }
    return o;
  } };
  let embedded = 0;
  const pipeline = createPipeline({ ort: { Tensor: FakeTensor }, detector, embedder: { run: async () => { embedded++; return {}; } } });
  const faces = await pipeline.analyze({ rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 1 }, async () => new Uint8ClampedArray(0));
  assert.deepEqual(faces, []);
  assert.equal(embedded, 0);
});
```

2. Replace the whole content of `site/app/js/pipeline.js` with exactly this content:

```js
// One frame in, recognised faces out: detect, decode, align, embed.
import { DETECTOR, EMBEDDER, SFACE_REFERENCE } from './contracts.js';
import { decodeYunet, nms } from './decode.js';
import { toBgrPlanes, toRgbPlanes, scaleDetection } from './preprocess.js';
import { similarityTransform, l2normalize } from './align.js';

export function createPipeline({ ort, detector, embedder }) {
  return {
    async analyze(frame, cropAligned) {
      const size = DETECTOR.size;
      const input = new ort.Tensor('float32', toBgrPlanes(frame.rgba, size, size), [1, 3, size, size]);
      const outputs = await detector.run({ [DETECTOR.inputName]: input });
      const detections = nms(decodeYunet(outputs, DETECTOR), DETECTOR.nmsIou, DETECTOR.topK).slice(0, DETECTOR.maxFaces);
      const faces = [];
      for (const detection of detections) {
        const transform = similarityTransform(detection.landmarks, SFACE_REFERENCE);
        const crop = await cropAligned(transform);
        const e = EMBEDDER.size;
        const tensor = new ort.Tensor('float32', toRgbPlanes(crop, e, e), [1, 3, e, e]);
        const result = await embedder.run({ [EMBEDDER.inputName]: tensor });
        faces.push({ detection: scaleDetection(detection, frame.scale), embedding: l2normalize(result[EMBEDDER.outputName].data) });
      }
      return faces;
    },
  };
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN a frame has a face THE SYSTEM SHALL detect, align, embed and return the detection in source pixels with a unit embedding (test: "analyze runs detector then embedder and returns scaled detections with unit embeddings")
- IF the detector finds nothing THEN THE SYSTEM SHALL return [] without running the embedder (test: "analyze returns no faces and never calls the embedder on an empty frame")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T017`.
The last line must be `GATE PASS T017`. On `GATE FAIL T017 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not reimplement decoding, alignment or tensor packing; import them.
- Do not import from any file except `./contracts.js` and the modules this card names.
- Do not use `document`, `window` or `navigator` in this module; it must run in Node tests.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T017` prints `GATE PASS T017`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T017: Run one frame through detect, align and embed
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
