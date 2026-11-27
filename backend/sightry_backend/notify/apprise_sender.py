"""Apprise notifications. Implemented by card T007."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..contracts import AppriseTarget, SightingEvent


def format_message(event: SightingEvent) -> tuple[str, str]:
    raise NotImplementedError("T007")


class AppriseSender:
    def __init__(self, target: AppriseTarget, factory: Callable[[], Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._factory = factory

    def send(self, event: SightingEvent) -> bool:
        raise NotImplementedError("T007")
