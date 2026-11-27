"""Apprise notifications (ntfy, Gotify, Pushover, Telegram, Discord, email, ...)."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..contracts import NOTIFICATION_TITLE, AppriseTarget, SightingEvent

logger = logging.getLogger("sightry.notify.apprise")


def format_message(event: SightingEvent) -> tuple[str, str]:
    body = f"{event.person_name} seen at {event.camera_id} · score {event.score:.2f}"
    return NOTIFICATION_TITLE, body


def _default_factory() -> Any:
    import apprise

    return apprise.Apprise()


class AppriseSender:
    def __init__(self, target: AppriseTarget, factory: Callable[[], Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._factory = factory

    def send(self, event: SightingEvent) -> bool:
        factory = self._factory or _default_factory
        attach = None
        if self.target.attach_thumbnail and event.crop_path and Path(event.crop_path).exists():
            attach = event.crop_path
        title, body = format_message(event)
        try:
            client = factory()
            client.add(self.target.url)
            return bool(client.notify(title=title, body=body, attach=attach))
        except Exception:
            logger.exception("apprise target %s failed", self.name)
            return False
