"""Signed JSON webhooks."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from ..contracts import (
    EVENT_HEADER,
    NOTIFY_TIMEOUT_SECONDS,
    SIGNATURE_HEADER,
    SightingEvent,
    WebhookTarget,
)

logger = logging.getLogger("sightry.notify.webhook")


def sign_body(body: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def build_body(event: SightingEvent, attach_thumbnail: bool) -> bytes:
    payload: dict[str, Any] = event.model_dump(mode="json")
    if attach_thumbnail and event.crop_path and Path(event.crop_path).exists():
        payload["thumbnail_jpg_base64"] = base64.b64encode(
            Path(event.crop_path).read_bytes()
        ).decode("ascii")
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


class WebhookSender:
    def __init__(self, target: WebhookTarget, post: Callable[..., Any] | None = None) -> None:
        self.target = target
        self.name = target.name
        self._post = post

    def send(self, event: SightingEvent) -> bool:
        body = build_body(event, self.target.attach_thumbnail)
        headers = {"Content-Type": "application/json", EVENT_HEADER: event.type}
        if self.target.secret:
            headers[SIGNATURE_HEADER] = sign_body(body, self.target.secret)
        post = self._post or httpx.post
        try:
            response = post(
                self.target.url, content=body, headers=headers, timeout=NOTIFY_TIMEOUT_SECONDS
            )
        except Exception:
            logger.exception("webhook %s failed", self.name)
            return False
        return 200 <= response.status_code < 300
