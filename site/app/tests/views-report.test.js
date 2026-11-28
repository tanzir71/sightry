import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderReport, reportTitle } from '../js/views/report.js';

const report = {
  format: 'sightry-report/v1',
  exportedAt: '2026-11-27T19:00:00',
  people: [{ id: 'p1', name: 'Ada' }, { id: 'p2', name: 'Bo' }],
  sightings: [
    { at: '2026-11-27T08:24:10', personId: 'p1', name: 'Ada', score: 0.86, camera: 'Front door' },
    { at: '2026-11-27T18:42:00', personId: 'p2', name: 'Bo', score: 0.51, camera: 'Hallway' },
    { at: '2026-11-27T12:40:00', personId: 'p1', name: 'Ada', score: 0.8 },
  ],
  dropped: 12,
};

test('reportTitle names the cameras and the export day', () => {
  assert.equal(reportTitle(report), 'Front door, Hallway and webcam, 27 November');
  assert.equal(reportTitle({ ...report, sightings: [] }), 'Webcam, 27 November');
});

test('renderReport without a report shows the open prompt', () => {
  const html = renderReport({ report: null, error: null });
  assert.match(html, /<h1 class="t-h1">Open a Sightry report<\/h1>/);
  assert.match(html, /data-action="open-report">Open a report file<svg/);
  assert.doesNotMatch(html, /class="stats"/);
});

test('renderReport shows stats, newest sightings first and bars sorted by count', () => {
  const html = renderReport({ report, error: null, fileName: 'sightry-export-2026-11-27.json' });
  assert.match(html, /sightry-export-2026-11-27.json · opened from a file on this computer/);
  assert.match(html, /<span class="stat-value">3<\/span><span class="stat-label">Sightings<\/span>/);
  assert.match(html, /<span class="stat-value">3<\/span><span class="stat-label">Cameras<\/span>/);
  assert.match(html, /<span class="stat-value">0<\/span><span class="stat-label">Images in file<\/span>/);
  assert.ok(html.indexOf('datetime="2026-11-27T18:42:00"') < html.indexOf('datetime="2026-11-27T08:24:10"'));
  assert.match(html, /<span class="t-label-m">Ada<\/span><span class="t-mono-m c-secondary">2<\/span><\/span><progress class="bar bar-8" max="2" value="2">/);
  assert.ok(html.indexOf('t-label-m">Ada') < html.indexOf('t-label-m">Bo'));
});

test('renderReport shows an escaped error', () => {
  assert.match(renderReport({ report: null, error: 'Bad <file>' }), /role="alert">Bad &lt;file&gt;</);
});
