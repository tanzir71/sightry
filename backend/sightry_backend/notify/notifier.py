"""Background delivery of sighting events to every configured sender."""

from __future__ import annotations

import logging
import queue
import threading

from ..contracts import NOTIFIER_QUEUE_SIZE, NotifyConfig, SenderPort, SightingEvent
from .apprise_sender import AppriseSender
from .webhook import WebhookSender

logger = logging.getLogger("sightry.notify")


class Notifier:
    def __init__(self, senders: list[SenderPort]) -> None:
        self.senders = list(senders)
        self.sent = 0
        self.failed = 0
        self._queue: queue.Queue[SightingEvent] = queue.Queue(maxsize=NOTIFIER_QUEUE_SIZE)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def handle(self, event: SightingEvent) -> None:
        if not self.senders:
            return
        try:
            self._queue.put_nowait(event)
        except queue.Full:
            logger.warning("notifier queue full; dropping event %s", event.sighting_id)

    def process_pending(self) -> int:
        processed = 0
        while True:
            try:
                event = self._queue.get_nowait()
            except queue.Empty:
                return processed
            self._deliver(event)
            processed += 1

    def start(self) -> None:
        if not self.senders or (self._thread is not None and self._thread.is_alive()):
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="sightry-notifier", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                event = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue
            self._deliver(event)

    def _deliver(self, event: SightingEvent) -> None:
        for sender in self.senders:
            try:
                ok = sender.send(event)
            except Exception:
                logger.exception("sender %s raised", getattr(sender, "name", "?"))
                ok = False
            if ok:
                self.sent += 1
            else:
                self.failed += 1


def build_senders(config: NotifyConfig) -> list[SenderPort]:
    senders: list[SenderPort] = [AppriseSender(target) for target in config.apprise]
    senders.extend(WebhookSender(target) for target in config.webhooks)
    return senders
