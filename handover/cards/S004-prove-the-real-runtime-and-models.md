# S004: Prove the real runtime and models load and run in Node

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S004 (seam), phase 3 |
| Depends on | T009, T016, T017 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S004: assets -> web-core (contract-test): web-assets |
| Requirements | R7, R8 |

**Create:** `site/app/tests/smoke-models.test.js`

**Modify:** none

**Read only:** `site/app/js/runtime.js`, `site/app/js/pipeline.js`, `scripts/fetch_web_assets.py`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S004`):

1. `python scripts/fetch_web_assets.py` -> exit 0, output does not contain `mismatch`
2. `node --test --test-reporter=tap site/app/tests/smoke-models.test.js` -> exit 0, output contains `# pass 1`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

A contract test loads the downloaded onnxruntime-web and both ONNX models through `loadRuntime`, runs `createPipeline(...).analyze` on a blank frame and gets `[]` (1 test).

## Context

Seam assets -> web-core (contract-test). T009 fetches the pinned files; T016 and T017 were unit-tested with fakes only. This is the first time real model I/O names and shapes meet the code, so a wrong input name or tensor shape fails here, not in the browser.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ASSETS = Object.freeze({
  runtime: 'vendor/ort.wasm.bundle.min.mjs',
  wasm: 'vendor/ort-wasm-simd-threaded.wasm',
  detector: 'models/face_detection_yunet_2023mar.onnx',
  embedder: 'models/face_recognition_sface_2021dec_int8.onnx',
});

// YuNet 2023mar: input "input" float32 [1,3,640,640], BGR, values 0..255, no normalisation.
// Outputs per stride s in STRIDES: cls_s [1,N,1], obj_s [1,N,1], bbox_s [1,N,4], kps_s [1,N,10],
// N = (640 / s) ** 2, row-major over the grid (index = row * (640 / s) + col).
```

## Touch list

No existing file changes. The join is proven by the new test `site/app/tests/smoke-models.test.js`, which imports `loadRuntime` from `../js/runtime.js` and `createPipeline` from `../js/pipeline.js` and feeds them the real files under `site/app/vendor/` and `site/app/models/`.

## Steps

1. Run `python scripts/fetch_web_assets.py` from the repo root. Every line must say `present` or `downloaded`. IF a line says `mismatch` or the command fails THEN write a BLOCKED entry quoting the output and stop.

2. Create `site/app/tests/smoke-models.test.js` with exactly this content:

```js
// Real-model smoke test: needs `python scripts/fetch_web_assets.py` to have run.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { loadRuntime } from '../js/runtime.js';
import { createPipeline } from '../js/pipeline.js';
import { EMBEDDER } from '../js/contracts.js';

const appUrl = new URL('../', import.meta.url);

test('real runtime loads both models and analyzes a blank frame', async () => {
  const runtime = await loadRuntime({
    importOrt: (path) => import(new URL(path, appUrl).href),
    fetchBytes: async (path) => new Uint8Array(await readFile(new URL(path, appUrl))),
  });
  const pipeline = createPipeline(runtime);
  const faces = await pipeline.analyze({ rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 1 }, async () => new Uint8ClampedArray(112 * 112 * 4));
  assert.deepEqual(faces, []);
  const t = new runtime.ort.Tensor('float32', new Float32Array(3 * 112 * 112).fill(128), [1, 3, 112, 112]);
  const out = await runtime.embedder.run({ [EMBEDDER.inputName]: t });
  assert.deepEqual(out[EMBEDDER.outputName].dims, [1, EMBEDDER.dims]);
});
```

3. Run the gate (see Verify). It reruns the fetcher (fast when files are present) and then the test.

## Acceptance criteria

- WHEN the real runtime and models load in Node THE SYSTEM SHALL analyze a blank frame and return no faces (test: "real runtime loads both models and analyzes a blank frame")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S004`.
The last line must be `GATE PASS S004`. On `GATE FAIL S004 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit runtime.js or pipeline.js. IF the test fails because of them THEN write a BLOCKED entry with the error text.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card S004` prints `GATE PASS S004`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S004: Prove the real runtime and models load and run in Node
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
