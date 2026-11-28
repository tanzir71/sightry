# S102: Recompose Sightry Web on the restyled views

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | S102 (seam), phase 8 |
| Depends on | T126 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Seam | S102: web-core -> web-app (compose): qualityChecks, meanLuma |
| Seam | S102-ui: web-ui -> web-app (compose): renderCounters, renderAlert, renderSheet, renderPauseButton |
| Requirements | R23, R24, R25 |

**Create:** none

**Modify:** `site/app/js/app.js`, `site/app/index.html`, `site/app/tests/app-imports.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S102`):

1. `node --test --test-reporter=tap site/app/tests/app-imports.test.js` -> exit 0, output contains `# pass 8`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`app.js` and `index.html` use the restyled views, the quality checks and the UI kit, keep the `// @seam:compose` anchor, and `app-imports.test.js` passes.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. This is the join between web-core (`quality.js`, `report.js`), web-ui (the four view modules and `app.css`) and the page. New behaviour: streaming download progress per asset, the preload strip, quality chips and pose prompts while enrolling, adding photos by drag and drop or folder (Chrome and Edge), detection boxes drawn in the Figma style, the alert card and mobile sheet, and a `camera` on every sighting (`Webcam` or `Video file`). Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ASSETS, DETECTOR, EMBEDDER, MATCH, ROUTES, SAMPLE_INTERVAL_MS  (unchanged from v0.2)
// app.js        composition root (seam S005, restyled by v0.3 seam S102)
```

## Touch list

- `site/app/js/app.js`: whole file replaced; the `// @seam:compose` line stays last.
- `site/app/index.html`: whole file replaced (same CSP, new markup ids).
- `site/app/tests/app-imports.test.js`: whole file replaced.

## Steps

1. Replace the whole content of `site/app/js/app.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Composition root: camera, pipeline, library, gate, notifications and views (Figma page "Web app · GitHub Pages").
import { ASSETS, DETECTOR, EMBEDDER, MATCH, ROUTES, SAMPLE_INTERVAL_MS } from './contracts.js';
import { letterboxScale } from './preprocess.js';
import { bestMatch, createAlertGate } from './match.js';
import { createIdbBackend, createLibrary, createMemoryBackend } from './store.js';
import { buildReport, parseReport } from './report.js';
import { createRequestCounter, loadRuntime } from './runtime.js';
import { createPipeline } from './pipeline.js';
import { meanLuma, qualityChecks } from './quality.js';
import { escapeHtml, renderFirstRun, renderTopbar } from './views/shell.js';
import { renderPeople } from './views/people.js';
import { renderAlert, renderCounters, renderPauseButton, renderSheet, renderWatch } from './views/watch.js';
import { renderReport } from './views/report.js';

export const REQUIRED_IDS = Object.freeze([
  'topbar', 'firstrun', 'workspace', 'stage', 'camera', 'overlay', 'guide', 'quality', 'hud', 'counters',
  'memory-note', 'stage-alert', 'stage-actions', 'panel', 'sheet', 'report', 'report-file', 'video-file',
  'photo-files', 'frame-canvas', 'crop-canvas',
]);

// Load order matches loadRuntime: runtime + wasm, then detector, then embedder.
export const STEPS = Object.freeze([
  { id: 'runtime', label: 'Runtime', detail: 'onnxruntime-web, WASM · 14.9 MB · MIT', paths: [ASSETS.runtime, ASSETS.wasm], doneOn: 'wasm' },
  { id: 'detector', label: 'Face detector', detail: 'YuNet · 0.2 MB · MIT', paths: [ASSETS.detector], doneOn: 'detector' },
  { id: 'embedder', label: 'Face embedder', detail: 'SFace int8 · 9.9 MB · Apache-2.0', paths: [ASSETS.embedder], doneOn: 'embedder' },
]);

const IMAGE_TYPES = /\.(jpe?g|png)$/i;
const pad = (n) => String(n).padStart(2, '0');

export function localIso(date) {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
    + `T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`;
}

export function routeFromHash(hash) {
  const name = String(hash || '').replace(/^#\/?/, '');
  return ROUTES.includes(name) ? name : 'watch';
}

export function largestFace(faces) {
  return [...faces].sort((a, b) => b.detection.box.width * b.detection.box.height - a.detection.box.width * a.detection.box.height)[0] || null;
}

export async function boot(doc = document) {
  const el = Object.fromEntries(REQUIRED_IDS.map((id) => [id, doc.getElementById(id)]));
  const state = {
    route: routeFromHash(location.hash),
    steps: STEPS.map((s, i) => ({ id: s.id, label: s.label, detail: s.detail, state: i === 0 ? 'loading' : 'waiting', percent: 0 })),
    error: null, ready: false, started: false, running: false,
    people: [], draft: { name: '', personId: null, shots: 0 }, message: null,
    sightings: [], dropped: 0, threshold: MATCH.threshold, notify: false,
    report: null, reportError: null, reportName: null,
    camera: 'Webcam', alert: null, alertIndex: 0,
    folderSupported: typeof globalThis.showDirectoryPicker === 'function',
  };
  const backend = globalThis.indexedDB ? createIdbBackend(globalThis.indexedDB) : createMemoryBackend();
  const library = createLibrary(backend, () => crypto.randomUUID(), () => new Date().toISOString());
  const counter = createRequestCounter(performance);
  const gate = createAlertGate(MATCH);
  let pipeline = null;
  let lastFaces = [];
  let busy = false;
  let timer = null;

  function renderStage() {
    const enrolling = state.route === 'people';
    el.guide.hidden = !enrolling;
    el.quality.hidden = !enrolling;
    el['memory-note'].hidden = !enrolling;
    el.counters.hidden = enrolling;
    el['stage-alert'].hidden = enrolling;
    el['stage-actions'].hidden = enrolling;
    el.hud.classList.toggle('c-known', enrolling);
    el.hud.classList.toggle('c-tertiary', !enrolling);
    if (enrolling) {
      el.hud.textContent = state.draft.shots >= MATCH.maxPhotosPerPerson
        ? `All ${MATCH.maxPhotosPerPerson} shots taken`
        : `Hold still · shot ${state.draft.shots + 1} of ${MATCH.maxPhotosPerPerson}`;
    } else {
      el.hud.innerHTML = `<span class="hud-long">${escapeHtml(state.camera)} · ${Math.round(1000 / SAMPLE_INTERVAL_MS)} samples a second · frames in memory only</span>`
        + `<span class="hud-short">${escapeHtml(state.camera)} · memory only</span>`;
    }
    el.counters.innerHTML = renderCounters({ seen: state.sightings.length, dropped: state.dropped });
    el['stage-alert'].innerHTML = renderAlert(state.alert, state.alertIndex);
    el['stage-actions'].innerHTML = renderPauseButton(state.running);
  }

  function render() {
    const showReport = state.route === 'report';
    doc.body.dataset.route = state.route;
    el.topbar.hidden = !state.started && !showReport;
    el.topbar.innerHTML = renderTopbar({ route: state.route, requests: counter.count(), watching: state.running, canOpenReport: Boolean(state.report) });
    el.report.hidden = !showReport;
    el.firstrun.hidden = showReport || state.started;
    el.workspace.hidden = showReport || !state.started;
    el.workspace.dataset.route = state.route;
    if (showReport) {
      el.report.innerHTML = renderReport({ report: state.report, error: state.reportError, fileName: state.reportName });
    } else if (!state.started) {
      el.firstrun.innerHTML = renderFirstRun({ steps: state.steps, error: state.error, ready: state.ready });
    } else {
      el.panel.innerHTML = state.route === 'people'
        ? renderPeople({ people: state.people, draft: state.draft, message: state.message, folderSupported: state.folderSupported })
        : renderWatch({ sightings: state.sightings, threshold: state.threshold, notify: state.notify, now: localIso(new Date()) });
      el.sheet.innerHTML = renderSheet({ sighting: state.alert, index: state.alertIndex, running: state.running });
      renderStage();
    }
  }

  function refreshLive() {
    const pill = doc.getElementById('network-pill');
    if (pill) {
      const n = counter.count();
      pill.querySelector('.pill-long').textContent = `${n} requests since models loaded`;
      pill.querySelector('.pill-short').textContent = `${n} requests`;
    }
    el.counters.innerHTML = renderCounters({ seen: state.sightings.length, dropped: state.dropped });
  }

  // Draw any image source letterboxed into the 640x640 frame canvas and read it back.
  function grabFrame(source, width, height) {
    const size = DETECTOR.size;
    const box = letterboxScale(width, height, size);
    const ctx = el['frame-canvas'].getContext('2d', { willReadFrequently: true });
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, size, size);
    ctx.drawImage(source, 0, 0, box.width, box.height);
    return { rgba: ctx.getImageData(0, 0, size, size).data, scale: box.scale, visibleHeight: box.height };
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

  // Detection overlay in the Figma "Detection" style: 1.5px box, radius 8, tag above it.
  function drawOverlay(faces, matches) {
    const canvas = el.overlay;
    canvas.width = el.camera.videoWidth;
    canvas.height = el.camera.videoHeight;
    const shown = Math.min(canvas.clientWidth, canvas.clientHeight * (canvas.width / canvas.height)) || canvas.width;
    const k = canvas.width / shown;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.font = `500 ${11 * k}px "Geist Mono", ui-monospace, monospace`;
    if ('letterSpacing' in ctx) ctx.letterSpacing = `${0.77 * k}px`;
    ctx.textBaseline = 'middle';
    faces.forEach((face, i) => {
      const { x, y, width, height } = face.detection.box;
      const match = matches ? matches[i] : null;
      const known = Boolean(match);
      const label = (known ? `${match.name} · ${match.score.toFixed(2)}` : matches ? 'Unknown · dropped' : 'Face').toUpperCase();
      ctx.lineWidth = 1.5 * k;
      ctx.strokeStyle = known || !matches ? '#86efc5' : '#6e797e';
      ctx.beginPath();
      ctx.roundRect(x, y, width, height, 8 * k);
      ctx.stroke();
      const tagW = ctx.measureText(label).width + 16 * k;
      const tagH = 23 * k;
      const tagY = Math.max(0, y - 30 * k);
      ctx.fillStyle = known || !matches ? '#86efc5' : '#242c31';
      ctx.beginPath();
      ctx.roundRect(x, tagY, tagW, tagH, 6 * k);
      ctx.fill();
      ctx.fillStyle = known || !matches ? '#05231a' : '#a3adb1';
      ctx.fillText(label, x + 8 * k, tagY + tagH / 2);
    });
  }

  function showQuality(faces, frame) {
    const face = largestFace(faces);
    const b = face ? face.detection.box : null;
    const luma = b ? meanLuma(frame.rgba, DETECTOR.size, { x: b.x * frame.scale, y: b.y * frame.scale, width: b.width * frame.scale, height: b.height * frame.scale }) : 0;
    const scaled = faces.map((f) => ({ box: { height: f.detection.box.height * frame.scale } }));
    const checks = qualityChecks({ faces: scaled, frameHeight: frame.visibleHeight, luma, shots: state.draft.shots });
    el.quality.innerHTML = checks.map((c) => `<span class="chip chip-${c.tone}">${escapeHtml(c.text)}</span>`).join('');
  }

  function notify(match) {
    if (!state.notify || typeof Notification === 'undefined' || Notification.permission !== 'granted') return;
    new Notification('Sightry', { body: `${match.name} is here · score ${match.score.toFixed(2)}`, tag: match.personId });
  }

  async function tick() {
    if (!state.running || busy || !pipeline || el.camera.readyState < 2) return;
    busy = true;
    try {
      const frame = grabFrame(el.camera, el.camera.videoWidth, el.camera.videoHeight);
      const faces = await pipeline.analyze(frame, cropAligned);
      lastFaces = faces;
      if (state.route === 'people') {
        drawOverlay(faces, null);
        showQuality(faces, frame);
        return;
      }
      const matches = faces.map((face) => bestMatch(face.embedding, state.people, state.threshold));
      state.dropped += matches.filter((m) => m === null).length;
      drawOverlay(faces, matches);
      const top = matches.filter(Boolean).sort((a, b) => b.score - a.score)[0] || null;
      if (gate.push(top ? top.personId : null, Date.now()) && top) {
        const sighting = { at: localIso(new Date()), personId: top.personId, name: top.name, score: top.score, camera: state.camera };
        state.sightings.unshift(sighting);
        state.alert = sighting;
        state.alertIndex = state.people.findIndex((p) => p.id === top.personId);
        notify(top);
        if (state.route === 'watch') render();
      }
      refreshLive();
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
      state.camera = 'Webcam';
      await el.camera.play();
      startWatching();
    } catch {
      state.error = 'The camera could not be opened. Allow access in the address bar, or use a video file instead.';
      render();
    }
  }

  async function ensurePerson() {
    if (!state.draft.personId) state.draft.personId = (await library.add(state.draft.name)).id;
    return state.draft.personId;
  }

  async function captureShot() {
    const face = largestFace(lastFaces);
    if (!face) { state.message = 'No face found. Face the camera and try again.'; render(); return; }
    try {
      const person = await library.addEmbedding(await ensurePerson(), face.embedding);
      state.draft.shots = person.embeddings.length;
      state.message = null;
    } catch (error) {
      state.message = error.message;
    }
    state.people = await library.list();
    render();
  }

  // Enroll from image files (drop zone, file picker or library folder). Returns {added, skipped}.
  async function enrollImages(personId, files) {
    let added = 0;
    let skipped = 0;
    const wasRunning = state.running;
    state.running = false;
    while (busy) await new Promise((r) => setTimeout(r, 20));
    try {
      for (const file of files) {
        const bitmap = await createImageBitmap(file);
        const frame = grabFrame(bitmap, bitmap.width, bitmap.height);
        bitmap.close();
        const face = largestFace(await pipeline.analyze(frame, cropAligned));
        if (!face) { skipped += 1; continue; }
        try {
          await library.addEmbedding(personId, face.embedding);
          added += 1;
        } catch {
          skipped += 1;
        }
      }
    } finally {
      state.running = wasRunning;
    }
    return { added, skipped };
  }

  async function addPhotos(files) {
    const images = [...files].filter((f) => IMAGE_TYPES.test(f.name));
    if (!images.length) return;
    try {
      const personId = await ensurePerson();
      const { added, skipped } = await enrollImages(personId, images);
      state.people = await library.list();
      state.draft.shots = state.people.find((p) => p.id === personId)?.embeddings.length || 0;
      state.message = `Added ${added} photo${added === 1 ? '' : 's'}${skipped ? `, skipped ${skipped} without one clear face or over the limit` : ''}.`;
    } catch (error) {
      state.message = error.message;
    }
    render();
  }

  async function pickFolder() {
    let root;
    try {
      root = await globalThis.showDirectoryPicker({ mode: 'read' });
    } catch {
      return;
    }
    const summary = [];
    for await (const [name, handle] of root.entries()) {
      if (handle.kind !== 'directory') continue;
      const files = [];
      for await (const [fileName, fileHandle] of handle.entries()) {
        if (fileHandle.kind === 'file' && IMAGE_TYPES.test(fileName) && files.length < MATCH.maxPhotosPerPerson) files.push(await fileHandle.getFile());
      }
      if (!files.length) continue;
      const existing = state.people.find((p) => p.name.toLowerCase() === name.toLowerCase());
      const person = existing || await library.add(name);
      const { added } = await enrollImages(person.id, files);
      summary.push(`${name} (${added})`);
      state.people = await library.list();
    }
    state.message = summary.length ? `Added from library: ${summary.join(', ')}.` : 'No person folders with JPG or PNG photos were found.';
    render();
  }

  function exportSession() {
    const report = buildReport({ people: state.people, sightings: [...state.sightings].reverse(), dropped: state.dropped, now: localIso(new Date()) });
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' }));
    const link = doc.createElement('a');
    link.href = url;
    link.download = `sightry-export-${report.exportedAt.slice(0, 10)}.json`;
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
    'add-photos': () => el['photo-files'].click(),
    'pick-folder': pickFolder,
    pause: () => { state.running = false; render(); },
    resume: () => { state.running = true; render(); },
    'dismiss-alert': () => { state.alert = null; render(); },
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
  doc.addEventListener('dragover', (event) => {
    if (event.target.closest && event.target.closest('#drop-zone')) event.preventDefault();
  });
  doc.addEventListener('drop', (event) => {
    if (!event.target.closest || !event.target.closest('#drop-zone')) return;
    event.preventDefault();
    addPhotos(event.dataTransfer.files);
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
      state.camera = 'Video file';
      await el.camera.play();
      startWatching();
    }
    if (target.id === 'photo-files' && target.files.length) {
      await addPhotos(target.files);
      target.value = '';
    }
    if (target.id === 'report-file' && target.files[0]) {
      try {
        state.report = parseReport(await target.files[0].text());
        state.reportName = target.files[0].name;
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
    const stepFor = (path) => state.steps[STEPS.findIndex((s) => s.paths.includes(path))];
    const runtime = await loadRuntime({
      importOrt: (path) => import(new URL(path, base).href),
      fetchBytes: async (path) => {
        const response = await fetch(new URL(path, base));
        if (!response.ok) throw new Error(String(response.status));
        const total = Number(response.headers.get('content-length')) || 0;
        const step = stepFor(path);
        if (!total || !response.body || !step) return new Uint8Array(await response.arrayBuffer());
        const reader = response.body.getReader();
        const chunks = [];
        let received = 0;
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          chunks.push(value);
          received += value.length;
          step.percent = Math.min(99, (received / total) * 100);
          render();
        }
        const bytes = new Uint8Array(received);
        let offset = 0;
        for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
        return bytes;
      },
      onProgress: (id) => {
        const index = STEPS.findIndex((s) => s.doneOn === id);
        if (index < 0) return;
        state.steps[index].state = 'done';
        state.steps[index].percent = 100;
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

2. Replace the whole content of `site/app/index.html` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="theme-color" content="#0B0E10">
<meta name="description" content="Sightry Web recognizes the people you enroll, entirely inside this browser tab.">
<title>Sightry Web</title>
<link rel="icon" href="../favicon.ico" sizes="48x48">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<link rel="manifest" href="../site.webmanifest">
<link rel="stylesheet" href="../assets/ui/tokens.css">
<link rel="stylesheet" href="../assets/ui/components.css">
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
<div id="guide" class="guide" hidden></div>
<div id="quality" class="quality" hidden></div>
<p id="hud" class="hud t-caps"></p>
<p id="counters" class="counters t-caps"></p>
<p id="memory-note" class="memory-note t-caps" hidden>Frames: memory only</p>
<div id="stage-alert" class="stage-alert"></div>
<div id="stage-actions" class="stage-actions"></div>
</div>
<aside id="panel" class="panel"></aside>
<section id="sheet" class="sheet" aria-label="Latest sighting"></section>
</main>
<section id="report" class="report" hidden></section>
<input id="report-file" type="file" accept="application/json,.json" hidden>
<input id="video-file" type="file" accept="video/*" hidden>
<input id="photo-files" type="file" accept="image/jpeg,image/png" multiple hidden>
<canvas id="frame-canvas" width="640" height="640" hidden></canvas>
<canvas id="crop-canvas" width="112" height="112" hidden></canvas>
</body>
</html>
```

3. Replace the whole content of `site/app/tests/app-imports.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { REQUIRED_IDS, STEPS, boot, largestFace, localIso, routeFromHash } from '../js/app.js';
import { ASSETS } from '../js/contracts.js';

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

test('STEPS cover every asset path once, in load order', () => {
  assert.deepEqual(STEPS.map((s) => s.id), ['runtime', 'detector', 'embedder']);
  assert.deepEqual(STEPS.flatMap((s) => s.paths).sort(), Object.values(ASSETS).sort());
});

test('largestFace picks the biggest box', () => {
  const f = (w, h) => ({ detection: { box: { x: 0, y: 0, width: w, height: h } } });
  assert.equal(largestFace([]), null);
  assert.deepEqual(largestFace([f(10, 10), f(30, 20), f(20, 20)]), f(30, 20));
});

test('index.html loads the shared UI kit, favicons and manifest', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  for (const href of ['../assets/ui/tokens.css', '../assets/ui/components.css', 'app.css', '../favicon.ico', '../favicon.svg', '../apple-touch-icon.png', '../site.webmanifest']) {
    assert.match(html, new RegExp(`href="${href.replace(/[.]/g, '[.]')}"`), href);
  }
});
```

## Acceptance criteria

- THE code SHALL satisfy: app.js imports every module without a DOM and exports boot (test: "app.js imports every module without a DOM and exports boot")
- THE code SHALL satisfy: localIso formats local time without a zone (test: "localIso formats local time without a zone")
- THE code SHALL satisfy: routeFromHash falls back to watch (test: "routeFromHash falls back to watch")
- THE code SHALL satisfy: index.html has every element app.js needs, exactly once (test: "index.html has every element app.js needs, exactly once")
- THE code SHALL satisfy: index.html and app.css stay flat and CSP-safe (test: "index.html and app.css stay flat and CSP-safe")
- THE code SHALL satisfy: STEPS cover every asset path once, in load order (test: "STEPS cover every asset path once, in load order")
- THE code SHALL satisfy: largestFace picks the biggest box (test: "largestFace picks the biggest box")
- THE code SHALL satisfy: index.html loads the shared UI kit, favicons and manifest (test: "index.html loads the shared UI kit, favicons and manifest")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S102`.
The last line must be `GATE PASS S102`. On `GATE FAIL S102 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card S102` prints `GATE PASS S102`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### S102: Recompose Sightry Web on the restyled views
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
