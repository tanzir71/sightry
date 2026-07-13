# Sightry

[Website](https://sightry-local.vercel.app/) · [Synthetic camera demo](https://sightry-local.vercel.app/demo)

Sightry is a local-first desktop face-matching app for a single Windows machine. It keeps a local person library, samples camera feeds, matches faces locally, and stores alert events in SQLite.

Typical use: "tell me when a person from my reference library appears on one of my cameras" — with all recognition happening on your own PC. No cloud service ever sees a frame.

## Architecture

Two local processes and one privacy rule:

```
 RTSP cams / webcam / video files / mock:synthetic
                 │  frames (in memory only — never written to disk)
                 ▼
┌───────────────────────────────┐        ┌────────────────────────────────┐
│  sightry-client (desktop node) │        │  sightry_backend (FastAPI)      │
│  camera workers (hot-reload    │ ◄───── │  dashboard at 127.0.0.1:8420    │
│  on cameras.yaml change)       │ GET    │  CRUD: people, photos, cameras, │
│  face embedding:               │ /targets│  events                        │
│   InsightFace (buffalo_l)      │        │  library folder scanner (30 s)  │
│   or deterministic mock        │ ─────► │  SQLite at ~/.sightry/          │
│  2-of-3 frame debounce +       │ alerts │  sightings + optional cropped   │
│  per-person cooldown           │        │  match thumbnails               │
└───────────────────────────────┘        └────────────────────────────────┘
                                              ▲
                     library/<Person Name>/*.jpg  (your reference photos)
```

The privacy rule: raw frames and video are never persisted; non-matching faces are discarded in memory. The only stored imagery is your own library photos and, if enabled, cropped thumbnails of confirmed matches. Matching quality knobs (threshold, debounce, cooldown) are environment variables listed below.

## What It Does

- Adds cameras from RTSP URLs, webcam indexes, video files, or `mock:synthetic`.
- Maintains `library/<Person Name>/*.jpg` reference photos.
- Scans the library folder in the background every 30 seconds by default.
- Serves a local FastAPI dashboard at `http://127.0.0.1:8420`.
- Provides dashboard CRUD for people, reference photos, cameras, and event cleanup.
- Syncs local targets to the desktop matcher through `GET /targets`.
- Hot-reloads desktop camera workers when `cameras.yaml` changes.
- Debounces alerts so a person must match in 2 of the last 3 sampled frames.
- Enforces a per-person alert cooldown.
- Stores sightings and optional cropped match thumbnails under `~/.sightry`.

## Privacy Boundary

Raw frames and video are never written to disk. Non-matching faces are discarded in memory. Persisted imagery is limited to user-provided library photos and, when enabled, cropped thumbnails for confirmed matches.

## Install

```powershell
python -m pip install -e ".[dev]"
```

For real embeddings, install InsightFace dependencies separately:

```powershell
python -m pip install numpy onnxruntime
python -m pip install insightface --no-build-isolation
```

If InsightFace or the `buffalo_l` model cannot load, Sightry falls back to the deterministic mock embedder and shows a warning in the API/dashboard.

Manual model download target:

```powershell
# Download buffalo_l.zip from:
# https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip
# Extract it under:
$env:SIGHTRY_MODEL_DIR="$HOME\.sightry\models"
```

## Run

Start the backend:

```powershell
$env:SIGHTRY_EMBEDDER="mock"
python -m sightry_backend
```

Run the desktop node:

```powershell
$env:SIGHTRY_EMBEDDER="mock"
sightry-client --camera mock:synthetic
```

Useful camera source examples:

```powershell
sightry-client --camera webcam:0
sightry-client --camera mock:file:C:/path/to/video.mp4
sightry-client --camera rtsp://user:pass@camera.local/stream
```

## Configuration

Sightry reads `SIGHTRY_*` environment variables and accepts legacy `AMBERMESH_*` fallbacks.

- `SIGHTRY_DATA_DIR`, default `~/.sightry`
- `SIGHTRY_DATABASE_PATH`, default `~/.sightry/sightry.sqlite3`
- `SIGHTRY_LIBRARY_DIR`, default `~/.sightry/library`
- `SIGHTRY_CAMERAS_PATH`, default `~/.sightry/cameras.yaml`
- `SIGHTRY_MODEL_DIR`, default `~/.sightry/models`
- `SIGHTRY_EMBEDDER`, `insightface` or `mock`
- `SIGHTRY_MATCH_THRESHOLD`, default `0.45`
- `SIGHTRY_COOLDOWN_SECONDS`, default `60`
- `SIGHTRY_STORE_CROPS`, default `true`
- `SIGHTRY_LIBRARY_SCAN_INTERVAL_SECONDS`, default `30`

## Dashboard API

- `POST /api/people`, `PATCH /api/people/{person_id}`, `DELETE /api/people/{person_id}`
- `GET /api/people/{person_id}/photos`, `POST /api/people/{person_id}/photos`, `DELETE /api/people/{person_id}/photos/{photo_id}`
- `GET /api/cameras`, `POST /api/cameras`, `PATCH /api/cameras/{camera_id}`, `POST /api/cameras/{camera_id}/enable`, `DELETE /api/cameras/{camera_id}`
- `GET /api/sightings?person_id=&camera_id=&date_from=&date_to=`
- `GET /api/sightings/{sighting_id}/crop`
- `POST /api/people/{person_id}/sightings/delete`
- `POST /api/library/scan`

## Verify

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```
