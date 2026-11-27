import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cosine, bestMatch, createAlertGate } from '../js/match.js';

const close = (actual, expected, eps = 1e-9) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('cosine of parallel vectors is 1 and of orthogonal vectors is 0', () => {
  close(cosine([1, 2], [2, 4]), 1);
  close(cosine([1, 0], [0, 1]), 0);
});

test('cosine with a zero vector is 0', () => {
  assert.equal(cosine([0, 0], [1, 1]), 0);
});

const people = [
  { id: 'a', name: 'Ada', embeddings: [[1, 0, 0], [0.9, 0.1, 0]], createdAt: '2026-01-01' },
  { id: 's', name: 'Sam', embeddings: [[0, 1, 0]], createdAt: '2026-01-02' },
];

test('bestMatch returns the highest scoring person above the threshold', () => {
  const m = bestMatch([0.95, 0.05, 0], people, 0.4);
  assert.equal(m.personId, 'a');
  assert.equal(m.name, 'Ada');
  assert.ok(m.score > 0.99);
});

test('bestMatch returns null when nobody reaches the threshold', () => {
  assert.equal(bestMatch([0, 0, 1], people, 0.4), null);
});

const gateOptions = { windowSize: 3, requiredHits: 2, cooldownMs: 60000 };

test('alert gate fires on the second hit inside three samples', () => {
  const gate = createAlertGate(gateOptions);
  assert.equal(gate.push('a', 0), null);
  assert.equal(gate.push(null, 250), null);
  assert.equal(gate.push('a', 500), 'a');
});

test('alert gate does not fire when hits are more than three samples apart', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0); gate.push(null, 250); gate.push(null, 500);
  assert.equal(gate.push('a', 750), null);
});

test('alert gate suppresses repeats inside the cooldown and fires after it', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0);
  assert.equal(gate.push('a', 250), 'a');
  assert.equal(gate.push('a', 500), null);
  assert.equal(gate.push('a', 59000), null);
  assert.equal(gate.push('a', 60250), 'a');
});

test('alert gate tracks cooldown per person', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0); assert.equal(gate.push('a', 250), 'a');
  gate.push('s', 500); assert.equal(gate.push('s', 750), 's');
});
