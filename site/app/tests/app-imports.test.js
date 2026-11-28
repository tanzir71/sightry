import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { REQUIRED_IDS, STEPS, boot, largestFace, localIso, routeFromHash } from '../js/app.js';
import { ASSETS } from '../js/contracts.js';

const appDir = new URL('../', import.meta.url);

test('app.js imports every module without a DOM and exports boot', () => {
  assert.equal(typeof boot, 'function');
});

test('localIso formats local time without a zone', () => {
  assert.equal(localIso(new Date(2026, 10, 28, 8, 4, 9)), '2026-11-28T08:04:09');
});

test('routeFromHash falls back to watch', () => {
  assert.equal(routeFromHash('#/people'), 'people');
  assert.equal(routeFromHash('#/report'), 'report');
  assert.equal(routeFromHash('#/nope'), 'watch');
  assert.equal(routeFromHash(''), 'watch');
});

test('index.html has every element app.js needs, exactly once', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  for (const id of REQUIRED_IDS) {
    assert.equal(html.split(`id="${id}"`).length - 1, 1, id);
  }
});

test('index.html and app.css stay flat and CSP-safe', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  const css = await readFile(new URL('app.css', appDir), 'utf8');
  assert.doesNotMatch(html, /style=/);
  assert.doesNotMatch(html, /<script>(?!<)/);
  assert.match(html, /script-src 'self' 'wasm-unsafe-eval'/);
  assert.doesNotMatch(css, /gradient|italic|box-shadow/);
});

test('STEPS cover every asset path once, in load order', () => {
  assert.deepEqual(STEPS.map((s) => s.id), ['runtime', 'detector', 'embedder']);
  assert.deepEqual(STEPS.flatMap((s) => s.paths).sort(), Object.values(ASSETS).sort());
});

test('largestFace picks the biggest box', () => {
  const f = (w, h) => ({ detection: { box: { x: 0, y: 0, width: w, height: h } } });
  assert.equal(largestFace([]), null);
  assert.deepEqual(largestFace([f(10, 10), f(30, 20), f(20, 20)]), f(30, 20));
});

test('index.html loads the shared UI kit, favicons and manifest', async () => {
  const html = await readFile(new URL('index.html', appDir), 'utf8');
  for (const href of ['../assets/ui/tokens.css', '../assets/ui/components.css', 'app.css', '../favicon.ico', '../favicon.svg', '../apple-touch-icon.png', '../site.webmanifest']) {
    assert.match(html, new RegExp(`href="${href.replace(/[.]/g, '[.]')}"`), href);
  }
});
