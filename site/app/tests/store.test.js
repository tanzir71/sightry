import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createMemoryBackend, createLibrary } from '../js/store.js';
import { SightryError } from '../js/contracts.js';

function makeLibrary() {
  let n = 0;
  let t = 0;
  return createLibrary(createMemoryBackend(), () => `p${++n}`, () => `2026-11-28T00:00:0${t++}Z`);
}

test('memory backend returns copies, not live objects', async () => {
  const backend = createMemoryBackend();
  const value = { list: [1] };
  await backend.put('k', value);
  value.list.push(2);
  assert.deepEqual(await backend.get('k'), { list: [1] });
  assert.equal(await backend.get('missing'), undefined);
});

test('add trims the name and stores an empty person', async () => {
  const library = makeLibrary();
  const person = await library.add('  Ada  ');
  assert.deepEqual(person, { id: 'p1', name: 'Ada', embeddings: [], createdAt: '2026-11-28T00:00:00Z' });
  assert.deepEqual(await library.list(), [person]);
});

test('add rejects a blank name with EMPTY_NAME', async () => {
  await assert.rejects(makeLibrary().add('   '), (e) => e instanceof SightryError && e.code === 'EMPTY_NAME');
});

test('addEmbedding appends a plain array and enforces five shots', async () => {
  const library = makeLibrary();
  const { id } = await library.add('Sam');
  for (let i = 0; i < 5; i++) await library.addEmbedding(id, new Float32Array([i, 1]));
  const [sam] = await library.list();
  assert.equal(sam.embeddings.length, 5);
  assert.deepEqual(sam.embeddings[2], [2, 1]);
  await assert.rejects(library.addEmbedding(id, [9, 9]), (e) => e.code === 'TOO_MANY_PHOTOS');
});

test('addEmbedding on an unknown id rejects with NOT_FOUND', async () => {
  await assert.rejects(makeLibrary().addEmbedding('nope', [1]), (e) => e.code === 'NOT_FOUND');
});

test('list orders by creation time and remove deletes', async () => {
  const library = makeLibrary();
  const a = await library.add('Ada');
  const b = await library.add('Bo');
  assert.deepEqual((await library.list()).map((p) => p.name), ['Ada', 'Bo']);
  await library.remove(a.id);
  assert.deepEqual((await library.list()).map((p) => p.id), [b.id]);
});
