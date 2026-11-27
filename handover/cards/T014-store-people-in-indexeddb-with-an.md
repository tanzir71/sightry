# T014: Store people in IndexedDB with an in-memory test backend

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T014 (build), phase 3 |
| Depends on | C2 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R10 |

**Create:** `site/app/tests/store.test.js`

**Modify:** `site/app/js/store.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T014`):

1. `node --test --test-reporter=tap site/app/tests/store.test.js` -> exit 0, output contains `# pass 6`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/store.js` is implemented and `site/app/tests/store.test.js` passes (6 tests).

## Context

Phase 3. People are `{id, name, embeddings, createdAt}`; at most 5 embeddings each. The IndexedDB backend is only exercised in the browser; tests use `createMemoryBackend()`.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const STORAGE = Object.freeze({ dbName: 'sightry-web', dbVersion: 1, peopleStore: 'people' });

export const ERROR_CODES = Object.freeze({
  BAD_REPORT: 'BAD_REPORT',
  NOT_FOUND: 'NOT_FOUND',
  TOO_MANY_PHOTOS: 'TOO_MANY_PHOTOS',
  EMPTY_NAME: 'EMPTY_NAME',
  ASSET_FAILED: 'ASSET_FAILED',
});

// store.js      createMemoryBackend() -> KeyValueBackend
//               createIdbBackend(indexedDB) -> KeyValueBackend
//               createLibrary(backend: KeyValueBackend, makeId: () => string, now: () => string) -> Library
//               Library: list(): Promise<Person[]>, add(name): Promise<Person>,
//                        addEmbedding(id, embedding): Promise<Person>, remove(id): Promise<void>
```

## Current state

`site/app/js/store.js` is the stub from T002:

```js
// People library on IndexedDB, with an in-memory backend for tests. Implemented by card T014.

export function createMemoryBackend() {
  throw new Error('T014');
}

export function createIdbBackend(indexedDB) {
  throw new Error('T014');
}

export function createLibrary(backend, makeId, now) {
  throw new Error('T014');
}
```

## Steps

1. Create `site/app/tests/store.test.js` with exactly this content:

```js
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
```

2. Replace the whole content of `site/app/js/store.js` with exactly this content:

```js
// Person library on a key-value backend (memory for tests, IndexedDB in the browser).
import { ERROR_CODES, MATCH, STORAGE, SightryError } from './contracts.js';

export function createMemoryBackend() {
  const map = new Map();
  return {
    async get(key) { return map.has(key) ? structuredClone(map.get(key)) : undefined; },
    async put(key, value) { map.set(key, structuredClone(value)); },
    async delete(key) { map.delete(key); },
    async keys() { return [...map.keys()].sort(); },
  };
}

function request(req) {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export function createIdbBackend(indexedDB) {
  let dbPromise = null;
  const open = () => {
    if (!dbPromise) {
      const req = indexedDB.open(STORAGE.dbName, STORAGE.dbVersion);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains(STORAGE.peopleStore)) req.result.createObjectStore(STORAGE.peopleStore);
      };
      dbPromise = request(req);
    }
    return dbPromise;
  };
  const store = async (mode) => (await open()).transaction(STORAGE.peopleStore, mode).objectStore(STORAGE.peopleStore);
  return {
    async get(key) { return request((await store('readonly')).get(key)); },
    async put(key, value) { await request((await store('readwrite')).put(value, key)); },
    async delete(key) { await request((await store('readwrite')).delete(key)); },
    async keys() { return (await request((await store('readonly')).getAllKeys())).map(String).sort(); },
  };
}

export function createLibrary(backend, makeId, now) {
  return {
    async list() {
      const people = [];
      for (const key of await backend.keys()) people.push(await backend.get(key));
      return people.sort((a, b) => a.createdAt.localeCompare(b.createdAt) || a.name.localeCompare(b.name));
    },
    async add(name) {
      const trimmed = String(name ?? '').trim();
      if (!trimmed) throw new SightryError(ERROR_CODES.EMPTY_NAME, 'Enter a name first.');
      const person = { id: makeId(), name: trimmed, embeddings: [], createdAt: now() };
      await backend.put(person.id, person);
      return person;
    },
    async addEmbedding(id, embedding) {
      const person = await backend.get(id);
      if (!person) throw new SightryError(ERROR_CODES.NOT_FOUND, `No person with id ${id}.`);
      if (person.embeddings.length >= MATCH.maxPhotosPerPerson) {
        throw new SightryError(ERROR_CODES.TOO_MANY_PHOTOS, `${person.name} already has ${MATCH.maxPhotosPerPerson} shots.`);
      }
      person.embeddings.push(Array.from(embedding));
      await backend.put(id, person);
      return person;
    },
    async remove(id) { await backend.delete(id); },
  };
}
```

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL return copies from the memory backend so callers cannot mutate stored people (test: "memory backend returns copies, not live objects")
- WHEN a person is added THE SYSTEM SHALL trim the name and store no embeddings (test: "add trims the name and stores an empty person")
- IF the name is blank THEN THE SYSTEM SHALL reject with EMPTY_NAME (test: "add rejects a blank name with EMPTY_NAME")
- WHEN an embedding is added THE SYSTEM SHALL store it as a plain array, and IF the person has 5 THEN reject with TOO_MANY_PHOTOS (test: "addEmbedding appends a plain array and enforces five shots")
- IF the person id is unknown THEN THE SYSTEM SHALL reject with NOT_FOUND (test: "addEmbedding on an unknown id rejects with NOT_FOUND")
- THE SYSTEM SHALL list people by creation time, and remove SHALL delete one (test: "list orders by creation time and remove deletes")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T014`.
The last line must be `GATE PASS T014`. On `GATE FAIL T014 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not import from any file except `./contracts.js` and the modules this card names.
- Do not use `document`, `window` or `navigator` in this module; it must run in Node tests.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T014` prints `GATE PASS T014`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T014: Store people in IndexedDB with an in-memory test backend
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
