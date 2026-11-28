// Read-only viewer for an exported session report (Figma "Web · 4 Report viewer").
import { escapeHtml, icon, initial } from './shell.js';

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

export function reportTitle(report) {
  const cameras = [...new Set(report.sightings.map((s) => s.camera || 'Webcam'))];
  const names = cameras.length === 0 ? 'Webcam' : cameras.length === 1 ? cameras[0] : `${cameras.slice(0, -1).join(', ')} and ${cameras[cameras.length - 1].toLowerCase()}`;
  const day = String(report.exportedAt).slice(0, 10).split('-');
  const date = day.length === 3 ? `${Number(day[2])} ${MONTHS[Number(day[1]) - 1]}` : '';
  return date ? `${names}, ${date}` : names;
}

function byPerson(report) {
  const counts = new Map();
  for (const s of report.sightings) counts.set(s.name, (counts.get(s.name) || 0) + 1);
  return [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}

export function renderReport({ report, error, fileName }) {
  const err = error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '';
  if (!report) {
    return '<div class="report-inner"><div class="report-head"><div class="report-title"><p class="t-caps c-known">Session report · read-only</p><h1 class="t-h1">Open a Sightry report</h1>'
      + '<p class="t-mono-s c-tertiary">Exports contain names, cameras, times and scores. Never faces or frames.</p></div>'
      + `<button type="button" class="btn btn-secondary" data-action="open-report">Open a report file${icon('upload')}</button></div>${err}</div>`;
  }
  const rows = byPerson(report);
  const max = rows.length ? rows[0][1] : 1;
  const cameras = new Set(report.sightings.map((s) => s.camera || 'Webcam')).size;
  const stat = (value, label) => `<div class="stat-card"><div class="stat"><span class="stat-value">${value}</span><span class="stat-label">${label}</span></div></div>`;
  const newest = [...report.sightings].sort((a, b) => b.at.localeCompare(a.at));
  return '<div class="report-inner">'
    + '<div class="report-head"><div class="report-title"><p class="t-caps c-known">Session report · read-only</p>'
    + `<h1 class="t-h1">${escapeHtml(reportTitle(report))}</h1>`
    + `<p class="t-mono-s c-tertiary">${escapeHtml(fileName || 'sightry-session.json')} · opened from a file on this computer</p></div>`
    + '<span class="chip">No images inside</span></div>'
    + err
    + `<div class="stats">${stat(report.sightings.length, 'Sightings')}${stat(report.people.length, 'People')}${stat(cameras, 'Cameras')}${stat(0, 'Images in file')}</div>`
    + '<div class="report-grid">'
    + `<section class="report-card report-sightings"><h2 class="t-caps c-tertiary">Sightings</h2><ul>${newest.map((s) => `<li class="event-row"><span class="avatar">${initial(s.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(s.name)}</span><span class="event-meta">${escapeHtml(s.camera || 'Webcam')} · ${s.score.toFixed(2)}</span></span><time class="event-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul></section>`
    + `<section class="report-card report-people"><h2 class="t-caps c-tertiary">By person</h2><ul class="bars">${rows.map(([name, count]) => `<li><span class="bar-row"><span class="t-label-m">${escapeHtml(name)}</span><span class="t-mono-m c-secondary">${count}</span></span><progress class="bar bar-8" max="${max}" value="${count}"></progress></li>`).join('')}</ul>`
    + '<p class="t-body-s c-tertiary">Exports contain names, cameras, times and scores. Never faces or frames. Opening one here does not upload it anywhere.</p></section>'
    + '</div></div>';
}
