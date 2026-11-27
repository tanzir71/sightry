import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderWatch } from '../js/views/watch.js';

const sighting = { at: '2026-11-28T08:24:10', personId: 'p1', name: 'Ada', score: 0.861 };

test('renderWatch shows the empty state, threshold bounds and pause action', () => {
  const html = renderWatch({ sightings: [], threshold: 0.4, notify: false, dropped: 0, running: true });
  assert.match(html, /Nobody recognized yet\./);
  assert.match(html, /<input id="threshold" type="range" min="0.30" max="0.60" step="0.01" value="0.40">/);
  assert.match(html, /data-action="pause">Pause</);
  assert.doesNotMatch(html, /checked/);
});

test('renderWatch lists sightings with score and time', () => {
  const html = renderWatch({ sightings: [sighting], threshold: 0.45, notify: true, dropped: 7, running: false });
  assert.match(html, /<span class="sighting-name">Ada<\/span><span class="sighting-meta">0.86<\/span><time class="sighting-time" datetime="2026-11-28T08:24:10">08:24<\/time>/);
  assert.match(html, /<b id="dropped-count">7<\/b>/);
  assert.match(html, /data-action="notify" checked/);
  assert.match(html, /data-action="resume">Resume</);
});

test('renderWatch shows at most 20 sightings', () => {
  const many = Array.from({ length: 25 }, () => sighting);
  const html = renderWatch({ sightings: many, threshold: 0.4, notify: false, dropped: 0, running: true });
  assert.equal((html.match(/class="sighting"/g) || []).length, 20);
});
