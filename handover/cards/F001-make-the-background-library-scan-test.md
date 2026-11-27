# F001: Make the background library scan test wait for embeddings

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | F001 (fix), phase 0 |
| Depends on | none |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |

**Create:** none

**Modify:** `backend/tests/test_spec_completion_backend.py`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card F001`):

1. `python -m pytest backend/tests/test_spec_completion_backend.py -p no:cacheprovider` -> exit 0, output contains `7 passed`
2. `python -m ruff check backend/tests/test_spec_completion_backend.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_spec_completion_backend.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`backend/tests/test_spec_completion_backend.py` passes every time; today `test_background_library_scan_ingests_new_photos_and_deduplicates_changed_paths` fails about one run in three.

## Context

Existing v0.1 test, found flaky by the planner (about 40% failures over repeated runs, before any v0.2 change). The background scanner creates the person first and adds the embedding a moment later, so the test's first polling loop can stop on a person with zero embeddings, and its last assert re-reads `/targets` while the changed photo is being swapped. This card fixes the test's waiting logic only. It is the first card, so C0 (the baseline) can be green.

## Contracts (do not modify)

No contract names are used by this card.

## Current state

In `test_background_library_scan_ingests_new_photos_and_deduplicates_changed_paths`:

```python
def test_background_library_scan_ingests_new_photos_and_deduplicates_changed_paths(tmp_path):
    settings = _settings(tmp_path, scan_interval=0.05)
    photo = settings.library_dir / "Grace Hopper" / "one.jpg"
    photo.parent.mkdir(parents=True)
    photo.write_bytes(b"first")

    with TestClient(create_app(settings=settings)) as client:
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            targets = client.get("/targets").json()["targets"]
            if targets:
                break
            time.sleep(0.05)

        assert targets[0]["name"] == "Grace Hopper"
        assert len(targets[0]["embeddings"]) == 1

        photo.write_bytes(b"changed")
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            targets = client.get("/targets").json()["targets"]
            if len(targets[0]["embeddings"]) == 1:
                break
            time.sleep(0.05)

        assert len(client.get("/targets").json()["targets"][0]["embeddings"]) == 1
```

## Steps

1. In `backend/tests/test_spec_completion_backend.py`, inside `test_background_library_scan_ingests_new_photos_and_deduplicates_changed_paths`, change the first polling condition.

   Before:

```python
            if targets:
                break
```

   After:

```python
            if targets and targets[0]["embeddings"]:
                break
```

   This text appears once in the file. Change nothing else in that loop.

2. In the same test, change the last line so it asserts on the value the second polling loop already read.

   Before:

```python
        assert len(client.get("/targets").json()["targets"][0]["embeddings"]) == 1
```

   After:

```python
        assert len(targets[0]["embeddings"]) == 1
```

3. Run the gate (see Verify). Run it twice; both runs must print `GATE PASS F001`.

## Acceptance criteria

- WHEN the scanner ingests a new photo THE SYSTEM SHALL be observed with exactly one embedding once the test stops polling (test: "test_background_library_scan_ingests_new_photos_and_deduplicates_changed_paths")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card F001`.
The last line must be `GATE PASS F001`. On `GATE FAIL F001 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not change application code, other tests, the polling deadlines or the sleep interval.
- This card is the one exception to "never edit a test file your card did not create": edit only the two lines shown.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card F001` prints `GATE PASS F001`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### F001: Make the background library scan test wait for embeddings
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
