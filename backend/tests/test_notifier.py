from __future__ import annotations

import time

from sightry_backend.contracts import (
    AppriseTarget,
    NotifyConfig,
    SightingEvent,
    WebhookTarget,
)
from sightry_backend.notify.apprise_sender import AppriseSender
from sightry_backend.notify.notifier import Notifier, build_senders
from sightry_backend.notify.webhook import WebhookSender


def _event(n: int = 1) -> SightingEvent:
    return SightingEvent(
        sighting_id=f"s{n}",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.5,
        timestamp="2026-11-28T08:24:00+00:00",
    )


class _Recorder:
    def __init__(self, name: str, ok: bool = True, raises: bool = False) -> None:
        self.name = name
        self.ok = ok
        self.raises = raises
        self.events: list[str] = []

    def send(self, event: SightingEvent) -> bool:
        self.events.append(event.sighting_id)
        if self.raises:
            raise RuntimeError("boom")
        return self.ok


def test_process_pending_delivers_each_event_to_every_sender():
    a, b = _Recorder("a"), _Recorder("b")
    notifier = Notifier([a, b])
    notifier.handle(_event(1))
    notifier.handle(_event(2))
    assert notifier.process_pending() == 2
    assert a.events == ["s1", "s2"]
    assert b.events == ["s1", "s2"]
    assert notifier.sent == 4


def test_a_failing_sender_is_counted_and_does_not_stop_the_others():
    bad, good = _Recorder("bad", raises=True), _Recorder("good")
    notifier = Notifier([bad, good])
    notifier.handle(_event())
    notifier.process_pending()
    assert good.events == ["s1"]
    assert (notifier.sent, notifier.failed) == (1, 1)


def test_handle_without_senders_queues_nothing():
    notifier = Notifier([])
    notifier.handle(_event())
    assert notifier.process_pending() == 0


def test_started_notifier_delivers_in_the_background_and_stops():
    recorder = _Recorder("a")
    notifier = Notifier([recorder])
    notifier.start()
    notifier.handle(_event(9))
    deadline = time.monotonic() + 2.0
    while not recorder.events and time.monotonic() < deadline:
        time.sleep(0.02)
    notifier.stop()
    assert recorder.events == ["s9"]


def test_build_senders_makes_apprise_then_webhook_senders():
    config = NotifyConfig(
        apprise=[AppriseTarget(name="phone", url="ntfy://h/t")],
        webhooks=[WebhookTarget(name="n8n", url="http://n8n.local/hook")],
    )
    senders = build_senders(config)
    assert [type(s) for s in senders] == [AppriseSender, WebhookSender]
    assert [s.name for s in senders] == ["phone", "n8n"]
