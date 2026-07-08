# Sightry

Sightry is a local-first desktop face-matching app for a single Windows machine. It keeps a local person library, samples camera feeds, matches faces locally, and stores alert events in SQLite.

## What It Does

- Adds cameras from RTSP URLs, webcam indexes, video files, or `mock:synthetic`.
- Maintains `library/<Person Name>/*.jpg` reference photos.
- Serves a local FastAPI dashboard at `http://127.0.0.1:8420`.
- Syncs local targets to the desktop matcher through `GET /targets`.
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

## Verify

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

