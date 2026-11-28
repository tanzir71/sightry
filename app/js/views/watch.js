// Watch panel: sightings this session, dropped counter, threshold and notifications.
import { MATCH } from '../contracts.js';
import { escapeHtml } from './shell.js';

export function renderWatch({ sightings, threshold, notify, dropped, running }) {
  const list = sightings.length === 0
    ? '<p class="empty">Nobody recognized yet.</p>'
    : `<ul class="sightings">${sightings.slice(0, 20).map((s) => `<li class="sighting"><span class="avatar" aria-hidden="true">${escapeHtml(s.name.slice(0, 1).toUpperCase())}</span><span class="sighting-name">${escapeHtml(s.name)}</span><span class="sighting-meta">${s.score.toFixed(2)}</span><time class="sighting-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul>`;
  const toggle = running
    ? '<button type="button" class="btn btn-secondary" data-action="pause">Pause</button>'
    : '<button type="button" class="btn btn-secondary" data-action="resume">Resume</button>';
  return '<h2>Seen this session</h2>'
    + list
    + `<p class="counter">Unknown faces dropped: <b id="dropped-count">${dropped}</b></p>`
    + `<div class="setting"><label for="threshold">Match threshold</label><output id="threshold-value">${threshold.toFixed(2)}</output></div>`
    + `<input id="threshold" type="range" min="${MATCH.minThreshold.toFixed(2)}" max="${MATCH.maxThreshold.toFixed(2)}" step="0.01" value="${threshold.toFixed(2)}">`
    + '<div class="setting-scale"><span>More alerts</span><span>Fewer false matches</span></div>'
    + `<label class="toggle"><input type="checkbox" data-action="notify"${notify ? ' checked' : ''}> Browser notifications</label>`
    + '<p class="fine">Only while this tab is open. For phone alerts, install the local app.</p>'
    + `<div class="actions">${toggle}<button type="button" class="btn btn-secondary" data-action="export">Export session</button></div>`;
}
