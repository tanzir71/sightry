import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderReport } from '../js/views/report.js';

const report = {
  format: 'sightry-report/v1',
  exportedAt: '2026-11-28T09:00:00',
  people: [{ id: 'p1', name: 'Ada' }, { id: 'p2', name: 'Bo' }],
  sightings: [
    { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.86 },
    { at: '2026-11-28T08:30:00', personId: 'p2', name: 'Bo', score: 0.51 },
    { at: '2026-11-28T08:40:00', personId: 'p1', name: 'Ada', score: 0.8 },
  ],
  dropped: 12,
};

test('renderReport without a report shows the open prompt', () => {
  const html = renderReport({ report: null, error: null });
  assert.match(html, /Open a Sightry report/);
  assert.match(html, /data-action="open-report"/);
  assert.doesNotMatch(html, /class="stats"/);
});

test('renderReport shows totals and per-person bars sorted by count', () => {
  const html = renderReport({ report, error: null });
  assert.match(html, /<h1>3 sightings<\/h1>/);
  assert.match(html, /<dt>Unknown dropped<\/dt><dd>12<\/dd>/);
  assert.match(html, /<dt>Images in file<\/dt><dd>0<\/dd>/);
  assert.match(html, /<span class="bar-name">Ada<\/span><span class="bar-count">2<\/span><progress max="2" value="2"><\/progress>/);
  assert.ok(html.indexOf('bar-name">Ada') < html.indexOf('bar-name">Bo'));
});

test('renderReport shows an escaped error', () => {
  assert.match(renderReport({ report: null, error: 'Bad <file>' }), /role="alert">Bad &lt;file&gt;</);
});
