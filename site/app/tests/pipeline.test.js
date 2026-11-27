import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createPipeline } from '../js/pipeline.js';
import { DETECTOR } from '../js/contracts.js';

class FakeTensor { constructor(type, data, dims) { this.type = type; this.data = data; this.dims = dims; } }

function detectorWithOneFace() {
  const outputs = {};
  for (const s of DETECTOR.strides) {
    const n = (DETECTOR.size / s) ** 2;
    outputs[`cls_${s}`] = { data: new Float32Array(n) };
    outputs[`obj_${s}`] = { data: new Float32Array(n) };
    outputs[`bbox_${s}`] = { data: new Float32Array(n * 4) };
    outputs[`kps_${s}`] = { data: new Float32Array(n * 10) };
  }
  const i = 2 * 20 + 3;
  outputs.cls_32.data[i] = 1; outputs.obj_32.data[i] = 1;
  outputs.kps_32.data.set([0, 0, 1, 0, 0.5, 0.5, 0, 1, 1, 1], i * 10);
  const calls = [];
  return { calls, run: async (feeds) => { calls.push(feeds); return outputs; } };
}

test('analyze runs detector then embedder and returns scaled detections with unit embeddings', async () => {
  const detector = detectorWithOneFace();
  const embedderCalls = [];
  const embedder = { run: async (feeds) => { embedderCalls.push(feeds); return { fc1: { data: new Float32Array([3, 4]) } }; } };
  const transforms = [];
  const pipeline = createPipeline({ ort: { Tensor: FakeTensor }, detector, embedder });
  const frame = { rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 0.5 };
  const faces = await pipeline.analyze(frame, async (t) => { transforms.push(t); return new Uint8ClampedArray(112 * 112 * 4); });

  assert.deepEqual(detector.calls[0].input.dims, [1, 3, 640, 640]);
  assert.equal(detector.calls[0].input.data.length, 3 * 640 * 640);
  assert.equal(faces.length, 1);
  assert.equal(transforms.length, 1);
  assert.equal(transforms[0].length, 6);
  assert.deepEqual(embedderCalls[0].data.dims, [1, 3, 112, 112]);
  assert.deepEqual(faces[0].embedding.map((v) => Math.round(v * 10) / 10), [0.6, 0.8]);
  assert.equal(faces[0].detection.box.x, (3 * 32 - 16) / 0.5);
  assert.equal(faces[0].detection.landmarks[0][0], (3 * 32) / 0.5);
});

test('analyze returns no faces and never calls the embedder on an empty frame', async () => {
  const detector = { run: async () => {
    const o = {};
    for (const s of DETECTOR.strides) { const n = (640 / s) ** 2; o[`cls_${s}`] = { data: new Float32Array(n) }; o[`obj_${s}`] = { data: new Float32Array(n) }; o[`bbox_${s}`] = { data: new Float32Array(n * 4) }; o[`kps_${s}`] = { data: new Float32Array(n * 10) }; }
    return o;
  } };
  let embedded = 0;
  const pipeline = createPipeline({ ort: { Tensor: FakeTensor }, detector, embedder: { run: async () => { embedded++; return {}; } } });
  const faces = await pipeline.analyze({ rgba: new Uint8ClampedArray(640 * 640 * 4), scale: 1 }, async () => new Uint8ClampedArray(0));
  assert.deepEqual(faces, []);
  assert.equal(embedded, 0);
});
