# Sightry v1 Tasks

Source spec: `SPEC-sightry-v1.md`

## Phase 0 - Repo Readiness

- [x] Read the Sightry spec.
- [x] Read every reference backend/client package module under `sample/ambermesh`.
- [x] Initialize git in the root project.
- [x] Add `sample/` to `.gitignore`; the sample is reference only.
- [x] Create root Python project structure and test harness.
- [x] Get the baseline Sightry test suite green.

## Phase 1 - SQLite Repository

- [x] Add in-memory and SQLite repositories behind one repository protocol.
- [x] Add schema migration/bootstrap with `PRAGMA user_version`.
- [x] Persist people, reference photos, embeddings, settings, and sightings.
- [x] Parametrize repository contract tests over memory and SQLite.
- [x] Default backend runtime repository to SQLite.

## Phase 2 - Embedding Providers

- [x] Keep deterministic mock provider for tests and fallback.
- [x] Add import-safe `InsightFaceProvider` wrapper.
- [x] Select provider with `SIGHTRY_EMBEDDER`, accepting legacy `AMBERMESH_EMBEDDER`.
- [x] Resolve models under `SIGHTRY_MODEL_DIR`, accepting legacy `AMBERMESH_MODEL_DIR`.
- [x] Fall back to mock with a warning banner when InsightFace is unavailable.
- [x] Add skipped `realmodel` integration coverage.

## Phase 3 - Person Library

- [x] Ingest `library/<Person Name>/*.jpg` through mtime-based scan.
- [x] Run background library scans every 30 seconds by default.
- [x] Skip images with zero or multiple detected faces and log reason.
- [x] Add dashboard CRUD for people and 1-5 reference photos.
- [x] Rename/delete people and remove related sighting crops on delete.
- [x] Serve `GET /targets` grouped by person with embeddings.

## Phase 4 - Cameras

- [x] Add `cameras.yaml` loading/saving.
- [x] Support RTSP, integer webcam indexes, file paths, and `mock:` sources.
- [x] Add reconnect with exponential backoff and status transitions.
- [x] Add dashboard camera create/edit/enable/disable routes.
- [x] Hot-reload desktop workers from camera config changes.

## Phase 5 - Alerts and Sightings

- [x] Debounce matches: same person in 2 of last 3 sampled frames.
- [x] Enforce per-person cooldown.
- [x] Store sightings in SQLite and save crops when enabled.
- [x] Add events page with filters and delete-all-for-person.
- [x] Add sighting crop thumbnail route and dashboard thumbnails.
- [x] Preserve privacy invariant: no raw frames or non-match crops persisted.

## Phase 6 - Desktop UI and Polish

- [x] Rebrand all user-facing strings to Sightry.
- [x] Add desktop status badges, dashboard link, settings controls, and embedder indicator.
- [x] Add Start/Stop All controls and match thumbnail popups.
- [x] Update README with setup, models, RTSP examples, and privacy notes.
- [x] Add `docs/SMOKE_TEST.md`.
- [x] Run `pytest`, `ruff check`, and `ruff format --check`.
