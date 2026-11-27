from __future__ import annotations

import base64
import json

from sightry_backend.contracts import SightingEvent, WebhookTarget
from sightry_backend.notify.webhook import WebhookSender, build_body, sign_body


class _Response:
    def __init__(self, status_code: int) -> None:
        self.status_code = status_code


def _event(crop_path: str | None = None) -> SightingEvent:
    return SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.86,
        timestamp="2026-11-28T08:24:00+00:00",
        has_crop=crop_path is not None,
        crop_path=crop_path,
    )


def test_sign_body_matches_a_known_hmac_sha256_vector():
    assert sign_body(b"hello", "key") == (
        "sha256=9307b3b915efb5171ff14d8cb55fbcc798c6c0ef1456d66ded1a6aa723a58b7b"
    )


def test_build_body_is_compact_sorted_json_without_crop_path():
    body = build_body(_event("/nope.jpg"), attach_thumbnail=False)
    assert body.startswith(b'{"camera_id":"front_door",')
    assert b" " not in body.replace(b"Ada", b"")
    assert b"crop_path" not in body
    assert b"thumbnail" not in body


def test_build_body_attaches_the_crop_only_when_asked_and_present(tmp_path):
    crop = tmp_path / "crop.jpg"
    crop.write_bytes(b"jpg-bytes")
    data = json.loads(build_body(_event(str(crop)), attach_thumbnail=True))
    assert base64.b64decode(data["thumbnail_jpg_base64"]) == b"jpg-bytes"
    missing = json.loads(build_body(_event(str(tmp_path / "gone.jpg")), attach_thumbnail=True))
    assert "thumbnail_jpg_base64" not in missing


def test_send_posts_signed_json_and_reports_success():
    calls = []

    def post(url, content, headers, timeout):
        calls.append((url, content, headers, timeout))
        return _Response(204)

    target = WebhookTarget(name="n8n", url="http://n8n.local/hook", secret="key")
    assert WebhookSender(target, post=post).send(_event()) is True
    url, content, headers, timeout = calls[0]
    assert url == "http://n8n.local/hook"
    assert headers["Content-Type"] == "application/json"
    assert headers["X-Sightry-Event"] == "sighting"
    assert headers["X-Sightry-Signature"] == sign_body(content, "key")
    assert timeout == 5.0


def test_send_without_secret_has_no_signature_header():
    seen = {}

    def post(url, content, headers, timeout):
        seen.update(headers)
        return _Response(200)

    WebhookSender(WebhookTarget(name="x", url="https://x.test"), post=post).send(_event())
    assert "X-Sightry-Signature" not in seen


def test_send_returns_false_on_error_status_or_exception():
    target = WebhookTarget(name="x", url="https://x.test")
    assert WebhookSender(target, post=lambda *a, **k: _Response(500)).send(_event()) is False

    def boom(*args, **kwargs):
        raise OSError("down")

    assert WebhookSender(target, post=boom).send(_event()) is False
