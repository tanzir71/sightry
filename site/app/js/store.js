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
