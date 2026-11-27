"""Sightry v0.2 integration contracts.

Every shared name of the event bus, the SSE stream and the notification layer lives here.
Cards import from this module and never redefine these names. Do not edit in a card.
"""

from __future__ import annotations

import queue
from collections.abc import Callable
from typing import Protocol

from pydantic import BaseModel, Field, field_validator

# ---------------------------------------------------------------- constants

EVENT_TYPE_SIGHTING = "sighting"
SSE_ROUTE = "/api/events/stream"
SSE_MEDIA_TYPE = "text/event-stream"
SSE_KEEPALIVE = ": keep-alive\n\n"
SSE_KEEPALIVE_SECONDS = 15.0
SUBSCRIBER_QUEUE_SIZE = 100
NOTIFIER_QUEUE_SIZE = 200
NOTIFY_FILE_NAME = "notify.yaml"
NOTIFY_TIMEOUT_SECONDS = 5.0
SIGNATURE_HEADER = "X-Sightry-Signature"
EVENT_HEADER = "X-Sightry-Event"
NOTIFICATION_TITLE = "Sightry"


# ---------------------------------------------------------------- event


class SightingEvent(BaseModel):
    """One confirmed sighting, as published on the event bus.

    JSON form (SSE data line and webhook body) is `model_dump_json()`, which never includes
    `crop_path` because the field is excluded.
    """

    type: str = EVENT_TYPE_SIGHTING
    sighting_id: str
    person_id: str
    person_name: str
    camera_id: str
    score: float = Field(ge=0.0, le=1.0)
    timestamp: str  # ISO 8601 string, exactly Sighting.timestamp.isoformat()
    has_crop: bool = False
    crop_path: str | None = Field(default=None, exclude=True)


Listener = Callable[[SightingEvent], None]


class EventBusPort(Protocol):
    """In-process publish/subscribe for SightingEvent. Implemented by events.InMemoryEventBus."""

    def publish(self, event: SightingEvent) -> int:
        """Deliver to every subscriber queue (dropping when a queue is full) and call every
        listener. Return the number of subscriber queues that received the event."""
        ...

    def subscribe(self) -> queue.Queue[SightingEvent]:
        """Create, register and return a new queue with maxsize SUBSCRIBER_QUEUE_SIZE."""
        ...

    def unsubscribe(self, subscriber: queue.Queue[SightingEvent]) -> None:
        """Remove the queue. Unknown queues are ignored."""
        ...

    def add_listener(self, listener: Listener) -> None:
        """Register a callback that publish() calls synchronously. Listeners must not block."""
        ...


# ---------------------------------------------------------------- notification config


class AppriseTarget(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1)
    attach_thumbnail: bool = False


class WebhookTarget(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1)
    secret: str = ""
    attach_thumbnail: bool = False

    @field_validator("url")
    @classmethod
    def url_is_http(cls, value: str) -> str:
        if not (value.startswith("http://") or value.startswith("https://")):
            raise ValueError("webhook url must start with http:// or https://")
        return value


class NotifyConfig(BaseModel):
    """Contents of <data_dir>/notify.yaml. A missing file means an empty config."""

    apprise: list[AppriseTarget] = Field(default_factory=list)
    webhooks: list[WebhookTarget] = Field(default_factory=list)


class SenderPort(Protocol):
    """One notification destination. Implemented by WebhookSender and AppriseSender."""

    name: str

    def send(self, event: SightingEvent) -> bool:
        """Deliver the event. Return True on success, False on any failure. Never raise."""
        ...
