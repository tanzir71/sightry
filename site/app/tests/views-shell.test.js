import { test } from 'node:test';
import assert from 'node:assert/strict';
import { escapeHtml, renderTopbar, renderFirstRun } from '../js/views/shell.js';

test('escapeHtml escapes the five HTML characters', () => {
  assert.equal(escapeHtml(`<a href="x">'&'</a>`), '&lt;a href=&quot;x&quot;&gt;&#39;&amp;&#39;&lt;/a&gt;');
});

test('renderTopbar marks the active route and shows the request count', () => {
  const html = renderTopbar({ route: 'people', requests: 0, watching: false });
  assert.match(html, /class="tab is-active" data-action="route" data-route="people">People</);
  assert.match(html, /0 requests since models loaded/);
  assert.doesNotMatch(html, /Keep this tab open/);
});

test('renderTopbar shows the keep-open chip while watching', () => {
  assert.match(renderTopbar({ route: 'watch', requests: 3, watching: true }), /Keep this tab open/);
});

test('renderFirstRun disables the start buttons until ready', () => {
  const steps = [{ id: 'runtime', label: 'Runtime', detail: '0.4 MB', state: 'done' }];
  const waiting = renderFirstRun({ steps, error: null, ready: false });
  assert.match(waiting, /data-action="start-camera" disabled/);
  assert.match(waiting, /class="asset is-done"/);
  const ready = renderFirstRun({ steps, error: null, ready: true });
  assert.doesNotMatch(ready, /disabled/);
});

test('renderFirstRun escapes and shows an error', () => {
  const html = renderFirstRun({ steps: [], error: 'Could not load <x>.', ready: false });
  assert.match(html, /role="alert">Could not load &lt;x&gt;\.</);
});
