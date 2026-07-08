# Sightry Smoke Test

1. Install dependencies with `python -m pip install -e ".[dev]"`.
2. Start the backend with `$env:SIGHTRY_EMBEDDER="mock"; python -m sightry_backend`.
3. Open `http://127.0.0.1:8420` and confirm the Sightry dashboard renders.
4. Open `/people`, create a person, add up to five photos, rename the person, and confirm the sixth photo is rejected.
5. Place a JPG under `~/.sightry/library/<Person Name>/` and confirm the background scan or `POST /api/library/scan` ingests it once per path.
6. Confirm `GET /targets` returns the person name and grouped embeddings.
7. Open `/cameras`, add a mock camera with source `mock:synthetic`, edit it, disable it, then enable it.
8. Start the desktop node with `sightry-client --camera mock:synthetic`.
9. Confirm the desktop feed status changes from `CONNECTING` to `LIVE`, and Start/Stop All controls work.
10. Edit `~/.sightry/cameras.yaml` and confirm the desktop worker reloads without restarting the app.
11. Confirm match events appear once debounce is satisfied, show thumbnail popups, and are suppressed during cooldown.
12. Open `/events`, filter by person/camera/date, open a crop thumbnail, and use "delete all for person".
13. Stop the desktop node and backend; confirm no raw frame or video files were written.
