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
