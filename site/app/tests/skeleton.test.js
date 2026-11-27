import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const EXPECTED = {
  'decode.js': ['decodeYunet', 'nms'],
  'preprocess.js': ['letterboxScale', 'toBgrPlanes', 'toRgbPlanes', 'scaleDetection'],
  'align.js': ['similarityTransform', 'l2normalize'],
  'match.js': ['cosine', 'bestMatch', 'createAlertGate'],
  'store.js': ['createMemoryBackend', 'createIdbBackend', 'createLibrary'],
  'report.js': ['buildReport', 'parseReport'],
  'runtime.js': ['loadRuntime', 'createRequestCounter'],
  'pipeline.js': ['createPipeline'],
  'views/shell.js': ['escapeHtml', 'renderTopbar', 'renderFirstRun'],
  'views/people.js': ['renderPeople'],
  'views/watch.js': ['renderWatch'],
  'views/report.js': ['renderReport'],
  'app.js': ['boot'],
};

test('every web module exposes its contract exports', async () => {
  for (const [file, names] of Object.entries(EXPECTED)) {
    const mod = await import(`../js/${file}`);
    for (const name of names) assert.equal(typeof mod[name], 'function', `${file} ${name}`);
  }
});

test('index.html loads the stylesheet and app.js as a module', async () => {
  const html = await readFile(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(html, /<link rel="stylesheet" href="app.css">/);
  assert.match(html, /<script type="module" src="js\/app.js"><\/script>/);
});
