from __future__ import annotations

import base64
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.main import create_app
from sightry_backend.models import PersonCreate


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


def test_posting_an_alert_publishes_a_sighting_event_with_the_person_name(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    person = app.state.repository.create_person(PersonCreate(display_name="Ada"))
    subscriber = app.state.event_bus.subscribe()
    response = client.post(
        "/alerts",
        json={
            "person_id": person.person_id,
            "camera_id": "front_door",
            "timestamp": "2026-11-28T08:24:00+00:00",
            "score": 0.86,
            "face_crop_jpg_base64": base64.b64encode(b"jpg").decode("ascii"),
        },
    )
    assert response.status_code == 201
    event = subscriber.get(timeout=1.0)
    assert event.sighting_id == response.json()["sighting_id"]
    assert event.person_name == "Ada"
    assert event.camera_id == "front_door"
    assert event.has_crop is False


def test_an_alert_for_an_unknown_person_uses_the_id_as_name(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    subscriber = app.state.event_bus.subscribe()
    client.post(
        "/alerts",
        json={
            "person_id": "ghost",
            "camera_id": "hall",
            "timestamp": "2026-11-28T08:24:00+00:00",
            "score": 0.5,
            "face_crop_jpg_base64": "eA==",
        },
    )
    assert subscriber.get(timeout=1.0).person_name == "ghost"
