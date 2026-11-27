import { test } from 'node:test';
import assert from 'node:assert/strict';
import { decodeYunet, nms } from '../js/decode.js';
import { DETECTOR } from '../js/contracts.js';

function makeOutputs() {
  const outputs = {};
  for (const s of DETECTOR.strides) {
    const n = (DETECTOR.size / s) ** 2;
    outputs[`cls_${s}`] = { data: new Float32Array(n), dims: [1, n, 1] };
    outputs[`obj_${s}`] = { data: new Float32Array(n), dims: [1, n, 1] };
    outputs[`bbox_${s}`] = { data: new Float32Array(n * 4), dims: [1, n, 4] };
    outputs[`kps_${s}`] = { data: new Float32Array(n * 10), dims: [1, n, 10] };
  }
  return outputs;
}

function setCell(outputs, stride, index, { cls, obj, bbox = [0, 0, 0, 0], kps = new Array(10).fill(0) }) {
  outputs[`cls_${stride}`].data[index] = cls;
  outputs[`obj_${stride}`].data[index] = obj;
  outputs[`bbox_${stride}`].data.set(bbox, index * 4);
  outputs[`kps_${stride}`].data.set(kps, index * 10);
}

const close = (actual, expected, eps = 1e-4) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('decodeYunet returns nothing when every score is zero', () => {
  assert.deepEqual(decodeYunet(makeOutputs()), []);
});

test('decodeYunet decodes a stride-8 cell into box, landmarks and score', () => {
  const outputs = makeOutputs();
  const index = 10 * 80 + 20;
  setCell(outputs, 8, index, { cls: 1, obj: 0.81, bbox: [0.5, 0.5, Math.log(4), Math.log(5)], kps: [0.25, 0.75, 1, 1, 0.5, 1.5, 0, 2, 1, 2] });
  const [d, ...rest] = decodeYunet(outputs);
  assert.equal(rest.length, 0);
  close(d.score, 0.9);
  close(d.box.x, 148); close(d.box.y, 64); close(d.box.width, 32); close(d.box.height, 40);
  assert.equal(d.landmarks.length, 5);
  close(d.landmarks[0][0], 162); close(d.landmarks[0][1], 86);
  close(d.landmarks[4][0], 168); close(d.landmarks[4][1], 96);
});

test('decodeYunet uses the grid width of each stride', () => {
  const outputs = makeOutputs();
  setCell(outputs, 32, 3 * 20 + 4, { cls: 1, obj: 1 });
  const [d] = decodeYunet(outputs);
  close(d.box.x, 128 - 16); close(d.box.y, 96 - 16); close(d.box.width, 32); close(d.box.height, 32);
});

test('decodeYunet drops cells below the score threshold', () => {
  const outputs = makeOutputs();
  setCell(outputs, 16, 5, { cls: 0.5, obj: 0.5 });
  assert.deepEqual(decodeYunet(outputs), []);
});

test('decodeYunet clamps cls and obj into 0..1', () => {
  const outputs = makeOutputs();
  setCell(outputs, 16, 7, { cls: 1.7, obj: 1 });
  close(decodeYunet(outputs)[0].score, 1);
});

const det = (x, y, w, h, score) => ({ box: { x, y, width: w, height: h }, landmarks: [], score });

test('nms keeps the higher score of two overlapping boxes', () => {
  const kept = nms([det(0, 0, 100, 100, 0.7), det(5, 5, 100, 100, 0.9)], 0.3, 20);
  assert.equal(kept.length, 1);
  assert.equal(kept[0].score, 0.9);
});

test('nms keeps boxes whose overlap is below the threshold', () => {
  const kept = nms([det(0, 0, 100, 100, 0.9), det(200, 0, 100, 100, 0.8)], 0.3, 20);
  assert.deepEqual(kept.map((d) => d.score), [0.9, 0.8]);
});

test('nms returns at most topK detections', () => {
  const many = [0, 1, 2, 3].map((i) => det(i * 200, 0, 100, 100, 0.9 - i * 0.1));
  assert.equal(nms(many, 0.3, 2).length, 2);
});
