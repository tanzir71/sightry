"""Load <data_dir>/notify.yaml into a NotifyConfig. Implemented by card T005."""

from __future__ import annotations

from pathlib import Path

from ..contracts import NotifyConfig


def load_notify_config(path: Path) -> NotifyConfig:
    raise NotImplementedError("T005")
