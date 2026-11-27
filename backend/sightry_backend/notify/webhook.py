"""Signed JSON webhooks. Implemented by card T006."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..contracts import SightingEvent, WebhookTarget


def sign_body(body: bytes, secret: str) -> str:
    raise NotImplementedError("T006")


def build_body(event: SightingEvent, attach_thumbnail: bool) -> bytes:
    raise NotImplementedError("T006")


class WebhookSender:
    def __init__(self, target: WebhookTarget, post: Callable[..., Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._post = post

    def send(self, event: SightingEvent) -> bool:
        raise NotImplementedError("T006")
