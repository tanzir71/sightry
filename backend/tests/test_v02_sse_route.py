from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.contracts import SSE_ROUTE, SightingEvent
from sightry_backend.main import create_app


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        data_dir=tmp_path,
        database_path=tmp_path / "sightry.sqlite3",
        library_dir=tmp_path / "library",
        sightings_dir=tmp_path / "sightings",
        camera_config_path=tmp_path / "cameras.yaml",
        repository_mode="memory",
        embedder="mock",
        model_dir=tmp_path / "models",
        host="127.0.0.1",
        port=8420,
        match_threshold=0.45,
        cooldown_seconds=60,
        store_crops=False,
    )


def test_event_stream_delivers_a_published_event_as_sse(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    event = SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.86,
        timestamp="2026-11-28T08:24:00+00:00",
    )
    done = threading.Event()

    def publish_until_done() -> None:
        deadline = time.monotonic() + 5.0
        while not done.is_set() and time.monotonic() < deadline:
            app.state.event_bus.publish(event)
            time.sleep(0.05)

    worker = threading.Thread(target=publish_until_done, daemon=True)
    worker.start()
    with client.stream("GET", f"{SSE_ROUTE}?limit=1") as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        body = "".join(response.iter_text())
    done.set()
    worker.join(timeout=2.0)
    assert body.startswith(": keep-alive\n\n")
    data_line = next(line for line in body.splitlines() if line.startswith("data: "))
    assert json.loads(data_line[len("data: ") :])["person_name"] == "Ada"
    assert "event: sighting" in body
