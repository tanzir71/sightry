import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildReport, parseReport } from '../js/report.js';
import { REPORT_FORMAT } from '../js/contracts.js';

const people = [{ id: 'a', name: 'Ada', embeddings: [[0.1, 0.2]], createdAt: '2026-11-28' }];
const sightings = [{ at: '2026-11-28T08:24:00Z', personId: 'a', name: 'Ada', score: 0.8634 }];

test('buildReport writes the format, rounds scores and strips embeddings', () => {
  const r = buildReport({ people, sightings, dropped: 41, now: '2026-11-28T09:00:00Z' });
  assert.deepEqual(r, {
    format: REPORT_FORMAT,
    exportedAt: '2026-11-28T09:00:00Z',
    people: [{ id: 'a', name: 'Ada' }],
    sightings: [{ at: '2026-11-28T08:24:00Z', personId: 'a', name: 'Ada', score: 0.86, camera: 'Webcam' }],
    dropped: 41,
  });
  assert.equal(JSON.stringify(r).includes('embeddings'), false);
});

test('parseReport round-trips a built report', () => {
  const r = buildReport({ people, sightings, dropped: 3, now: 'x' });
  assert.deepEqual(parseReport(JSON.stringify(r)), r);
});

test('parseReport rejects text that is not JSON', () => {
  assert.throws(() => parseReport('not json'), (e) => e.code === 'BAD_REPORT' && e.message === 'This file is not JSON.');
});

test('parseReport rejects JSON with another format', () => {
  assert.throws(() => parseReport('{"format":"other"}'), (e) => e.message === 'This is not a Sightry report.');
});

test('parseReport rejects a malformed sighting', () => {
  const bad = JSON.stringify({ format: REPORT_FORMAT, exportedAt: 'x', people: [], sightings: [{ at: 1 }], dropped: 0 });
  assert.throws(() => parseReport(bad), (e) => e.message === 'This report has a malformed sighting.');
});

test('buildReport keeps the camera and parseReport rejects a non-string camera', () => {
  const r = buildReport({ people, sightings: [{ ...sightings[0], camera: 'Video file' }], dropped: 0, now: 'x' });
  assert.equal(r.sightings[0].camera, 'Video file');
  const bad = JSON.stringify({ ...r, sightings: [{ ...r.sightings[0], camera: 3 }] });
  assert.throws(() => parseReport(bad), (e) => e.code === 'BAD_REPORT');
});
