// Top bar and first-run screen.
import { ROUTES } from '../contracts.js';

const ROUTE_LABELS = { watch: 'Watch', people: 'People', report: 'Report' };
const STEP_LABELS = { waiting: 'Queued', loading: 'Loading', done: 'Ready' };

export function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function renderTopbar({ route, requests, watching }) {
  const tabs = ROUTES.map((r) => `<button type="button" class="tab${r === route ? ' is-active' : ''}" data-action="route" data-route="${r}">${ROUTE_LABELS[r]}</button>`).join('');
  const keepOpen = watching ? '<span class="chip chip-warn">Keep this tab open</span>' : '';
  return `<a class="brand" href="../" aria-label="Sightry home"><span class="mark" aria-hidden="true"></span><b>Sightry</b></a>`
    + `<nav class="tabs" aria-label="Sections">${tabs}</nav>`
    + `<div class="status">${keepOpen}<span class="chip chip-known" id="network-pill">${requests} requests since models loaded</span></div>`;
}

export function renderFirstRun({ steps, error, ready }) {
  const items = steps.map((s) => `<li class="asset is-${s.state}"><span class="asset-name">${escapeHtml(s.label)}</span><span class="asset-detail">${escapeHtml(s.detail)}</span><span class="asset-state">${STEP_LABELS[s.state]}</span></li>`).join('');
  const disabled = ready ? '' : ' disabled';
  return '<div class="firstrun-inner">'
    + '<span class="mark mark-lg" aria-hidden="true"></span>'
    + '<p class="eyebrow">Sightry Web</p>'
    + '<h1>Everything happens in this tab.</h1>'
    + '<p class="lead">Sightry downloads two small face models from this site, once. After that, recognition runs on your device and the page makes no network requests.</p>'
    + `<ul class="assets">${items}</ul>`
    + '<ul class="promises"><li>Camera frames stay in memory and are never saved.</li><li>People you enroll are stored in this browser only.</li><li>Unknown faces are dropped the moment they are compared.</li></ul>'
    + (error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '')
    + `<div class="actions"><button type="button" class="btn btn-primary" data-action="start-camera"${disabled}>Allow camera and continue</button><button type="button" class="btn btn-secondary" data-action="use-video-file"${disabled}>Use a video file instead</button></div>`
    + '<p class="fine">Already running Sightry on this computer? Your local dashboard is at http://127.0.0.1:8420.</p>'
    + '</div>';
}
