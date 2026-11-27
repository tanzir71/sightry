import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderFirstRun, renderTopbar } from '../js/views/shell.js';
import { renderPeople } from '../js/views/people.js';
import { renderWatch } from '../js/views/watch.js';
import { renderReport } from '../js/views/report.js';

const sighting = { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.86 };
const outputs = [
  renderTopbar({ route: 'watch', requests: 0, watching: true }),
  renderFirstRun({ steps: [{ id: 'a', label: 'A', detail: 'b', state: 'loading' }], error: 'x', ready: false }),
  renderPeople({ people: [{ id: 'p1', name: 'Ada', embeddings: [[1]], createdAt: 't' }], draft: { name: '', personId: null, shots: 1 }, message: 'm' }),
  renderWatch({ sightings: [sighting], threshold: 0.4, notify: true, dropped: 1, running: true }),
  renderReport({ report: { format: 'sightry-report/v1', exportedAt: 't', people: [], sightings: [sighting], dropped: 0 }, error: null }),
];

test('no view emits inline styles, scripts or italic elements', () => {
  for (const html of outputs) {
    assert.doesNotMatch(html, /style=|<script|<i>|<i |<em>/);
  }
});
