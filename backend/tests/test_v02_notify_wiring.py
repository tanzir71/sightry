from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from sightry_backend.config import Settings
from sightry_backend.main import create_app
from sightry_backend.models import PersonCreate
from sightry_backend.notify import webhook
from sightry_backend.notify.webhook import sign_body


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


class _Response:
    status_code = 200


def _alert(person_id: str) -> dict:
    return {
        "person_id": person_id,
        "camera_id": "front_door",
        "timestamp": "2026-11-28T08:24:00+00:00",
        "score": 0.86,
        "face_crop_jpg_base64": "eA==",
    }


def test_an_alert_is_sent_to_the_configured_webhook(tmp_path, monkeypatch):
    (tmp_path / "notify.yaml").write_text(
        "webhooks:\n  - name: n8n\n    url: http://n8n.local/hook\n    secret: key\n",
        encoding="utf-8",
    )
    calls = []

    def fake_post(url, content, headers, timeout):
        calls.append((url, content, headers))
        return _Response()

    monkeypatch.setattr(webhook.httpx, "post", fake_post)
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    person = app.state.repository.create_person(PersonCreate(display_name="Ada"))
    client.post("/alerts", json=_alert(person.person_id))
    assert app.state.notifier.process_pending() == 1
    url, content, headers = calls[0]
    assert url == "http://n8n.local/hook"
    assert b'"person_name":"Ada"' in content
    assert headers["X-Sightry-Signature"] == sign_body(content, "key")


def test_a_broken_notify_file_is_ignored_with_a_warning(tmp_path):
    (tmp_path / "notify.yaml").write_text("- not a mapping\n", encoding="utf-8")
    app = create_app(settings=_settings(tmp_path))
    assert app.state.notifier.senders == []
    assert app.state.notify_warning.startswith("notify.yaml ignored:")


def test_without_a_notify_file_nothing_is_queued(tmp_path):
    app = create_app(settings=_settings(tmp_path))
    client = TestClient(app)
    client.post("/alerts", json=_alert("ghost"))
    assert app.state.notifier.process_pending() == 0
