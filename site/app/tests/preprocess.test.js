import { test } from 'node:test';
import assert from 'node:assert/strict';
import { letterboxScale, toBgrPlanes, toRgbPlanes, scaleDetection } from '../js/preprocess.js';

test('letterboxScale fits a landscape frame by width', () => {
  assert.deepEqual(letterboxScale(1280, 720, 640), { scale: 0.5, width: 640, height: 360 });
});

test('letterboxScale fits a portrait frame by height', () => {
  assert.deepEqual(letterboxScale(480, 960, 640), { scale: 2 / 3, width: 320, height: 640 });
});

const rgba = new Uint8ClampedArray([10, 20, 30, 255, 40, 50, 60, 255]);

test('toBgrPlanes writes blue, green, red planes', () => {
  assert.deepEqual(Array.from(toBgrPlanes(rgba, 2, 1)), [30, 60, 20, 50, 10, 40]);
});

test('toRgbPlanes writes red, green, blue planes', () => {
  assert.deepEqual(Array.from(toRgbPlanes(rgba, 2, 1)), [10, 40, 20, 50, 30, 60]);
});

test('scaleDetection divides box and landmarks and keeps the score', () => {
  const d = { box: { x: 10, y: 20, width: 30, height: 40 }, landmarks: [[2, 4], [6, 8], [1, 1], [2, 2], [3, 3]], score: 0.8 };
  const s = scaleDetection(d, 0.5);
  assert.deepEqual(s.box, { x: 20, y: 40, width: 60, height: 80 });
  assert.deepEqual(s.landmarks[0], [4, 8]);
  assert.equal(s.score, 0.8);
  assert.deepEqual(d.box, { x: 10, y: 20, width: 30, height: 40 });
});
