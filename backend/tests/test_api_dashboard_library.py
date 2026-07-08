from __future__ import annotations

import base64
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.embedding import FaceBox
from sightry_backend.library import LibraryScanner
from sightry_backend.main import create_app
from sightry_backend.repository import InMemoryRepository


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        data_dir=tmp_path,
        database_path=tmp_path / "sightry.sqlite3",
        library_dir=tmp_path / "library",
        sightings_dir=tmp_path / "sightings",
        camera_config_path=tmp_path / "cameras.yaml",
        repository_mode="sqlite",
        embedder="mock",
        model_dir=tmp_path / "models",
        host="127.0.0.1",
        port=8420,
        match_threshold=0.45,
        cooldown_seconds=60,
        store_crops=True,
    )


def _jpg_payload() -> str:
    return base64.b64encode(b"fake-jpg").decode("ascii")


def test_health_dashboard_people_targets_cameras_and_events(tmp_path):
    settings = _settings(tmp_path)
    client = TestClient(create_app(settings=settings))

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["app"] == "Sightry"
    assert health.json()["repository"] == "sqlite"

    create_person = client.post(
        "/api/people",
        json={"display_name": "Ada Lovelace", "face_photo_jpg_base64": _jpg_payload()},
    )
    assert create_person.status_code == 201
    person_id = create_person.json()["person_id"]

    targets = client.get("/targets").json()["targets"]
    assert targets[0]["person_id"] == person_id
    assert targets[0]["name"] == "Ada Lovelace"
    assert len(targets[0]["embeddings"]) == 1

    camera = client.post(
        "/api/cameras",
        json={
            "camera_id": "front",
            "name": "Front Door",
            "source": "mock:synthetic",
            "enabled": True,
            "sample_every_n": 2,
        },
    )
    assert camera.status_code == 201
    assert settings.camera_config_path.exists()
    assert client.get("/api/cameras").json()["cameras"][0]["name"] == "Front Door"

    alert = client.post(
        "/alerts",
        json={
            "person_id": person_id,
            "camera_id": "front",
            "timestamp": datetime(2026, 7, 8, 12, 30, tzinfo=UTC).isoformat(),
            "score": 0.88,
            "face_crop_jpg_base64": _jpg_payload(),
            "node_id": "node-1",
        },
    )
    assert alert.status_code == 201
    assert Path(alert.json()["crop_path"]).exists()

    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert "Sightry" in dashboard.text
    assert "Events" in dashboard.text
    assert "Ada Lovelace" in client.get("/people").text
    assert "front" in client.get("/events").text

    deleted = client.post(f"/api/people/{person_id}/sightings/delete")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] == 1
    assert client.get("/api/sightings").json()["sightings"] == []


class NoFaceProvider:
    def detect_image_bytes(self, image_bytes: bytes):
        return []


class MultiFaceProvider:
    def detect_image_bytes(self, image_bytes: bytes):
        return [
            FaceBox(bbox=(0, 0, 10, 10), crop_jpg=b"a", embedding=[1.0] * 512),
            FaceBox(bbox=(10, 10, 10, 10), crop_jpg=b"b", embedding=[0.0] * 512),
        ]


def test_library_scanner_ingests_one_face_and_skips_invalid_photos(tmp_path):
    repo = InMemoryRepository()
    library_dir = tmp_path / "library"
    photo_path = library_dir / "Grace Hopper" / "one.jpg"
    photo_path.parent.mkdir(parents=True)
    photo_path.write_bytes(b"face")

    scanner = LibraryScanner(
        repository=repo,
        embedding_provider=create_app(settings=_settings(tmp_path)).state.embedding_provider,
        library_dir=library_dir,
    )

    result = scanner.scan_once()

    assert result.ingested == 1
    assert repo.list_people()[0].display_name == "Grace Hopper"

    skipped_path = library_dir / "Bad Photo" / "zero.jpg"
    skipped_path.parent.mkdir(parents=True)
    skipped_path.write_bytes(b"not-a-face")
    scanner = LibraryScanner(
        repository=repo,
        embedding_provider=NoFaceProvider(),
        library_dir=library_dir,
    )

    skipped = scanner.scan_once()

    assert skipped.skipped >= 1
    assert any("0 faces" in entry.reason for entry in skipped.entries if entry.status == "skipped")

    scanner = LibraryScanner(
        repository=repo,
        embedding_provider=MultiFaceProvider(),
        library_dir=library_dir,
    )
    multi = scanner.scan_once(force=True)

    assert any(">1 faces" in entry.reason for entry in multi.entries if entry.status == "skipped")
