# Sightry Smoke Test

1. Install dependencies with `python -m pip install -e ".[dev]"`.
2. Start the backend with `$env:SIGHTRY_EMBEDDER="mock"; python -m sightry_backend`.
3. Open `http://127.0.0.1:8420` and confirm the Sightry dashboard renders.
4. Create a person through `POST /api/people` or by placing a JPG under `~/.sightry/library/<Person Name>/`.
5. Trigger a library scan with `POST /api/library/scan`.
6. Confirm `GET /targets` returns the person name and embeddings.
7. Add a mock camera with `POST /api/cameras` using source `mock:synthetic`.
8. Start the desktop node with `sightry-client --camera mock:synthetic`.
9. Confirm the desktop feed status changes from `CONNECTING` to `LIVE`.
10. Confirm match events appear once debounce is satisfied and are suppressed during cooldown.
11. Confirm `GET /api/sightings` lists the alert and the cropped thumbnail path exists when crop storage is enabled.
12. Stop the desktop node and backend; confirm no raw frame or video files were written.

