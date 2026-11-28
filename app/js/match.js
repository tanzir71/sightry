// Cosine matching against the library and the 2-of-3 alert gate with per-person cooldown.
import { MATCH } from './contracts.js';

export function cosine(a, b) {
  let dot = 0, na = 0, nb = 0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i]; na += a[i] * a[i]; nb += b[i] * b[i];
  }
  if (na === 0 || nb === 0) return 0;
  return dot / Math.sqrt(na * nb);
}

export function bestMatch(embedding, people, threshold) {
  let best = null;
  for (const person of people) {
    for (const reference of person.embeddings) {
      const score = cosine(embedding, reference);
      if (score >= threshold && (best === null || score > best.score)) {
        best = { personId: person.id, name: person.name, score };
      }
    }
  }
  return best;
}

export function createAlertGate(options = MATCH) {
  const recent = [];
  const lastAlert = new Map();
  return {
    push(personId, nowMs) {
      recent.push(personId);
      if (recent.length > options.windowSize) recent.shift();
      if (personId === null) return null;
      const hits = recent.filter((id) => id === personId).length;
      if (hits < options.requiredHits) return null;
      const last = lastAlert.get(personId);
      if (last !== undefined && nowMs - last < options.cooldownMs) return null;
      lastAlert.set(personId, nowMs);
      return personId;
    },
  };
}
