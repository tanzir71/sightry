import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadRuntime, createRequestCounter } from '../js/runtime.js';
import { ASSETS } from '../js/contracts.js';

function fakeOrt(created) {
  return {
    env: { wasm: {} },
    InferenceSession: { create: async (bytes) => { created.push(bytes); return { bytes }; } },
  };
}

test('loadRuntime imports the runtime, sets wasm bytes and creates both sessions in order', async () => {
  const created = [];
  const fetched = [];
  const progress = [];
  const ort = fakeOrt(created);
  const result = await loadRuntime({
    importOrt: async (path) => { assert.equal(path, ASSETS.runtime); return ort; },
    fetchBytes: async (path) => { fetched.push(path); return `bytes:${path}`; },
    onProgress: (step) => progress.push(step),
  });
  assert.deepEqual(fetched, [ASSETS.wasm, ASSETS.detector, ASSETS.embedder]);
  assert.equal(ort.env.wasm.numThreads, 1);
  assert.equal(ort.env.wasm.wasmBinary, `bytes:${ASSETS.wasm}`);
  assert.deepEqual(created, [`bytes:${ASSETS.detector}`, `bytes:${ASSETS.embedder}`]);
  assert.equal(result.ort, ort);
  assert.deepEqual(result.detector, { bytes: `bytes:${ASSETS.detector}` });
  assert.deepEqual(progress, ['runtime', 'wasm', 'detector', 'embedder']);
});

test('loadRuntime wraps a failed download in ASSET_FAILED', async () => {
  await assert.rejects(
    loadRuntime({ importOrt: async () => fakeOrt([]), fetchBytes: async () => { throw new Error('404'); } }),
    (e) => e.code === 'ASSET_FAILED' && e.message === `Could not load ${ASSETS.wasm}.`,
  );
});

test('request counter counts only resources started after start()', () => {
  let now = 100;
  const entries = [{ startTime: 50 }, { startTime: 150 }, { startTime: 300 }];
  const counter = createRequestCounter({ now: () => now, getEntriesByType: (type) => (type === 'resource' ? entries : []) });
  assert.equal(counter.count(), 0);
  counter.start();
  assert.equal(counter.count(), 2);
  now = 200;
  counter.start();
  assert.equal(counter.count(), 1);
});
