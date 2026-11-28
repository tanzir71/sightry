import { test } from 'node:test';
import assert from 'node:assert/strict';
import { renderPeople } from '../js/views/people.js';

const ada = { id: 'p1', name: 'Ada', embeddings: [[1], [2]], createdAt: 't' };
const draft = (shots, name = 'Sam') => ({ name, personId: shots ? 'p2' : null, shots });

test('renderPeople shows filled shots, the next slot and empty slots', () => {
  const html = renderPeople({ people: [], draft: draft(3), message: null });
  assert.equal((html.match(/class="snapshot/g) || []).length, 3);
  assert.equal((html.match(/class="slot is-next"/g) || []).length, 1);
  assert.equal((html.match(/class="slot"/g) || []).length, 1);
  assert.match(html, /data-action="capture">Capture shot 4<svg/);
  assert.match(html, /data-action="new-person">Done</);
});

test('renderPeople disables capture at five shots and hides Done before the first shot', () => {
  assert.match(renderPeople({ people: [], draft: draft(5), message: null }), /data-action="capture" disabled>All 5 shots taken/);
  assert.doesNotMatch(renderPeople({ people: [], draft: draft(0), message: null }), /new-person/);
});

test('renderPeople offers photos always and the library folder only when supported', () => {
  const yes = renderPeople({ people: [], draft: draft(0), message: null, folderSupported: true });
  assert.match(yes, /data-action="add-photos" id="drop-zone"/);
  assert.match(yes, /data-action="pick-folder"/);
  const no = renderPeople({ people: [], draft: draft(0), message: null, folderSupported: false });
  assert.doesNotMatch(no, /data-action="pick-folder"/);
  assert.match(no, /Needs Chrome or Edge/);
});

test('renderPeople lists enrolled people with a remove action and escapes input', () => {
  const html = renderPeople({ people: [ada], draft: draft(0, '<b>'), message: 'No face found.' });
  assert.match(html, /<span class="event-name">Ada<\/span><span class="event-meta">2 of 5 shots<\/span>/);
  assert.match(html, /data-action="remove-person" data-id="p1"/);
  assert.match(html, /value="&lt;b&gt;"/);
  assert.match(html, /role="status">No face found\.</);
  assert.match(renderPeople({ people: [], draft: draft(0), message: null }), /Nobody enrolled yet\./);
});
