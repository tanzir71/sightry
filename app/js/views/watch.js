// Watch: side panel, stage counters, the stage alert card and the mobile sheet (Figma "Web · 3 Watch", "Web · 5 Mobile watch").
import { MATCH } from '../contracts.js';
import { escapeHtml, icon, initial, snapshot } from './shell.js';

// "now" within a minute of nowIso, otherwise HH:MM from the local ISO timestamp.
export function shortTime(at, nowIso) {
  const age = (Date.parse(nowIso) - Date.parse(at)) / 1000;
  return age >= 0 && age < 60 ? 'now' : String(at).slice(11, 16);
}

export function renderWatch({ sightings, threshold, notify, now }) {
  const rows = sightings.length === 0
    ? '<p class="t-body-s c-tertiary empty">Nobody recognized yet.</p>'
    : `<ul class="sightings">${sightings.slice(0, 20).map((s) => `<li class="event-row"><span class="avatar">${initial(s.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(s.name)}</span><span class="event-meta">${escapeHtml(s.camera || 'Webcam')} · ${s.score.toFixed(2)}</span></span><time class="event-time" datetime="${escapeHtml(s.at)}">${escapeHtml(shortTime(s.at, now))}</time></li>`).join('')}</ul>`;
  return '<p class="t-caps c-tertiary">Seen today</p>'
    + rows
    + '<hr class="divider">'
    + '<p class="t-caps c-tertiary">Alerts</p>'
    + `<label class="setting-row"><span class="t-label-m">Browser notifications</span><input type="checkbox" class="toggle" data-action="notify"${notify ? ' checked' : ''}></label>`
    + '<p class="t-body-s c-tertiary">Only while this tab is open. For phone alerts when you are away, install the local app.</p>'
    + '<hr class="divider">'
    + `<div class="threshold"><div class="setting-row"><label class="t-label-m" for="threshold">Match threshold</label><output class="t-mono-m c-known" id="threshold-value">${threshold.toFixed(2)}</output></div>`
    + `<input id="threshold" class="slider" type="range" min="${MATCH.minThreshold.toFixed(2)}" max="${MATCH.maxThreshold.toFixed(2)}" step="0.01" value="${threshold.toFixed(2)}">`
    + '<div class="setting-scale"><span>More alerts</span><span>Fewer false matches</span></div></div>'
    + '<div class="panel-spacer"></div>'
    + `<button type="button" class="btn btn-s btn-secondary panel-export" data-action="export">Export session (.json)${icon('download')}</button>`;
}

export function renderCounters({ seen, dropped }) {
  return `<span>Seen&nbsp;&nbsp;${seen}</span><span>Dropped&nbsp;&nbsp;${dropped}</span><span>Saved to disk&nbsp;&nbsp;0</span>`;
}

export function renderAlert(sighting, index) {
  if (!sighting) return '';
  return `<div class="alert-card">${snapshot(index, 'size-48')}<div class="alert-body"><p class="alert-title">${escapeHtml(sighting.name)} is here</p><p class="alert-meta">${sighting.score.toFixed(2)} · ${MATCH.requiredHits} of ${MATCH.windowSize} samples · now</p></div><button type="button" class="icon-button" data-action="dismiss-alert" aria-label="Dismiss">${icon('x')}</button></div>`;
}

export function renderSheet({ sighting, index, running }) {
  const toggle = running
    ? `<button type="button" class="btn btn-secondary" data-action="pause">Pause${icon('pause')}</button>`
    : `<button type="button" class="btn btn-secondary" data-action="resume">Resume${icon('webcam')}</button>`;
  return (sighting ? renderAlert(sighting, index) : '<p class="t-body-s c-tertiary">Recognized people appear here.</p>')
    + '<span class="chip chip-warn">Keep the screen on while watching</span>'
    + `<div class="sheet-actions">${toggle}<button type="button" class="btn btn-secondary" data-action="route" data-route="people">People</button></div>`;
}

export function renderPauseButton(running) {
  return running
    ? `<button type="button" class="btn btn-s btn-secondary" data-action="pause">Pause${icon('pause')}</button>`
    : `<button type="button" class="btn btn-s btn-secondary" data-action="resume">Resume${icon('webcam')}</button>`;
}
