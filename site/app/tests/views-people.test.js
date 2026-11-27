import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderPeople } from '../js/views/people.js';

const ada = { id: 'p1', name: 'Ada', embeddings: [[1], [2]], createdAt: 't' };

test('renderPeople shows the empty library message', () => {
  const html = renderPeople({ people: [], draft: { name: '', personId: null, shots: 0 }, message: null });
  assert.match(html, /Nobody enrolled yet\./);
  assert.match(html, /Capture shot 1</);
  assert.doesNotMatch(html, /Enroll someone else/);
});

test('renderPeople lists people with their shot count and a remove action', () => {
  const html = renderPeople({ people: [ada], draft: { name: 'Ada', personId: 'p1', shots: 2 }, message: null });
  assert.match(html, /<span class="person-name">Ada<\/span><span class="person-meta">2 of 5 shots<\/span>/);
  assert.match(html, /data-action="remove-person" data-id="p1"/);
  assert.equal((html.match(/class="shot is-filled"/g) || []).length, 2);
  assert.match(html, /Capture shot 3</);
  assert.match(html, /Enroll someone else/);
});

test('renderPeople disables capture at five shots', () => {
  const html = renderPeople({ people: [], draft: { name: 'Ada', personId: 'p1', shots: 5 }, message: null });
  assert.match(html, /data-action="capture" disabled>All 5 shots taken</);
});

test('renderPeople escapes names and shows the message', () => {
  const html = renderPeople({ people: [], draft: { name: '<b>', personId: null, shots: 0 }, message: 'No face found.' });
  assert.match(html, /value="&lt;b&gt;"/);
  assert.match(html, /role="status">No face found\.</);
});
