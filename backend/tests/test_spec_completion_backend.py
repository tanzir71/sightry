from __future__ import annotations

import base64
import time
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.cameras import load_cameras
from sightry_backend.config import Settings
from sightry_backend.embedding import create_embedding_provider
from sightry_backend.library import LibraryScanner
from sightry_backend.main import create_app
from sightry_backend.repository import InMemoryRepository


def _settings(tmp_path: Path, *, scan_interval: float = 30.0) -> Settings:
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
        library_scan_interval_seconds=scan_interval,
    )


def _payload(seed: bytes = b"fake-jpg") -> str:
    return base64.b64encode(seed).decode("ascii")


def _create_person(client: TestClient, name: str = "Ada Lovelace") -> str:
    response = client.post(
        "/api/people",
        json={"display_name": name, "face_photo_jpg_base64": _payload(name.encode())},
    )
    assert response.status_code == 201
    return response.json()["person_id"]


def test_dashboard_person_crud_photos_limit_and_crop_cleanup(tmp_path):
    settings = _settings(tmp_path)
    client = TestClient(create_app(settings=settings))
    person_id = _create_person(client)

    for index in range(2, 6):
        response = client.post(
            f"/api/people/{person_id}/photos",
            json={
                "file_name": f"ref-{index}.jpg",
                "face_photo_jpg_base64": _payload(str(index).encode()),
            },
        )
        assert response.status_code == 201

    too_many = client.post(
        f"/api/people/{person_id}/photos",
        json={"file_name": "ref-6.jpg", "face_photo_jpg_base64": _payload(b"six")},
    )
    assert too_many.status_code == 400
    assert "1-5 reference photos" in too_many.json()["detail"]

    photos = client.get(f"/api/people/{person_id}/photos").json()["photos"]
    assert len(photos) == 5
    people_page = client.get("/people").text
    assert 'name="display_name"' in people_page
    assert "Add photo" in people_page
    assert "Rename" in people_page
    assert "Delete person" in people_page
    assert 'type="file"' in people_page
    assert "Delete photo" in people_page

    remove_photo = client.delete(f"/api/people/{person_id}/photos/{photos[0]['photo_id']}")
    assert remove_photo.status_code == 200
    assert len(client.get("/targets").json()["targets"][0]["embeddings"]) == 4

    rename = client.patch(
        f"/api/people/{person_id}",
        json={"display_name": "Ada Byron", "active": True},
    )
    assert rename.status_code == 200
    assert client.get("/targets").json()["targets"][0]["name"] == "Ada Byron"

    alert = client.post(
        "/alerts",
        json={
            "person_id": person_id,
            "camera_id": "front",
            "timestamp": datetime(2026, 7, 8, 12, 30, tzinfo=UTC).isoformat(),
            "score": 0.88,
            "face_crop_jpg_base64": _payload(b"crop"),
            "node_id": "node-1",
        },
    )
    crop_path = Path(alert.json()["crop_path"])
    assert crop_path.exists()

    delete = client.delete(f"/api/people/{person_id}")
    assert delete.status_code == 200
    assert delete.json()["deleted_crop_count"] == 1
    assert not crop_path.exists()
    assert client.get("/targets").json()["targets"] == []


def test_dashboard_accepts_multipart_person_and_photo_uploads(tmp_path):
    settings = _settings(tmp_path)
    client = TestClient(create_app(settings=settings))

    created = client.post(
        "/api/people/upload",
        data={"display_name": "File Person"},
        files={"photo": ("face.jpg", b"file-face", "image/jpeg")},
    )

    assert created.status_code == 201
    person_id = created.json()["person_id"]

    added = client.post(
        f"/api/people/{person_id}/photos/upload",
        data={"file_name": "second.jpg"},
        files={"photo": ("second.jpg", b"second-face", "image/jpeg")},
    )

    assert added.status_code == 201
    assert len(client.get(f"/api/people/{person_id}/photos").json()["photos"]) == 2


def test_events_filter_by_person_camera_and_date_with_thumbnail_route(tmp_path):
    settings = _settings(tmp_path)
    client = TestClient(create_app(settings=settings))
    ada_id = _create_person(client, "Ada")
    grace_id = _create_person(client, "Grace")

    for person_id, camera_id, event_date, score in [
        (ada_id, "front", datetime(2026, 7, 8, 9, tzinfo=UTC), 0.8),
        (ada_id, "back", datetime(2026, 7, 9, 9, tzinfo=UTC), 0.81),
        (grace_id, "front", datetime(2026, 7, 10, 9, tzinfo=UTC), 0.82),
    ]:
        client.post(
            "/alerts",
            json={
                "person_id": person_id,
                "camera_id": camera_id,
                "timestamp": event_date.isoformat(),
                "score": score,
                "face_crop_jpg_base64": _payload(f"{person_id}-{camera_id}".encode()),
            },
        )

    filtered = client.get(
        "/api/sightings",
        params={
            "person_id": ada_id,
            "camera_id": "front",
            "date_from": "2026-07-08",
            "date_to": "2026-07-08",
        },
    ).json()["sightings"]

    assert len(filtered) == 1
    assert filtered[0]["person_id"] == ada_id
    assert filtered[0]["camera_id"] == "front"

    crop_response = client.get(f"/api/sightings/{filtered[0]['sighting_id']}/crop")
    assert crop_response.status_code == 200
    assert crop_response.content == f"{ada_id}-front".encode()

    events_page = client.get("/events").text
    assert "delete all for person" in events_page.lower()
    assert "/api/sightings/" in events_page

    filtered_page = client.get(
        "/events",
        params={
            "person_id": ada_id,
            "camera_id": "front",
            "date_from": "2026-07-08",
            "date_to": "2026-07-08",
        },
    ).text
    assert "front" in filtered_page
    assert "back" not in filtered_page
    assert 'name="date_from"' in filtered_page


def test_camera_dashboard_routes_accept_spec_id_shape_edit_toggle_and_delete(tmp_path):
    settings = _settings(tmp_path)
    client = TestClient(create_app(settings=settings))

    create = client.post(
        "/api/cameras",
        json={
            "id": "front",
            "name": "Front Door",
            "source": "mock:synthetic",
            "enabled": True,
            "sample_every_n": 5,
        },
    )
    assert create.status_code == 201
    assert create.json()["id"] == "front"

    edit = client.patch(
        "/api/cameras/front",
        json={"name": "Lobby", "source": "webcam:0", "enabled": True, "sample_every_n": 2},
    )
    assert edit.status_code == 200
    assert load_cameras(settings.camera_config_path)[0].name == "Lobby"
    cameras_page = client.get("/cameras").text
    assert 'name="source"' in cameras_page
    assert "Enable" in cameras_page
    assert "Disable" in cameras_page
    assert "Delete camera" in cameras_page

    disabled = client.post("/api/cameras/front/enable", json={"enabled": False})
    assert disabled.status_code == 200
    assert disabled.json()["enabled"] is False

    delete = client.delete("/api/cameras/front")
    assert delete.status_code == 200
    assert load_cameras(settings.camera_config_path) == []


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


def test_library_scanner_deduplicates_same_path_when_photo_changes(tmp_path):
    repo = InMemoryRepository()
    provider = create_embedding_provider(embedder="mock", model_dir=tmp_path).provider
    library_dir = tmp_path / "library"
    photo = library_dir / "Ada" / "one.jpg"
    photo.parent.mkdir(parents=True)
    photo.write_bytes(b"first")
    scanner = LibraryScanner(repository=repo, embedding_provider=provider, library_dir=library_dir)

    assert scanner.scan_once().ingested == 1
    photo.write_bytes(b"changed")

    assert scanner.scan_once(force=True).ingested == 1
    assert len(repo.list_active_targets()[0].embeddings) == 1


def test_insightface_fallback_warning_includes_manual_download_url_and_target(tmp_path):
    bundle = create_embedding_provider(embedder="insightface", model_dir=tmp_path / "models")
    if bundle.mode == "mock":
        assert "https://" in (bundle.warning or "")
        assert "buffalo_l" in (bundle.warning or "")
        assert str(tmp_path / "models") in (bundle.warning or "")
