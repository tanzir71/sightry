# T016: Load the ONNX runtime and models, and count requests

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T016 (build), phase 3 |
| Depends on | C2 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R7 |

**Create:** `site/app/tests/runtime.test.js`

**Modify:** `site/app/js/runtime.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T016`):

1. `node --test --test-reporter=tap site/app/tests/runtime.test.js` -> exit 0, output contains `# pass 3`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/runtime.js` is implemented and `site/app/tests/runtime.test.js` passes (3 tests).

## Context

Phase 3. onnxruntime-web is loaded from the same origin with its WebAssembly bytes passed in as `wasmBinary` (single thread), so no extra file is fetched and the page CSP stays strict. `importOrt` and `fetchBytes` are injected so the tests use fakes and S004 uses the real files.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ASSETS = Object.freeze({
  runtime: 'vendor/ort.wasm.bundle.min.mjs',
  wasm: 'vendor/ort-wasm-simd-threaded.wasm',
  detector: 'models/face_detection_yunet_2023mar.onnx',
  embedder: 'models/face_recognition_sface_2021dec_int8.onnx',
});

// runtime.js    loadRuntime({importOrt, fetchBytes, onProgress}) -> Promise<{ort, detector, embedder}>
//               createRequestCounter(perf) -> {start(): void, count(): number}
```

## Current state

`site/app/js/runtime.js` is the stub from T002:

```js
// Loads onnxruntime-web and both face models from same-origin bytes, and counts later requests. Implemented by card T016.

export async function loadRuntime({ importOrt, fetchBytes, onProgress = () => {} }) {
  throw new Error('T016');
}

export function createRequestCounter(perf) {
  throw new Error('T016');
}
```

## Steps

1. Create `site/app/tests/runtime.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadRuntime, createRequestCounter } from '../js/runtime.js';
import { ASSETS } from '../js/contracts.js';

function fakeOrt(created) {
  return {
    env: { wasm: {} },
    InferenceSession: { create: async (bytes) => { created.push(bytes); return { bytes }; } },
  };
}

test('loadRuntime imports the runtime, sets wasm bytes and creates both sessions in order', async () => {
  const created = [];
  const fetched = [];
  const progress = [];
  const ort = fakeOrt(created);
  const result = await loadRuntime({
    importOrt: async (path) => { assert.equal(path, ASSETS.runtime); return ort; },
    fetchBytes: async (path) => { fetched.push(path); return `bytes:${path}`; },
    onProgress: (step) => progress.push(step),
  });
  assert.deepEqual(fetched, [ASSETS.wasm, ASSETS.detector, ASSETS.embedder]);
  assert.equal(ort.env.wasm.numThreads, 1);
  assert.equal(ort.env.wasm.wasmBinary, `bytes:${ASSETS.wasm}`);
  assert.deepEqual(created, [`bytes:${ASSETS.detector}`, `bytes:${ASSETS.embedder}`]);
  assert.equal(result.ort, ort);
  assert.deepEqual(result.detector, { bytes: `bytes:${ASSETS.detector}` });
  assert.deepEqual(progress, ['runtime', 'wasm', 'detector', 'embedder']);
});

test('loadRuntime wraps a failed download in ASSET_FAILED', async () => {
  await assert.rejects(
    loadRuntime({ importOrt: async () => fakeOrt([]), fetchBytes: async () => { throw new Error('404'); } }),
    (e) => e.code === 'ASSET_FAILED' && e.message === `Could not load ${ASSETS.wasm}.`,
  );
});

test('request counter counts only resources started after start()', () => {
  let now = 100;
  const entries = [{ startTime: 50 }, { startTime: 150 }, { startTime: 300 }];
  const counter = createRequestCounter({ now: () => now, getEntriesByType: (type) => (type === 'resource' ? entries : []) });
  assert.equal(counter.count(), 0);
  counter.start();
  assert.equal(counter.count(), 2);
  now = 200;
  counter.start();
  assert.equal(counter.count(), 1);
});
```

2. Replace the whole content of `site/app/js/runtime.js` with exactly this content:

```js
// Loads onnxruntime-web and both face models from same-origin bytes, and counts later requests.
import { ASSETS, ERROR_CODES, SightryError } from './contracts.js';

export async function loadRuntime({ importOrt, fetchBytes, onProgress = () => {} }) {
  const load = async (path) => {
    try {
      return await fetchBytes(path);
    } catch {
      throw new SightryError(ERROR_CODES.ASSET_FAILED, `Could not load ${path}.`);
    }
  };
  const ort = await importOrt(ASSETS.runtime);
  onProgress('runtime');
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmBinary = await load(ASSETS.wasm);
  onProgress('wasm');
  const detector = await ort.InferenceSession.create(await load(ASSETS.detector));
  onProgress('detector');
  const embedder = await ort.InferenceSession.create(await load(ASSETS.embedder));
  onProgress('embedder');
  return { ort, detector, embedder };
}

export function createRequestCounter(perf) {
  let since = Number.POSITIVE_INFINITY;
  return {
    start() { since = perf.now(); },
    count() { return perf.getEntriesByType('resource').filter((entry) => entry.startTime >= since).length; },
  };
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- WHEN the app loads THE SYSTEM SHALL import the runtime, set single-thread wasm bytes, then create the detector and embedder sessions, reporting progress after each (test: "loadRuntime imports the runtime, sets wasm bytes and creates both sessions in order")
- IF an asset download fails THEN THE SYSTEM SHALL throw ASSET_FAILED naming the path (test: "loadRuntime wraps a failed download in ASSET_FAILED")
- THE SYSTEM SHALL count only network requests that started after start() (test: "request counter counts only resources started after start()")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T016`.
The last line must be `GATE PASS T016`. On `GATE FAIL T016 <step>`, open the log the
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

- `verify.ps1 -Card T016` prints `GATE PASS T016`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T016: Load the ONNX runtime and models, and count requests
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
