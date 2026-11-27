// Real-model smoke test: needs `python scripts/fetch_web_assets.py` to have run.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { loadRuntime } from '../js/runtime.js';
import { createPipeline } from '../js/pipeline.js';
import { EMBEDDER } from '../js/contracts.js';

const appUrl = new URL('../', import.meta.url);

test('real runtime loads both models and analyzes a blank frame', async () => {
  const runtime = await loadRuntime({
    importOrt: (path) => import(new URL(path, appUrl).href),
    fetchBytes: async (path) => new Uint8Array(await readFile(new URL(path, appUrl))),
  });
  const pipeline = createPipeline(runtime);
  const faces = await pipeline.analyze({ rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 1 }, async () => new Uint8ClampedArray(112 * 112 * 4));
  assert.deepEqual(faces, []);
  const t = new runtime.ort.Tensor('float32', new Float32Array(3 * 112 * 112).fill(128), [1, 3, 112, 112]);
  const out = await runtime.embedder.run({ [EMBEDDER.inputName]: t });
  assert.deepEqual(out[EMBEDDER.outputName].dims, [1, EMBEDDER.dims]);
});
