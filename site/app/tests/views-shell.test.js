import { test } from 'node:test';
import assert from 'node:assert/strict';
import { PRELOAD, escapeHtml, icon, initial, renderFirstRun, renderTopbar, snapshot } from '../js/views/shell.js';

test('escapeHtml escapes the five HTML characters', () => {
  assert.equal(escapeHtml(`<a href="x">'&'</a>`), '&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;');
});

test('icon and snapshot point at the shared UI kit', () => {
  assert.equal(icon('x', 'icon-18'), '<svg class="icon icon-18" aria-hidden="true"><use href="../assets/icons.svg#x"></use></svg>');
  assert.match(snapshot(0, 'size-48'), /^<span class="snapshot size-48"><img src="..\/assets\/portraits\/pose-1.svg" alt=""><\/span>$/);
  assert.match(snapshot(2, 'size-48'), /class="snapshot snapshot-alt size-48".*pose-3.svg/);
  assert.match(snapshot(1, 'size-88', true), /pose-dissolved.svg/);
  assert.equal(initial(' ada'), 'A');
});

test('renderTopbar marks the active tab and shows the request pill', () => {
  const html = renderTopbar({ route: 'people', requests: 0, watching: false });
  assert.match(html, /class="tab is-active" data-action="route" data-route="people">People</);
  assert.match(html, /<span class="pill-long">0 requests since models loaded<\/span><span class="pill-short">0 requests<\/span>/);
  assert.doesNotMatch(html, /Keep this tab open/);
  assert.match(html, /<span class="topbar-title">People<\/span>/);
});

test('renderTopbar shows the keep-open chip while watching and the open button on a loaded report', () => {
  const watching = renderTopbar({ route: 'watch', requests: 2, watching: true });
  assert.match(watching, /chip chip-warn topbar-keep">Keep this tab open/);
  assert.match(watching, /<span class="topbar-title">Watching<\/span>/);
  const report = renderTopbar({ route: 'report', requests: 0, watching: false, canOpenReport: true });
  assert.match(report, /data-action="open-report">Open another export<svg/);
  assert.doesNotMatch(report, /network-pill/);
});

test('renderFirstRun shows Ready, a percentage or Queued per asset and a progress bar', () => {
  const steps = [
    { id: 'runtime', label: 'Runtime', detail: 'a', state: 'done', percent: 100 },
    { id: 'detector', label: 'Face detector', detail: 'b', state: 'loading', percent: 63.6 },
    { id: 'embedder', label: 'Face embedder', detail: 'c', state: 'waiting', percent: 0 },
  ];
  const html = renderFirstRun({ steps, error: null, ready: false });
  assert.match(html, /<span class="chip chip-known">Ready<\/span><\/div><progress class="bar" max="100" value="100">/);
  assert.match(html, /<span class="t-mono-s c-primary">64%<\/span><\/div><progress class="bar" max="100" value="64">/);
  assert.match(html, /<span class="t-mono-s c-tertiary">Queued<\/span><\/div><progress class="bar" max="100" value="0">/);
  assert.match(html, /data-action="start-camera" disabled>Allow camera and continue/);
  assert.equal((html.match(/<img src="..\/assets\//g) || []).length, PRELOAD.length);
});

test('renderFirstRun enables the buttons when ready and shows an escaped error', () => {
  const html = renderFirstRun({ steps: [], error: 'Could not load <x>.', ready: true });
  assert.doesNotMatch(html, /disabled/);
  assert.match(html, /role="alert">Could not load &lt;x&gt;\.</);
});
