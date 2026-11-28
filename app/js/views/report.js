// Read-only viewer for an exported session report.
import { escapeHtml } from './shell.js';

function byPerson(report) {
  const counts = new Map();
  for (const s of report.sightings) counts.set(s.name, (counts.get(s.name) || 0) + 1);
  return [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}

export function renderReport({ report, error }) {
  const head = '<div class="report-head"><div><p class="eyebrow">Session report · read-only</p>'
    + `<h1>${report ? `${report.sightings.length} sightings` : 'Open a Sightry report'}</h1>`
    + (report ? `<p class="fine">Exported ${escapeHtml(report.exportedAt)}</p>` : '')
    + '</div><button type="button" class="btn btn-secondary" data-action="open-report">Open a report file</button></div>';
  const err = error ? `<p class="error" role="alert">${escapeHtml(error)}</p>` : '';
  if (!report) {
    return `<div class="report-inner">${head}${err}<p class="empty">Exports contain names, times and scores. Never faces or frames. Opening one here does not upload it anywhere.</p></div>`;
  }
  const rows = byPerson(report);
  const max = rows.length ? rows[0][1] : 1;
  const stats = '<dl class="stats">'
    + `<div><dt>Sightings</dt><dd>${report.sightings.length}</dd></div>`
    + `<div><dt>People</dt><dd>${report.people.length}</dd></div>`
    + `<div><dt>Unknown dropped</dt><dd>${report.dropped}</dd></div>`
    + '<div><dt>Images in file</dt><dd>0</dd></div></dl>';
  const list = `<ul class="sightings">${report.sightings.map((s) => `<li class="sighting"><span class="avatar" aria-hidden="true">${escapeHtml(s.name.slice(0, 1).toUpperCase())}</span><span class="sighting-name">${escapeHtml(s.name)}</span><span class="sighting-meta">${s.score.toFixed(2)}</span><time class="sighting-time" datetime="${escapeHtml(s.at)}">${escapeHtml(s.at.slice(11, 16))}</time></li>`).join('')}</ul>`;
  const bars = `<ul class="bars">${rows.map(([name, count]) => `<li class="bar"><span class="bar-name">${escapeHtml(name)}</span><span class="bar-count">${count}</span><progress max="${max}" value="${count}"></progress></li>`).join('')}</ul>`;
  return `<div class="report-inner">${head}${err}${stats}<div class="report-grid"><section class="report-card"><h2>Sightings</h2>${list}</section><section class="report-card"><h2>By person</h2>${bars}</section></div></div>`;
}
