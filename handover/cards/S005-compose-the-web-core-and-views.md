# S005: Compose the web core and views in app.js

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S005 (seam), phase 4 |
| Depends on | T013, T014, T015, T016, T017, T021 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S005: web-core -> web-app (compose): letterboxScale, bestMatch, createAlertGate, createMemoryBackend, createIdbBackend, createLibrary, buildReport, parseReport, loadRuntime, createRequestCounter, createPipeline |
| Seam | S005-ui: web-ui -> web-app (compose): renderTopbar, renderFirstRun, renderPeople, renderWatch, renderReport |
| Requirements | R7, R8, R9, R10, R11 |

**Create:** `site/app/tests/app-imports.test.js`

**Modify:** `site/app/js/app.js`

**Read only:** `site/app/index.html`, `site/app/js/pipeline.js`, `site/app/js/runtime.js`, `site/app/js/store.js`, `site/app/js/match.js`, `site/app/js/report.js`, `site/app/js/views/shell.js`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S005`):

1. `node --test --test-reporter=tap site/app/tests/app-imports.test.js` -> exit 0, output contains `# pass 5`, output contains `# fail 0`
2. `node --test --test-reporter=tap site/app/tests/skeleton.test.js` -> exit 0, output contains `# pass 2`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`app.js` boots Sightry Web: loads the models with progress, runs the camera or a video file through the pipeline every 250 ms, enrols people, gates alerts, shows notifications, exports and opens reports; `app-imports.test.js` proves every import resolves and every element it needs exists in index.html (5 tests).

## Context

Seams web-core -> web-app and web-ui -> web-app (compose). Every module it imports passed its own tests in phases 3-4. `app.js` is the only file that touches the DOM, the camera, IndexedDB, `fetch` and `Notification`. It auto-boots only when `document` exists, so Node can import it.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const SAMPLE_INTERVAL_MS = 250;

export const ROUTES = Object.freeze(['watch', 'people', 'report']);

// pipeline.js   createPipeline({ort, detector, embedder}) -> {analyze(frame, cropAligned): Promise<Face[]>}
//               frame: {rgba: Uint8ClampedArray (640x640 letterboxed), scale: number}
//               cropAligned(transform: number[6]) -> Promise<Uint8ClampedArray> (112x112 RGBA)
//               Face: {detection: Detection, embedding: number[]}  (detection in source coords)
```

## Touch list

### site/app/js/app.js (modify)

Anchor `// @seam:compose`. Replace everything above the anchor (the T002 stub) with the composition code, and add the auto-boot line below the anchor. Keep the anchor line.

Before (whole file):

```js
// Composition root. Implemented by seam card S005.

export async function boot() {
  throw new Error('S005');
}

// @seam:compose
```

After (whole file, write exactly this):

```js
// Composition root (seam S005): camera, pipeline, library, gate, notifications and views.
import { DETECTOR, EMBEDDER, MATCH, ROUTES, SAMPLE_INTERVAL_MS } from './contracts.js';
import { letterboxScale } from './preprocess.js';
import { bestMatch, createAlertGate } from './match.js';
import { createIdbBackend, createLibrary, createMemoryBackend } from './store.js';
import { buildReport, parseReport } from './report.js';
import { createRequestCounter, loadRuntime } from './runtime.js';
import { createPipeline } from './pipeline.js';
import { renderFirstRun, renderTopbar } from './views/shell.js';
import { renderPeople } from './views/people.js';
import { renderWatch } from './views/watch.js';
import { renderReport } from './views/report.js';

export const REQUIRED_IDS = Object.freeze([
  'topbar', 'firstrun', 'workspace', 'stage', 'camera', 'overlay', 'hud', 'panel',
  'report', 'report-file', 'video-file', 'frame-canvas', 'crop-canvas',
]);

const STEPS = [
  { id: 'runtime', label: 'Runtime', detail: 'onnxruntime-web 1.31.1 · MIT' },
  { id: 'wasm', label: 'WebAssembly', detail: 'SIMD build · 11 MB · MIT' },
  { id: 'detector', label: 'Face detector', detail: 'YuNet · 0.2 MB · MIT' },
  { id: 'embedder', label: 'Face embedder', detail: 'SFace int8 · 9.9 MB · Apache-2.0' },
];

const pad = (n) => String(n).padStart(2, '0');

export function localIso(date) {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
    + `T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

export function routeFromHash(hash) {
  const name = String(hash || '').replace(/^#\/?/, '');
  return ROUTES.includes(name) ? name : 'watch';
}

export async function boot(doc = document) {
  const el = Object.fromEntries(REQUIRED_IDS.map((id) => [id, doc.getElementById(id)]));
  const state = {
    route: routeFromHash(location.hash),
    steps: STEPS.map((s, i) => ({ ...s, state: i === 0 ? 'loading' : 'waiting' })),
    error: null, ready: false, started: false, running: false,
    people: [], draft: { name: '', personId: null, shots: 0 }, message: null,
    sightings: [], dropped: 0, threshold: MATCH.threshold, notify: false,
    report: null, reportError: null,
  };
  const backend = globalThis.indexedDB ? createIdbBackend(globalThis.indexedDB) : createMemoryBackend();
  const library = createLibrary(backend, () => crypto.randomUUID(), () => new Date().toISOString());
  const counter = createRequestCounter(performance);
  const gate = createAlertGate(MATCH);
  let pipeline = null;
  let lastFaces = [];
  let busy = false;
  let timer = null;

  function render() {
    el.topbar.innerHTML = renderTopbar({ route: state.route, requests: counter.count(), watching: state.running });
    const showReport = state.route === 'report';
    el.report.hidden = !showReport;
    el.firstrun.hidden = showReport || state.started;
    el.workspace.hidden = showReport || !state.started;
    if (showReport) el.report.innerHTML = renderReport({ report: state.report, error: state.reportError });
    else if (!state.started) el.firstrun.innerHTML = renderFirstRun({ steps: state.steps, error: state.error, ready: state.ready });
    else el.panel.innerHTML = state.route === 'people'
      ? renderPeople({ people: state.people, draft: state.draft, message: state.message })
      : renderWatch({ sightings: state.sightings, threshold: state.threshold, notify: state.notify, dropped: state.dropped, running: state.running });
  }

  function refreshCounters() {
    const pill = doc.getElementById('network-pill');
    if (pill) pill.textContent = `${counter.count()} requests since models loaded`;
    const dropped = doc.getElementById('dropped-count');
    if (dropped) dropped.textContent = String(state.dropped);
  }

  function grabFrame() {
    const size = DETECTOR.size;
    const box = letterboxScale(el.camera.videoWidth, el.camera.videoHeight, size);
    const ctx = el['frame-canvas'].getContext('2d', { willReadFrequently: true });
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, size, size);
    ctx.drawImage(el.camera, 0, 0, box.width, box.height);
    return { rgba: ctx.getImageData(0, 0, size, size).data, scale: box.scale };
  }

  async function cropAligned(transform) {
    const size = EMBEDDER.size;
    const ctx = el['crop-canvas'].getContext('2d', { willReadFrequently: true });
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, size, size);
    ctx.setTransform(...transform);
    ctx.drawImage(el['frame-canvas'], 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    return ctx.getImageData(0, 0, size, size).data;
  }

  function drawOverlay(faces, matches) {
    const canvas = el.overlay;
    canvas.width = el.camera.videoWidth;
    canvas.height = el.camera.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.lineWidth = Math.max(2, canvas.width / 400);
    ctx.font = `500 ${Math.max(12, Math.round(canvas.width / 60))}px ui-monospace, monospace`;
    faces.forEach((face, i) => {
      const { x, y, width, height } = face.detection.box;
      const match = matches[i];
      ctx.strokeStyle = match ? '#86efc5' : '#6e797e';
      ctx.strokeRect(x, y, width, height);
      if (match) {
        ctx.fillStyle = '#86efc5';
        ctx.fillText(`${match.name} · ${match.score.toFixed(2)}`, x, Math.max(14, y - 8));
      }
    });
  }

  function notify(match) {
    if (!state.notify || typeof Notification === 'undefined' || Notification.permission !== 'granted') return;
    new Notification('Sightry', { body: `${match.name} seen · score ${match.score.toFixed(2)}`, tag: match.personId });
  }

  async function tick() {
    if (!state.running || busy || !pipeline || el.camera.readyState < 2) return;
    busy = true;
    try {
      const faces = await pipeline.analyze(grabFrame(), cropAligned);
      lastFaces = faces;
      if (state.route === 'people') { drawOverlay(faces, []); return; }
      const matches = faces.map((face) => bestMatch(face.embedding, state.people, state.threshold));
      state.dropped += matches.filter((m) => m === null).length;
      drawOverlay(faces, matches);
      const top = matches.filter(Boolean).sort((a, b) => b.score - a.score)[0] || null;
      if (gate.push(top ? top.personId : null, Date.now()) && top) {
        state.sightings.unshift({ at: localIso(new Date()), personId: top.personId, name: top.name, score: top.score });
        notify(top);
        if (state.route === 'watch') render();
      }
      refreshCounters();
    } finally {
      busy = false;
    }
  }

  function startWatching() {
    state.started = true;
    state.running = true;
    clearInterval(timer);
    timer = setInterval(tick, SAMPLE_INTERVAL_MS);
    render();
  }

  async function startCamera() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false });
      el.camera.srcObject = stream;
      await el.camera.play();
      startWatching();
    } catch {
      state.error = 'The camera could not be opened. Allow access in the address bar, or use a video file instead.';
      render();
    }
  }

  async function captureShot() {
    const face = [...lastFaces].sort((a, b) => b.detection.box.width * b.detection.box.height - a.detection.box.width * a.detection.box.height)[0];
    if (!face) { state.message = 'No face found. Face the camera and try again.'; render(); return; }
    try {
      if (!state.draft.personId) state.draft.personId = (await library.add(state.draft.name)).id;
      const person = await library.addEmbedding(state.draft.personId, face.embedding);
      state.draft.shots = person.embeddings.length;
      state.message = null;
    } catch (error) {
      state.message = error.message;
    }
    state.people = await library.list();
    render();
  }

  function exportSession() {
    const report = buildReport({ people: state.people, sightings: [...state.sightings].reverse(), dropped: state.dropped, now: localIso(new Date()) });
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' }));
    const link = doc.createElement('a');
    link.href = url;
    link.download = `sightry-session-${report.exportedAt.slice(0, 10)}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const actions = {
    route: (target) => { location.hash = `#/${target.dataset.route}`; },
    'start-camera': startCamera,
    'use-video-file': () => el['video-file'].click(),
    capture: captureShot,
    'new-person': () => { state.draft = { name: '', personId: null, shots: 0 }; state.message = null; render(); },
    'remove-person': async (target) => { await library.remove(target.dataset.id); state.people = await library.list(); render(); },
    pause: () => { state.running = false; render(); },
    resume: () => { state.running = true; render(); },
    export: exportSession,
    'open-report': () => el['report-file'].click(),
  };

  doc.addEventListener('click', (event) => {
    const target = event.target.closest('[data-action]');
    if (target && target.type !== 'checkbox' && actions[target.dataset.action]) actions[target.dataset.action](target);
  });
  doc.addEventListener('input', (event) => {
    if (event.target.id === 'enroll-name') state.draft.name = event.target.value;
    if (event.target.id === 'threshold') {
      state.threshold = Number(event.target.value);
      doc.getElementById('threshold-value').textContent = state.threshold.toFixed(2);
    }
  });
  doc.addEventListener('change', async (event) => {
    const target = event.target;
    if (target.dataset.action === 'notify') {
      state.notify = target.checked && typeof Notification !== 'undefined' && (await Notification.requestPermission()) === 'granted';
      target.checked = state.notify;
    }
    if (target.id === 'video-file' && target.files[0]) {
      el.camera.srcObject = null;
      el.camera.src = URL.createObjectURL(target.files[0]);
      el.camera.loop = true;
      await el.camera.play();
      startWatching();
    }
    if (target.id === 'report-file' && target.files[0]) {
      try {
        state.report = parseReport(await target.files[0].text());
        state.reportError = null;
      } catch (error) {
        state.reportError = error.message;
      }
      target.value = '';
      render();
    }
  });
  addEventListener('hashchange', () => { state.route = routeFromHash(location.hash); render(); });

  state.people = await library.list();
  render();
  try {
    const base = new URL('../', import.meta.url);
    const runtime = await loadRuntime({
      importOrt: (path) => import(new URL(path, base).href),
      fetchBytes: async (path) => {
        const response = await fetch(new URL(path, base));
        if (!response.ok) throw new Error(String(response.status));
        return new Uint8Array(await response.arrayBuffer());
      },
      onProgress: (id) => {
        const index = state.steps.findIndex((s) => s.id === id);
        state.steps[index].state = 'done';
        if (state.steps[index + 1]) state.steps[index + 1].state = 'loading';
        render();
      },
    });
    pipeline = createPipeline(runtime);
    counter.start();
    state.ready = true;
  } catch (error) {
    state.error = `${error.message} Run python scripts/fetch_web_assets.py, or reload the page.`;
  }
  render();
}

// @seam:compose
if (typeof document !== 'undefined') boot();
```

## Steps

1. Create `site/app/tests/app-imports.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { REQUIRED_IDS, boot, localIso, routeFromHash } from '../js/app.js';

const appDir = new URL('../', import.meta.url);

test('app.js imports every module without a DOM and exports boot', () => {
  assert.equal(typeof boot, 'function');
});

test('localIso formats local time without a zone', () => {
  assert.equal(localIso(new Date(2026, 10, 28, 8, 4, 9)), '2026-11-28T08:04:09');
});

test('routeFromHash falls back to watch', () => {
  assert.equal(routeFromHash('#/people'), 'people');
  assert.equal(routeFromHash('#/report'), 'report');
  assert.equal(routeFromHash('#/nope'), 'watch');
  assert.equal(routeFromHash(''), 'watch');
});

test('index.html has every element app.js needs, exactly once', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  for (const id of REQUIRED_IDS) {
    assert.equal(html.split(`id="${id}"`).length - 1, 1, id);
  }
});

test('index.html and app.css stay flat and CSP-safe', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  const css = await readFile(new URL('app.css', appDir), 'utf8');
  assert.doesNotMatch(html, /style=/);
  assert.doesNotMatch(html, /<script>(?!<)/);
  assert.match(html, /script-src 'self' 'wasm-unsafe-eval'/);
  assert.doesNotMatch(css, /gradient|italic|box-shadow/);
});
```

2. Replace the whole content of `site/app/js/app.js` with the After block in the Touch list.

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL import every module without a DOM and export boot (test: "app.js imports every module without a DOM and exports boot")
- THE SYSTEM SHALL stamp sightings with local time and no zone suffix (test: "localIso formats local time without a zone")
- IF the hash names no route THEN THE SYSTEM SHALL show Watch (test: "routeFromHash falls back to watch")
- THE SYSTEM SHALL find each element it needs exactly once in index.html (test: "index.html has every element app.js needs, exactly once")
- THE SYSTEM SHALL keep the page free of inline styles and scripts and the stylesheet flat (test: "index.html and app.css stay flat and CSP-safe")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S005`.
The last line must be `GATE PASS S005`. On `GATE FAIL S005 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit index.html or any module app.js imports. IF an import or element is missing THEN write a BLOCKED entry.
- Do not set `element.style` or `style=` anywhere; show and hide with the `hidden` property.
- Do not add network calls other than the same-origin asset fetches in `loadRuntime`.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card S005` prints `GATE PASS S005`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S005: Compose the web core and views in app.js
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
