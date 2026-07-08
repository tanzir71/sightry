# SIGHTRY v1 — Local Face-Matching Desktop App (Python)

> **Spec for autonomous agent (Codex) execution** against the existing `../ambermesh` repo. The repo is a working prototype with a **deterministic mock embedding provider**; v1's job is to turn it into a minimal, real, working product: connect security-camera feeds, match faces against a local library the user maintains (manually or via a local dashboard), and alert on matches. **Keep v1 minimal** — resist feature creep; the feature-rich commercial variant is a separate project (see `SPEC-hajira-workforce.md`) and must NOT bleed into this one.

**Branding note:** the product is **Sightry** (sentry + sight). Rebrand all user-facing strings, window titles, dashboard headers, README, and env-var prefix (`SIGHTRY_`, accepting legacy `AMBERMESH_` as fallback) and data dir (`~/.sightry`). Internal Python package names (`ambermesh_backend`, `ambermesh_client`) MAY stay as-is until Phase 6 polish, where they are renamed to `sightry_backend`/`sightry_client` only if the rename keeps the suite green in one commit; otherwise log to BLOCKERS.md and ship with old package names.

---

## 1. What v1 is

A desktop app (single machine, fully local) where the user:

1. Adds camera feeds (RTSP URL, local webcam index, or looped video file).
2. Maintains a **person library**: named people, each with 1–5 reference photos — via a watched folder (`library/<Person Name>/*.jpg`) AND a local web dashboard.
3. Runs the matcher: every camera frame is sampled, faces detected + embedded **locally**, compared against the library; matches above threshold raise an alert (dashboard event + desktop UI log + saved cropped thumbnail).

What v1 is NOT: no cloud, no Supabase requirement, no multi-node orchestration, no user accounts, no attendance/analytics, no liveness detection, no video recording.

### Privacy invariants (already in repo — preserve them)
- Raw frames and video are never written to disk.
- Non-matching faces are discarded in memory immediately; no embedding of passers-by is stored.
- The only persisted imagery: user-provided library photos + cropped JPG of a confirmed match (toggleable off).

---

## 2. Existing code — reuse, don't rewrite

```
ambermesh/
  backend/ambermesh_backend/   FastAPI app, models, repository (in-memory + Supabase), mock embedding, config
  backend/supabase/schema.sql  pgvector schema (keep for later; NOT a v1 dependency)
  client/ambermesh_client/     CustomTkinter dashboard UI, threaded camera ingestion, cosine matching,
                               privacy discard, sync/alert HTTP client, targets.json cache, pipeline controller
```

Keep the architecture (client node ↔ local backend, threaded CameraWorker → frame sampler → inference adapter → cosine match → alert POST). v1 work is: **(a)** real embeddings, **(b)** SQLite persistence, **(c)** library management + dashboard, **(d)** hardening, **(e)** Sightry rebrand. Read every module in both packages before changing anything; extend existing interfaces rather than inventing parallel ones.

---

## 3. Stack (fixed)

| Concern | Choice |
|---|---|
| Language | Python 3.11+ |
| Face detect + embed | **InsightFace `buffalo_l`** via `insightface` + `onnxruntime` (CPU). Detection: SCRFD; recognition: ArcFace 512-d — same dimensionality as the existing mock, so plumbing is unchanged. |
| Video ingestion | OpenCV (`opencv-python-headless` for tests/CI; document `opencv-python` for real desktop use) |
| Backend | FastAPI + uvicorn (existing) |
| Persistence | **SQLite** via `sqlite3`/SQLAlchemy — new `SqliteRepository` implementing the existing repository interface. In-memory repo stays for tests; Supabase repo stays dormant. Embeddings stored as BLOB, cosine computed in NumPy (library sizes are small; no pgvector needed in v1). |
| Desktop UI | CustomTkinter (existing) |
| Dashboard | Server-rendered Jinja2 + htmx + minimal CSS served by the existing FastAPI app at `http://127.0.0.1:8420`. No JS framework, no build step. |
| Tests | pytest + httpx; synthetic image fixtures |
| Packaging | `pyproject.toml` (exists); console scripts `sightry-backend`, `sightry-client` |

---

## 4. v1 Feature Spec

### 4.1 Real embedding provider
- New `InsightFaceProvider` implementing the same interface as the mock (`embed(image) -> np.ndarray[512]`, plus `detect(frame) -> list[FaceBox]`).
- Provider selection by config: `SIGHTRY_EMBEDDER=insightface|mock` (default `insightface` at runtime, **`mock` in tests**).
- Model files resolve from `SIGHTRY_MODEL_DIR` (default `~/.sightry/models`). On startup, if models are missing: attempt download via insightface's fetcher; on failure print exact manual-download instructions (URL + target path) and **fall back to mock with a loud warning banner in UI + dashboard** — the app must still run.
- Matching: cosine similarity, per-person score = max over that person's reference embeddings. Default threshold 0.45 (ArcFace-scale, NOT the mock's 0.7 — make threshold a config + settings slider, range 0.3–0.7). A match requires the same person across 2 of the last 3 sampled frames (debounce) before alerting; then a per-person cooldown (default 60 s) suppresses duplicate alerts.

### 4.2 Person library
- Canonical store: SQLite (`people`, `reference_photos`, `embeddings` tables).
- **Watched folder**: `library/<Person Name>/photo.jpg` — a sync command + background scan (every 30 s, mtime-based) ingests new/changed photos: detect exactly one face, embed, store; photos with 0 or >1 faces are skipped and logged with reason.
- **Dashboard CRUD**: add person (name + photo upload), add/remove photos, delete person (removes embeddings + past sighting crops), rename.
- Existing `targets.json` client cache remains the transport between backend and matcher (backend serves `GET /targets` with `{person_id, name, embeddings[]}`).

### 4.3 Cameras
- Config file `cameras.yaml`: `{id, name, source (rtsp url | int webcam index | file path), enabled, sample_every_n (default 5)}` — plus dashboard page to add/edit/enable/disable (writes the same file, hot-reloads workers).
- CameraWorker (exists): add automatic reconnect with exponential backoff (2 s → 60 s cap), a per-camera status (CONNECTING/LIVE/RETRYING/DISABLED) surfaced in both UIs, and a `mock:` source type that generates synthetic frames (exists — keep, it's the test workhorse).

### 4.4 Alerts & sightings
- On confirmed match: POST `/alerts` (exists) with person_id, camera_id, ts, score, cropped JPG → stored in SQLite (`sightings`), crop saved under `~/.sightry/sightings/` (config toggle `store_crops: true`).
- Dashboard: **Events** page — reverse-chron list (person, camera, time, score, thumbnail), filter by person/camera/date, "delete all for person" button.
- Desktop UI: existing status log gains alert rows with thumbnail popups; optional OS notification via `plyer` (wrap in try/except — if plyer breaks, log and continue).

### 4.5 Desktop client (CustomTkinter — keep dark dashboard style)
Feed grid (exists) + per-feed status badge + live "last match" strip + Start/Stop All + link-out button to the web dashboard + settings pane (threshold slider, cooldown, crop-storage toggle, embedder indicator showing REAL vs MOCK).

---

## 5. Phases & Gates

| # | Phase | Gate |
|---|---|---|
| 0 | Read repo, write `TASKS.md`, get existing test suite green as-is | `pytest` green on both packages |
| 1 | SQLite repository + migrations (simple `schema_version` pragma) + swap backend default to SQLite | Repo contract tests pass for in-memory AND sqlite implementations (parametrized fixture) |
| 2 | InsightFaceProvider + provider selection + graceful mock fallback | Unit tests with mock; an integration test marked `@pytest.mark.realmodel` (skipped when models absent) proving two photos of same synthetic face match |
| 3 | Library: watched-folder ingestion + dashboard CRUD | pytest: folder scan ingests/skips correctly; httpx tests for CRUD routes; dashboard renders |
| 4 | Cameras: yaml config, reconnect/backoff, status surface, dashboard page | Tests with `mock:` cameras: worker recovers from injected failure; status transitions correct |
| 5 | Alerts pipeline end-to-end: debounce, cooldown, sightings store, events page | E2E test: mock camera emitting a library face → exactly one alert within cooldown window |
| 6 | Desktop UI wiring + settings + Sightry rebrand + polish; README rewrite (setup, model download, RTSP examples) | Full suite green; `ruff check` + `ruff format --check` clean; manual-run checklist written to `docs/SMOKE_TEST.md` |

Commit per green gate: `phase(N): <name> green`.

---

## 6. Sandbox & Blocker Playbook

1. **Model download blocked (likely).** insightface pulls ~300 MB from a CDN on first use. NEVER make tests depend on it. All tests default to mock provider. Real-model test is opt-in (`-m realmodel`). If runtime download fails, the fallback banner path (§4.1) IS the handled case — implement it early and move on.
2. **`insightface` pip install may fail** (compiles Cython, needs numpy pinned). Order: `pip install numpy onnxruntime` first, then `insightface --no-build-isolation`. If it still fails in the sandbox: implement `InsightFaceProvider` against the documented API, guard the import (`try: import insightface`), keep tests on mock, note in BLOCKERS.md — code must be import-safe on machines without the package.
3. **No display in sandbox.** CustomTkinter cannot open windows headlessly. Structure client so ALL logic (pipeline, matching, state) is testable without instantiating Tk (the repo already separates `ui.py` from `node.py` — preserve that). UI smoke: only attempt `tkinter.Tk()` in a test if `DISPLAY`/Windows session exists; otherwise skip with reason `SANDBOX-HEADLESS`.
4. **No real cameras.** `mock:` source + video-file source using generated fixtures: create tiny test videos with OpenCV (`VideoWriter`, 32×32 synthetic frames) inside test setup — never commit binary fixtures.
5. **OpenCV in sandbox:** use `opencv-python-headless` in dev requirements. If GUI opencv is accidentally installed and imports fail on missing libGL: `apt-get install -y libgl1` or switch to headless.
6. **Port conflicts:** backend binds `127.0.0.1:8420`; tests always bind port 0.
7. **pip flags:** in this sandbox use `pip install --break-system-packages`.
8. **Windows target reminder:** final app runs on the user's Windows desktop — use `pathlib` everywhere, no POSIX-only calls, `~/.sightry` via `Path.home()`.

## 7. Autonomy Rules

Same protocol as the other specs: never ask the user; decide by (spec spirit → simpler → more testable) and log to `docs/DECISIONS.md`; never idle — after 3 failed attempts on a blocker, write BLOCKERS.md and take the next task; keep the suite green (revert after 2 failed fix attempts); maintain `TASKS.md` as the loop's source of truth (expand §5 into ≤1 h checkboxes on first run, check off with commit hashes).

**Scope guard:** if you find yourself building reports, schedules, zones, multi-user auth, or analytics — stop; that belongs to Hajira (`SPEC-hajira-workforce.md`), not Sightry v1.
