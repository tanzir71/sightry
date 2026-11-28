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
