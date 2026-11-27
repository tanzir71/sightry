from __future__ import annotations

import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXPECTED = {
    "sightry_backend.events": ["InMemoryEventBus", "event_from_sighting"],
    "sightry_backend.sse": ["format_sse", "stream_events"],
    "sightry_backend.notify.config": ["load_notify_config"],
    "sightry_backend.notify.webhook": ["WebhookSender", "build_body", "sign_body"],
    "sightry_backend.notify.apprise_sender": ["AppriseSender", "format_message"],
    "sightry_backend.notify.notifier": ["Notifier", "build_senders"],
}

ANCHORS = [
    "# @seam:compose",
    "# @seam:after-alert",
    "# @seam:routes",
    "# @seam:lifespan-start",
    "# @seam:lifespan-stop",
]


def test_v02_modules_import_and_expose_their_names():
    for module_name, names in EXPECTED.items():
        module = importlib.import_module(module_name)
        for name in names:
            assert hasattr(module, name), f"{module_name}.{name}"


def test_main_has_every_seam_anchor_exactly_once():
    text = (ROOT / "backend" / "sightry_backend" / "main.py").read_text(encoding="utf-8")
    for anchor in ANCHORS:
        assert text.count(anchor) == 1, anchor


def test_settings_resolve_the_notify_path(tmp_path, monkeypatch):
    from sightry_backend.config import Settings

    monkeypatch.setenv("SIGHTRY_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("SIGHTRY_NOTIFY_PATH", raising=False)
    monkeypatch.delenv("AMBERMESH_NOTIFY_PATH", raising=False)
    assert Settings.from_env(testing=True).notify_config_path == tmp_path / "notify.yaml"


def test_apprise_is_a_declared_dependency():
    assert '"apprise>=1.9.0",' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
