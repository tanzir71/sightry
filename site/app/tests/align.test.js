import { test } from 'node:test';
import assert from 'node:assert/strict';
import { similarityTransform, l2normalize } from '../js/align.js';
import { SFACE_REFERENCE } from '../js/contracts.js';

const apply = ([a, b, c, d, e, f], [x, y]) => [a * x + c * y + e, b * x + d * y + f];
const close = (actual, expected, eps = 1e-6) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('similarityTransform of identical points is the identity', () => {
  const t = similarityTransform(SFACE_REFERENCE, SFACE_REFERENCE);
  [1, 0, 0, 1, 0, 0].forEach((v, i) => close(t[i], v));
});

test('similarityTransform undoes scale and translation', () => {
  const src = SFACE_REFERENCE.map(([x, y]) => [x * 2 + 10, y * 2 + 20]);
  const t = similarityTransform(src, SFACE_REFERENCE);
  close(t[0], 0.5); close(t[1], 0); close(t[4], -5); close(t[5], -10);
});

test('similarityTransform undoes a 90 degree rotation', () => {
  const src = SFACE_REFERENCE.map(([x, y]) => [-y + 300, x + 40]);
  const t = similarityTransform(src, SFACE_REFERENCE);
  src.forEach((p, i) => {
    const [x, y] = apply(t, p);
    close(x, SFACE_REFERENCE[i][0], 1e-6); close(y, SFACE_REFERENCE[i][1], 1e-6);
  });
});

test('l2normalize returns a unit vector', () => {
  const v = l2normalize(new Float32Array([3, 4]));
  close(v[0], 0.6); close(v[1], 0.8);
  assert.ok(Array.isArray(v));
});

test('l2normalize leaves a zero vector at zero', () => {
  assert.deepEqual(l2normalize([0, 0, 0]), [0, 0, 0]);
});
