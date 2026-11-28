import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderAlert, renderCounters, renderPauseButton, renderSheet, renderWatch, shortTime } from '../js/views/watch.js';

const sam = { at: '2026-11-27T12:00:00', personId: 's', name: 'Sam', score: 0.881, camera: 'Webcam' };
const ada = { at: '2026-11-27T11:02:00', personId: 'a', name: 'Ada', score: 0.84 };

test('shortTime says now within a minute, otherwise HH:MM', () => {
  assert.equal(shortTime(sam.at, '2026-11-27T12:00:30'), 'now');
  assert.equal(shortTime(ada.at, '2026-11-27T12:00:30'), '11:02');
});

test('renderWatch lists sightings with camera, score and time', () => {
  const html = renderWatch({ sightings: [sam, ada], threshold: 0.45, notify: true, now: '2026-11-27T12:00:10' });
  assert.match(html, /<span class="event-name">Sam<\/span><span class="event-meta">Webcam · 0.88<\/span><\/span><time class="event-time" datetime="2026-11-27T12:00:00">now<\/time>/);
  assert.match(html, /<span class="event-meta">Webcam · 0.84<\/span>/);
  assert.match(html, /class="toggle" data-action="notify" checked/);
  assert.match(html, /<input id="threshold" class="slider" type="range" min="0.30" max="0.60" step="0.01" value="0.45">/);
  assert.match(html, /data-action="export">Export session \(.json\)<svg/);
});

test('renderWatch shows the empty state and at most 20 rows', () => {
  assert.match(renderWatch({ sightings: [], threshold: 0.4, notify: false, now: 'x' }), /Nobody recognized yet\./);
  const many = Array.from({ length: 25 }, () => ada);
  assert.equal((renderWatch({ sightings: many, threshold: 0.4, notify: false, now: 'x' }).match(/class="event-row"/g) || []).length, 20);
});

test('renderCounters always reports zero saved to disk', () => {
  assert.equal(renderCounters({ seen: 3, dropped: 41 }), '<span>Seen&nbsp;&nbsp;3</span><span>Dropped&nbsp;&nbsp;41</span><span>Saved to disk&nbsp;&nbsp;0</span>');
});

test('renderAlert and renderSheet show the latest sighting with its gate evidence', () => {
  assert.equal(renderAlert(null, 0), '');
  const alert = renderAlert(sam, 0);
  assert.match(alert, /<p class="alert-title">Sam is here<\/p><p class="alert-meta">0.88 · 2 of 3 samples · now<\/p>/);
  assert.match(alert, /data-action="dismiss-alert"/);
  const sheet = renderSheet({ sighting: sam, index: 0, running: false });
  assert.match(sheet, /Keep the screen on while watching/);
  assert.match(sheet, /data-action="resume">Resume<svg/);
  assert.match(sheet, /data-route="people">People</);
});

test('renderPauseButton toggles between Pause and Resume', () => {
  assert.match(renderPauseButton(true), /data-action="pause">Pause<svg/);
  assert.match(renderPauseButton(false), /data-action="resume">Resume<svg/);
});
