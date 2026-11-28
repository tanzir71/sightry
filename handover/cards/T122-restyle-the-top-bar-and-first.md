# T122: Restyle the top bar and first-run views

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T122 (build), phase 8 |
| Depends on | T121 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R25 |

**Create:** none

**Modify:** `site/app/js/views/shell.js`, `site/app/tests/views-shell.test.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T122`):

1. `node --test --test-reporter=tap site/app/tests/views-shell.test.js` -> exit 0, output contains `# pass 6`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`views/shell.js` renders the Figma top bar (logo, tabs, keep-open chip, network pill) and first-run screen (asset rows with progress, promises, preload strip) and exports the shared `icon`, `snapshot` and `initial` helpers; `views-shell.test.js` passes.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. `PRELOAD` lists every image the app shows later; the first-run screen loads them up front so the network pill reads 0 requests after the models load. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ROUTES = Object.freeze(['watch', 'people', 'report']);
```

## Current state

`site/app/js/views/shell.js` is the v0.2 view (escapeHtml, renderTopbar, renderFirstRun). This card replaces the whole file and its test with the content below; the other views import `escapeHtml`, `icon` and `snapshot` from it in the next cards.

## Steps

1. Replace the whole content of `site/app/js/views/shell.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
// Shared view helpers, the top bar and the first-run screen (Figma "Web · 1 First run" and app bars).
import { ROUTES } from '../contracts.js';

export const ASSET_BASE = '../assets';
const ROUTE_LABELS = { watch: 'Watch', people: 'People', report: 'Report' };
const POSES = ['pose-1', 'pose-2', 'pose-3'];

export function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function icon(name, extra = '') {
  return `<svg class="icon${extra ? ` ${extra}` : ''}" aria-hidden="true"><use href="${ASSET_BASE}/icons.svg#${name}"></use></svg>`;
}

// A person tile: flat background plus a pixel-mosaic portrait. index picks the pose; dissolved for rejected or forgotten.
export function snapshot(index, sizeClass, dissolved = false) {
  const pose = dissolved ? 'pose-dissolved' : POSES[Math.abs(index) % POSES.length];
  const alt = Math.abs(index) % POSES.length === 2 && !dissolved ? ' snapshot-alt' : '';
  return `<span class="snapshot${alt} ${sizeClass}"><img src="${ASSET_BASE}/portraits/${pose}.svg" alt=""></span>`;
}

export function initial(name) {
  return escapeHtml(String(name).trim().slice(0, 1).toUpperCase() || '?');
}

export function renderTopbar({ route, requests, watching, canOpenReport = false }) {
  const tabs = ROUTES.map((r) => `<button type="button" class="tab${r === route ? ' is-active' : ''}" data-action="route" data-route="${r}">${ROUTE_LABELS[r]}</button>`).join('');
  const title = watching ? 'Watching' : ROUTE_LABELS[route];
  let status;
  if (route === 'report' && canOpenReport) {
    status = `<button type="button" class="btn btn-s btn-secondary" data-action="open-report">Open another export${icon('upload')}</button>`;
  } else {
    const keepOpen = watching ? '<span class="chip chip-warn topbar-keep">Keep this tab open</span>' : '';
    status = `${keepOpen}<span class="pill" id="network-pill">${icon('shield')}<span class="pill-long">${requests} requests since models loaded</span><span class="pill-short">${requests} requests</span></span>`;
  }
  return `<a class="brand" href="../" aria-label="Sightry home"><img class="brand-logo" src="${ASSET_BASE}/logo.svg" width="108" height="32" alt="Sightry"><img class="brand-mark" src="${ASSET_BASE}/logo-mark.svg" width="32" height="32" alt="Sightry"></a>`
    + `<span class="topbar-title">${title}</span>`
    + `<nav class="tabs" aria-label="Sections">${tabs}</nav>`
    + `<div class="status">${status}</div>`;
}

function stepState(step) {
  if (step.state === 'done') return '<span class="chip chip-known">Ready</span>';
  if (step.state === 'loading') return `<span class="t-mono-s c-primary">${Math.round(step.percent || 0)}%</span>`;
  return '<span class="t-mono-s c-tertiary">Queued</span>';
}

// Everything the later screens show is fetched while the models load, so the request counter stays at 0 afterwards.
export const PRELOAD = Object.freeze(['logo.svg', 'logo-mark.svg', 'portraits/pose-1.svg', 'portraits/pose-2.svg', 'portraits/pose-3.svg', 'portraits/pose-dissolved.svg']);

function preloadStrip() {
  return `<div class="preload" aria-hidden="true">${PRELOAD.map((path) => `<img src="${ASSET_BASE}/${path}" alt="">`).join('')}</div>`;
}

export function renderFirstRun({ steps, error, ready }) {
  const rows = steps.map((s) => {
    const value = s.state === 'done' ? 100 : Math.round(s.percent || 0);
    return `<li class="asset is-${s.state}"><div class="asset-top"><span class="t-label-m">${escapeHtml(s.label)}</span><span class="t-mono-s c-tertiary asset-detail">${escapeHtml(s.detail)}</span>${stepState(s)}</div><progress class="bar" max="100" value="${value}"></progress></li>`;
  }).join('');
  const disabled = ready ? '' : ' disabled';
  return '<div class="firstrun-inner">'
    + `<img class="firstrun-mark" src="${ASSET_BASE}/logo-mark.svg" width="32" height="32" alt="">`
    + '<div class="firstrun-head"><p class="t-caps c-known">Sightry Web</p>'
    + '<h1 class="t-h1">Everything happens in this tab.</h1>'
    + '<p class="t-body-l c-secondary">Sightry downloads two small face models from this site, once. After that, recognition runs on your device and the page makes no network requests.</p></div>'
    + `<ul class="assets">${rows}</ul>`
    + `<ul class="promises">${['Camera frames stay in memory and are never saved.', 'People you enroll are stored in this browser only.', 'Unknown faces are dropped the moment they are compared.'].map((t) => `<li>${icon('check', 'icon-18 c-known')}<span>${t}</span></li>`).join('')}</ul>`
    + (error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '')
    + `<div class="actions"><button type="button" class="btn btn-primary" data-action="start-camera"${disabled}>Allow camera and continue${icon('arrow-right')}</button><button type="button" class="btn btn-secondary" data-action="use-video-file"${disabled}>Use a video file instead${icon('image')}</button></div>`
    + '<p class="t-body-s c-tertiary">Already running Sightry on this computer? Your local dashboard is at http://127.0.0.1:8420.</p>'
    + preloadStrip()
    + '</div>';
}
```

2. Replace the whole content of `site/app/tests/views-shell.test.js` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PRELOAD, escapeHtml, icon, initial, renderFirstRun, renderTopbar, snapshot } from '../js/views/shell.js';

test('escapeHtml escapes the five HTML characters', () => {
  assert.equal(escapeHtml(`<a href="x">'&'</a>`), '&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;');
});

test('icon and snapshot point at the shared UI kit', () => {
  assert.equal(icon('x', 'icon-18'), '<svg class="icon icon-18" aria-hidden="true"><use href="../assets/icons.svg#x"></use></svg>');
  assert.match(snapshot(0, 'size-48'), /^<span class="snapshot size-48"><img src="..\/assets\/portraits\/pose-1.svg" alt=""><\/span>$/);
  assert.match(snapshot(2, 'size-48'), /class="snapshot snapshot-alt size-48".*pose-3.svg/);
  assert.match(snapshot(1, 'size-88', true), /pose-dissolved.svg/);
  assert.equal(initial(' ada'), 'A');
});

test('renderTopbar marks the active tab and shows the request pill', () => {
  const html = renderTopbar({ route: 'people', requests: 0, watching: false });
  assert.match(html, /class="tab is-active" data-action="route" data-route="people">People</);
  assert.match(html, /<span class="pill-long">0 requests since models loaded<\/span><span class="pill-short">0 requests<\/span>/);
  assert.doesNotMatch(html, /Keep this tab open/);
  assert.match(html, /<span class="topbar-title">People<\/span>/);
});

test('renderTopbar shows the keep-open chip while watching and the open button on a loaded report', () => {
  const watching = renderTopbar({ route: 'watch', requests: 2, watching: true });
  assert.match(watching, /chip chip-warn topbar-keep">Keep this tab open/);
  assert.match(watching, /<span class="topbar-title">Watching<\/span>/);
  const report = renderTopbar({ route: 'report', requests: 0, watching: false, canOpenReport: true });
  assert.match(report, /data-action="open-report">Open another export<svg/);
  assert.doesNotMatch(report, /network-pill/);
});

test('renderFirstRun shows Ready, a percentage or Queued per asset and a progress bar', () => {
  const steps = [
    { id: 'runtime', label: 'Runtime', detail: 'a', state: 'done', percent: 100 },
    { id: 'detector', label: 'Face detector', detail: 'b', state: 'loading', percent: 63.6 },
    { id: 'embedder', label: 'Face embedder', detail: 'c', state: 'waiting', percent: 0 },
  ];
  const html = renderFirstRun({ steps, error: null, ready: false });
  assert.match(html, /<span class="chip chip-known">Ready<\/span><\/div><progress class="bar" max="100" value="100">/);
  assert.match(html, /<span class="t-mono-s c-primary">64%<\/span><\/div><progress class="bar" max="100" value="64">/);
  assert.match(html, /<span class="t-mono-s c-tertiary">Queued<\/span><\/div><progress class="bar" max="100" value="0">/);
  assert.match(html, /data-action="start-camera" disabled>Allow camera and continue/);
  assert.equal((html.match(/<img src="..\/assets\//g) || []).length, PRELOAD.length);
});

test('renderFirstRun enables the buttons when ready and shows an escaped error', () => {
  const html = renderFirstRun({ steps: [], error: 'Could not load <x>.', ready: true });
  assert.doesNotMatch(html, /disabled/);
  assert.match(html, /role="alert">Could not load &lt;x&gt;\.</);
});
```

## Acceptance criteria

- THE code SHALL satisfy: escapeHtml escapes the five HTML characters (test: "escapeHtml escapes the five HTML characters")
- THE code SHALL satisfy: icon and snapshot point at the shared UI kit (test: "icon and snapshot point at the shared UI kit")
- THE code SHALL satisfy: renderTopbar marks the active tab and shows the request pill (test: "renderTopbar marks the active tab and shows the request pill")
- THE code SHALL satisfy: renderTopbar shows the keep-open chip while watching and the open button on a loaded report (test: "renderTopbar shows the keep-open chip while watching and the open button on a loaded report")
- THE code SHALL satisfy: renderFirstRun shows Ready, a percentage or Queued per asset and a progress bar (test: "renderFirstRun shows Ready, a percentage or Queued per asset and a progress bar")
- THE code SHALL satisfy: renderFirstRun enables the buttons when ready and shows an escaped error (test: "renderFirstRun enables the buttons when ready and shows an escaped error")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T122`.
The last line must be `GATE PASS T122`. On `GATE FAIL T122 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T122` prints `GATE PASS T122`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T122: Restyle the top bar and first-run views
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
