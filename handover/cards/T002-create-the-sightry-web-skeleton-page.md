# T002: Create the Sightry Web skeleton: page, stubs and test

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T002 (skeleton), phase 1 |
| Depends on | C0 |
| Effort | low |
| Budget | 17 non-test files, ~400 changed lines, 40 turns, 3 fix attempts |
| Requirements | R7, R13 |

**Create:** `site/app/package.json`, `site/app/index.html`, `site/app/app.css`, `site/app/js/decode.js`, `site/app/js/preprocess.js`, `site/app/js/align.js`, `site/app/js/match.js`, `site/app/js/store.js`, `site/app/js/report.js`, `site/app/js/runtime.js`, `site/app/js/pipeline.js`, `site/app/js/views/shell.js`, `site/app/js/views/people.js`, `site/app/js/views/watch.js`, `site/app/js/views/report.js`, `site/app/js/app.js`, `site/app/tests/skeleton.test.js`

**Modify:** `.gitignore`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T002`):

1. `node --test --test-reporter=tap site/app/tests/skeleton.test.js` -> exit 0, output contains `# pass 2`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/` holds the final `index.html`, a placeholder stylesheet and one stub per web module, and `skeleton.test.js` proves every contract export exists (2 tests).

## Context

Runs in parallel with T001 (no shared files). Build cards T010-T021 fill the stubs; seam S005 writes `app.js`. `site/app/js/contracts.js` already exists (planner contract). `package.json` sets `"type": "module"` so Node runs the ES modules in tests.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const DETECTOR = Object.freeze({
  inputName: 'input',
  size: 640,
  strides: Object.freeze([8, 16, 32]),
  scoreThreshold: 0.6,
  nmsIou: 0.3,
  topK: 20,
  maxFaces: 5,
});

export const MATCH = Object.freeze({
  threshold: 0.40,
  minThreshold: 0.30,
  maxThreshold: 0.60,
  windowSize: 3,
  requiredHits: 2,
  cooldownMs: 60000,
  maxPhotosPerPerson: 5,
});

// Module map: exact exports per file (all under site/app/js/). Cards implement these signatures.
//
// decode.js     decodeYunet(outputs: Object<string, TensorLike>, options = DETECTOR) -> Detection[]
//               nms(detections: Detection[], iou: number, topK: number) -> Detection[]
// preprocess.js letterboxScale(width, height, size) -> {scale, width, height}
//               toBgrPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, BGR)
//               toRgbPlanes(rgba: Uint8ClampedArray, width, height) -> Float32Array   (NCHW, RGB)
//               scaleDetection(detection: Detection, factor: number) -> Detection     (divides coords)
// align.js      similarityTransform(src: number[][], dst: number[][]) -> [a, b, c, d, e, f]
//               l2normalize(vector: ArrayLike<number>) -> number[]
// match.js      cosine(a, b) -> number
//               bestMatch(embedding: number[], people: Person[], threshold: number) -> Match | null
//               createAlertGate(options = MATCH) -> {push(personId: string | null, nowMs: number): string | null}
// store.js      createMemoryBackend() -> KeyValueBackend
//               createIdbBackend(indexedDB) -> KeyValueBackend
//               createLibrary(backend: KeyValueBackend, makeId: () => string, now: () => string) -> Library
//               Library: list(): Promise<Person[]>, add(name): Promise<Person>,
//                        addEmbedding(id, embedding): Promise<Person>, remove(id): Promise<void>
// report.js     buildReport({people, sightings, dropped, now}) -> Report
//               parseReport(text: string) -> Report
// runtime.js    loadRuntime({importOrt, fetchBytes, onProgress}) -> Promise<{ort, detector, embedder}>
//               createRequestCounter(perf) -> {start(): void, count(): number}
// pipeline.js   createPipeline({ort, detector, embedder}) -> {analyze(frame, cropAligned): Promise<Face[]>}
//               frame: {rgba: Uint8ClampedArray (640x640 letterboxed), scale: number}
//               cropAligned(transform: number[6]) -> Promise<Uint8ClampedArray> (112x112 RGBA)
//               Face: {detection: Detection, embedding: number[]}  (detection in source coords)
// views/*.js    render functions returning HTML strings (see each view card)
// app.js        composition root (seam S005)
```

## Current state

`site/app/` contains only `js/contracts.js`. Nothing else in this card exists yet.

## Steps

1. Create `site/app/tests/skeleton.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const EXPECTED = {
  'decode.js': ['decodeYunet', 'nms'],
  'preprocess.js': ['letterboxScale', 'toBgrPlanes', 'toRgbPlanes', 'scaleDetection'],
  'align.js': ['similarityTransform', 'l2normalize'],
  'match.js': ['cosine', 'bestMatch', 'createAlertGate'],
  'store.js': ['createMemoryBackend', 'createIdbBackend', 'createLibrary'],
  'report.js': ['buildReport', 'parseReport'],
  'runtime.js': ['loadRuntime', 'createRequestCounter'],
  'pipeline.js': ['createPipeline'],
  'views/shell.js': ['escapeHtml', 'renderTopbar', 'renderFirstRun'],
  'views/people.js': ['renderPeople'],
  'views/watch.js': ['renderWatch'],
  'views/report.js': ['renderReport'],
  'app.js': ['boot'],
};

test('every web module exposes its contract exports', async () => {
  for (const [file, names] of Object.entries(EXPECTED)) {
    const mod = await import(`../js/${file}`);
    for (const name of names) assert.equal(typeof mod[name], 'function', `${file} ${name}`);
  }
});

test('index.html loads the stylesheet and app.js as a module', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(html, /<link rel="stylesheet" href="app.css">/);
  assert.match(html, /<script type="module" src="js\/app.js"><\/script>/);
});
```

2. Create `site/app/package.json` with exactly this content:

```json
{
  "name": "sightry-web",
  "private": true,
  "type": "module",
  "scripts": { "test": "node --test \"tests/*.test.js\"" }
}
```

3. Create `site/app/index.html` with exactly this content:

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="theme-color" content="#0B0E10">
<meta name="description" content="Sightry Web recognises people you enroll, entirely inside this browser tab.">
<title>Sightry Web</title>
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="app.css">
<script type="module" src="js/app.js"></script>
</head>
<body>
<header id="topbar" class="topbar"></header>
<section id="firstrun" class="firstrun" hidden></section>
<main id="workspace" class="workspace" hidden>
<div id="stage" class="stage">
<video id="camera" autoplay muted playsinline></video>
<canvas id="overlay" class="overlay"></canvas>
<p id="hud" class="hud">Frames stay in memory</p>
</div>
<aside id="panel" class="panel"></aside>
</main>
<section id="report" class="report" hidden></section>
<input id="report-file" type="file" accept="application/json,.json" hidden>
<input id="video-file" type="file" accept="video/*" hidden>
<canvas id="frame-canvas" width="640" height="640" hidden></canvas>
<canvas id="crop-canvas" width="112" height="112" hidden></canvas>
</body>
</html>
```

4. Create `site/app/app.css` with exactly this content:

```css
/* Sightry Web styles. Written in full by card T018. */
```

5. Create `site/app/js/decode.js` with exactly this content:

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

6. Create `site/app/js/preprocess.js` with exactly this content:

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

7. Create `site/app/js/align.js` with exactly this content:

```js
// Five-point face alignment and vector normalisation. Implemented by card T012.

export function similarityTransform(src, dst) {
  throw new Error('T012');
}

export function l2normalize(vector) {
  throw new Error('T012');
}
```

8. Create `site/app/js/match.js` with exactly this content:

```js
// Cosine matching against enrolled people and the alert gate. Implemented by card T013.
import { MATCH } from './contracts.js';

export function cosine(a, b) {
  throw new Error('T013');
}

export function bestMatch(embedding, people, threshold) {
  throw new Error('T013');
}

export function createAlertGate(options = MATCH) {
  throw new Error('T013');
}
```

9. Create `site/app/js/store.js` with exactly this content:

```js
// People library on IndexedDB, with an in-memory backend for tests. Implemented by card T014.

export function createMemoryBackend() {
  throw new Error('T014');
}

export function createIdbBackend(indexedDB) {
  throw new Error('T014');
}

export function createLibrary(backend, makeId, now) {
  throw new Error('T014');
}
```

10. Create `site/app/js/report.js` with exactly this content:

```js
// Session report export and import. Reports never contain embeddings or images. Implemented by card T015.

export function buildReport({ people, sightings, dropped, now }) {
  throw new Error('T015');
}

export function parseReport(text) {
  throw new Error('T015');
}
```

11. Create `site/app/js/runtime.js` with exactly this content:

```js
// Loads onnxruntime-web and both face models from same-origin bytes, and counts later requests. Implemented by card T016.

export async function loadRuntime({ importOrt, fetchBytes, onProgress = () => {} }) {
  throw new Error('T016');
}

export function createRequestCounter(perf) {
  throw new Error('T016');
}
```

12. Create `site/app/js/pipeline.js` with exactly this content:

```js
// One frame in, recognised faces out: detect, decode, align, embed. Implemented by card T017.

export function createPipeline({ ort, detector, embedder }) {
  throw new Error('T017');
}
```

13. Create `site/app/js/views/shell.js` with exactly this content:

```js
// Top bar and first-run screen. Implemented by card T018.

export function escapeHtml(value) {
  throw new Error('T018');
}

export function renderTopbar({ route, requests, watching }) {
  throw new Error('T018');
}

export function renderFirstRun({ steps, error, ready }) {
  throw new Error('T018');
}
```

14. Create `site/app/js/views/people.js` with exactly this content:

```js
// People panel: enrol with the camera and manage the in-browser library. Implemented by card T019.

export function renderPeople({ people, draft, message }) {
  throw new Error('T019');
}
```

15. Create `site/app/js/views/watch.js` with exactly this content:

```js
// Watch panel: sightings this session, dropped counter, threshold and notifications. Implemented by card T020.

export function renderWatch({ sightings, threshold, notify, dropped, running }) {
  throw new Error('T020');
}
```

16. Create `site/app/js/views/report.js` with exactly this content:

```js
// Read-only viewer for an exported session report. Implemented by card T021.

export function renderReport({ report, error }) {
  throw new Error('T021');
}
```

17. Create `site/app/js/app.js` with exactly this content:

```js
// Composition root. Implemented by seam card S005.

export async function boot() {
  throw new Error('S005');
}

// @seam:compose
```

18. Edit `.gitignore`: append these three lines at the end of the file (after `handover/.run/` and the IDE lines):

```text

# Sightry Web assets, fetched by scripts/fetch_web_assets.py
site/app/vendor/
site/app/models/
```

19. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL expose every export listed in the module map as a function (test: "every web module exposes its contract exports")
- THE SYSTEM SHALL load app.css and js/app.js (type module) from index.html (test: "index.html loads the stylesheet and app.js as a module")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T002`.
The last line must be `GATE PASS T002`. On `GATE FAIL T002 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not implement any stub; every stub keeps its `throw new Error('<card id>')` body.
- Do not add inline `style=` attributes or inline scripts to index.html (the CSP forbids them).
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T002` prints `GATE PASS T002`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T002: Create the Sightry Web skeleton: page, stubs and test
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
