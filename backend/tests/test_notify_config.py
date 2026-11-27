from __future__ import annotations

import pytest
from sightry_backend.contracts import NotifyConfig
from sightry_backend.notify.config import load_notify_config


def test_missing_file_gives_an_empty_config(tmp_path):
    assert load_notify_config(tmp_path / "notify.yaml") == NotifyConfig()


def test_empty_file_gives_an_empty_config(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("", encoding="utf-8")
    assert load_notify_config(path) == NotifyConfig()


def test_reads_apprise_and_webhook_targets(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text(
        "apprise:\n"
        "  - name: phone\n"
        "    url: ntfy://ntfy.local/sightry\n"
        "webhooks:\n"
        "  - name: n8n\n"
        "    url: http://n8n.local/webhook/sightry\n"
        "    secret: s3cret\n"
        "    attach_thumbnail: true\n",
        encoding="utf-8",
    )
    config = load_notify_config(path)
    assert [t.name for t in config.apprise] == ["phone"]
    assert config.apprise[0].attach_thumbnail is False
    assert config.webhooks[0].secret == "s3cret"
    assert config.webhooks[0].attach_thumbnail is True


def test_rejects_a_webhook_without_http_scheme(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("webhooks:\n  - name: bad\n    url: ftp://x\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_notify_config(path)


def test_rejects_a_file_that_is_not_a_mapping(tmp_path):
    path = tmp_path / "notify.yaml"
    path.write_text("- just\n- a list\n", encoding="utf-8")
    with pytest.raises(ValueError, match="must contain a mapping"):
        load_notify_config(path)
