"""Load <data_dir>/notify.yaml into a NotifyConfig."""

from __future__ import annotations

from pathlib import Path

import yaml

from ..contracts import NotifyConfig


def load_notify_config(path: Path) -> NotifyConfig:
    if not path.exists():
        return NotifyConfig()
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data is None:
        return NotifyConfig()
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a mapping with 'apprise' and 'webhooks' lists")
    return NotifyConfig.model_validate(data)
