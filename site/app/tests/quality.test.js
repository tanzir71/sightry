import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PROMPTS, isGoodShot, meanLuma, nextPrompt, qualityChecks } from '../js/quality.js';

const face = (height) => ({ box: { x: 0, y: 0, width: height * 0.8, height } });

test('nextPrompt walks through five angles and stays on the last', () => {
  assert.equal(nextPrompt(0), 'Look straight ahead');
  assert.equal(nextPrompt(1), 'Turn slightly left');
  assert.equal(nextPrompt(9), PROMPTS[4]);
});

test('qualityChecks asks for one face', () => {
  assert.deepEqual(qualityChecks({ faces: [], frameHeight: 360, luma: 120, shots: 0 }), [{ tone: 'warn', text: 'No face found' }]);
  assert.deepEqual(qualityChecks({ faces: [face(100), face(90)], frameHeight: 360, luma: 120, shots: 0 }), [{ tone: 'warn', text: 'One face only' }]);
});

test('qualityChecks rates size and light and adds the next prompt', () => {
  const good = qualityChecks({ faces: [face(120)], frameHeight: 360, luma: 120, shots: 3 });
  assert.deepEqual(good, [{ tone: 'known', text: 'Face size good' }, { tone: 'known', text: 'Light good' }, { tone: 'warn', text: 'Tilt your chin up a little' }]);
  assert.equal(isGoodShot(good), true);
  const poor = qualityChecks({ faces: [face(40)], frameHeight: 360, luma: 30, shots: 0 });
  assert.deepEqual(poor.slice(0, 2), [{ tone: 'warn', text: 'Move closer' }, { tone: 'warn', text: 'Too dark' }]);
  assert.equal(isGoodShot(poor), false);
  assert.equal(qualityChecks({ faces: [face(120)], frameHeight: 360, luma: 240, shots: 0 })[1].text, 'Too bright');
});

test('meanLuma averages a region of an RGBA buffer', () => {
  const width = 4;
  const rgba = new Uint8ClampedArray(width * 4 * 4).fill(255);
  assert.equal(Math.round(meanLuma(rgba, width, { x: 0, y: 0, width: 4, height: 4 })), 255);
  assert.equal(meanLuma(rgba, width, { x: 10, y: 10, width: 2, height: 2 }), 0);
});
