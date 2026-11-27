# T013: Match embeddings and gate alerts

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T013 (build), phase 3 |
| Depends on | C2 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R8, R9 |

**Create:** `site/app/tests/match.test.js`

**Modify:** `site/app/js/match.js`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T013`):

1. `node --test --test-reporter=tap site/app/tests/match.test.js` -> exit 0, output contains `# pass 8`, output contains `# fail 0`
<!-- END GENERATED SCOPE -->

## Goal

`site/app/js/match.js` is implemented and `site/app/tests/match.test.js` passes (8 tests).

## Context

Phase 3. Same rules as the Python client: a person is confirmed when they match in `requiredHits` (2) of the last `windowSize` (3) samples, then that person is silent for `cooldownMs` (60 s). Unknown samples (`null`) also enter the window.

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const MATCH = Object.freeze({
  threshold: 0.40,
  minThreshold: 0.30,
  maxThreshold: 0.60,
  windowSize: 3,
  requiredHits: 2,
  cooldownMs: 60000,
  maxPhotosPerPerson: 5,
});

// match.js      cosine(a, b) -> number
//               bestMatch(embedding: number[], people: Person[], threshold: number) -> Match | null
//               createAlertGate(options = MATCH) -> {push(personId: string | null, nowMs: number): string | null}
```

## Current state

`site/app/js/match.js` is the stub from T002:

```js
// Cosine matching against enrolled people and the alert gate. Implemented by card T013.
import { MATCH } from './contracts.js';

export function cosine(a, b) {
  throw new Error('T013');
}

export function bestMatch(embedding, people, threshold) {
  throw new Error('T013');
}

export function createAlertGate(options = MATCH) {
  throw new Error('T013');
}
```

## Steps

1. Create `site/app/tests/match.test.js` with exactly this content:

```js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cosine, bestMatch, createAlertGate } from '../js/match.js';

const close = (actual, expected, eps = 1e-9) => assert.ok(Math.abs(actual - expected) < eps, `${actual} != ${expected}`);

test('cosine of parallel vectors is 1 and of orthogonal vectors is 0', () => {
  close(cosine([1, 2], [2, 4]), 1);
  close(cosine([1, 0], [0, 1]), 0);
});

test('cosine with a zero vector is 0', () => {
  assert.equal(cosine([0, 0], [1, 1]), 0);
});

const people = [
  { id: 'a', name: 'Ada', embeddings: [[1, 0, 0], [0.9, 0.1, 0]], createdAt: '2026-01-01' },
  { id: 's', name: 'Sam', embeddings: [[0, 1, 0]], createdAt: '2026-01-02' },
];

test('bestMatch returns the highest scoring person above the threshold', () => {
  const m = bestMatch([0.95, 0.05, 0], people, 0.4);
  assert.equal(m.personId, 'a');
  assert.equal(m.name, 'Ada');
  assert.ok(m.score > 0.99);
});

test('bestMatch returns null when nobody reaches the threshold', () => {
  assert.equal(bestMatch([0, 0, 1], people, 0.4), null);
});

const gateOptions = { windowSize: 3, requiredHits: 2, cooldownMs: 60000 };

test('alert gate fires on the second hit inside three samples', () => {
  const gate = createAlertGate(gateOptions);
  assert.equal(gate.push('a', 0), null);
  assert.equal(gate.push(null, 250), null);
  assert.equal(gate.push('a', 500), 'a');
});

test('alert gate does not fire when hits are more than three samples apart', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0); gate.push(null, 250); gate.push(null, 500);
  assert.equal(gate.push('a', 750), null);
});

test('alert gate suppresses repeats inside the cooldown and fires after it', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0);
  assert.equal(gate.push('a', 250), 'a');
  assert.equal(gate.push('a', 500), null);
  assert.equal(gate.push('a', 59000), null);
  assert.equal(gate.push('a', 60250), 'a');
});

test('alert gate tracks cooldown per person', () => {
  const gate = createAlertGate(gateOptions);
  gate.push('a', 0); assert.equal(gate.push('a', 250), 'a');
  gate.push('s', 500); assert.equal(gate.push('s', 750), 's');
});
```

2. Replace the whole content of `site/app/js/match.js` with exactly this content:

```js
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
```

3. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL return cosine similarity 1 for parallel and 0 for orthogonal vectors (test: "cosine of parallel vectors is 1 and of orthogonal vectors is 0")
- IF either vector is zero THEN THE SYSTEM SHALL return 0 (test: "cosine with a zero vector is 0")
- WHEN several people score at or above threshold THE SYSTEM SHALL return the highest (test: "bestMatch returns the highest scoring person above the threshold")
- IF nobody reaches the threshold THEN THE SYSTEM SHALL return null (test: "bestMatch returns null when nobody reaches the threshold")
- WHEN a person matches 2 of the last 3 samples THE SYSTEM SHALL fire once (test: "alert gate fires on the second hit inside three samples")
- IF hits are further apart than the window THEN THE SYSTEM SHALL not fire (test: "alert gate does not fire when hits are more than three samples apart")
- WHILE a person is inside the 60 s cooldown THE SYSTEM SHALL not fire again for them (test: "alert gate suppresses repeats inside the cooldown and fires after it")
- THE SYSTEM SHALL keep a separate cooldown per person (test: "alert gate tracks cooldown per person")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T013`.
The last line must be `GATE PASS T013`. On `GATE FAIL T013 <step>`, open the log the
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

- `verify.ps1 -Card T013` prints `GATE PASS T013`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T013: Match embeddings and gate alerts
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
