from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from .api import BackendClient
from .cache import TargetCache
from .camera import CameraConfig, CameraStatus, FramePacket, RTSPManager
from .inference import LocalInferenceEngine, encode_thumbnail
from .matching import DebouncedAlertGate, MatchEngine, TargetPerson
from .privacy import PrivacyFilter


@dataclass(frozen=True)
class UiEvent:
    kind: str
    payload: dict


class SurveillanceNode:
    def __init__(
        self,
        *,
        backend: BackendClient,
        cache: TargetCache,
        matcher: MatchEngine,
        inference: LocalInferenceEngine,
        privacy: PrivacyFilter,
        node_id: str,
        alert_gate: DebouncedAlertGate,
        emit: Callable[[UiEvent], None],
        manager: RTSPManager | None = None,
    ) -> None:
        self.backend = backend
        self.cache = cache
        self.matcher = matcher
        self.inference = inference
        self.privacy = privacy
        self.node_id = node_id
        self.alert_gate = alert_gate
        self.emit = emit
        self.targets: list[TargetPerson] = self.cache.load()
        self.manager = manager or RTSPManager(
            on_frame=self.process_packet,
            on_status=self._on_status,
        )
        self.running = False
        self.cameras: list[CameraConfig] = []

    def sync_targets(self) -> None:
        try:
            self.targets = self.backend.sync_targets()
            self.cache.save(self.targets)
            self._emit("status", message=f"Synced {len(self.targets)} active people")
        except Exception as exc:
            self.targets = self.cache.load()
            self._emit(
                "status", message=f"Sync failed; using {len(self.targets)} cached people ({exc})"
            )

    def start(self, cameras: list[CameraConfig]) -> None:
        self.sync_targets()
        self.cameras = list(cameras)
        self.manager.configure(cameras)
        self.manager.start_all()
        self.running = True
        self._emit("status", message=f"Scanning {len(cameras)} feeds")

    def stop(self) -> None:
        self.manager.stop_all()
        self.running = False

    def reload_cameras(self, cameras: list[CameraConfig]) -> None:
        self.cameras = list(cameras)
        if not self.running:
            self.manager.configure(cameras)
            self._emit("status", message=f"Loaded {len(cameras)} configured feeds")
            return
        self.manager.stop_all()
        self.manager.configure(cameras)
        self.manager.start_all()
        self._emit("status", message=f"Reloaded {len(cameras)} feeds")

    def process_packet(self, packet: FramePacket) -> None:
        self._emit_thumbnail(packet)
        if not packet.should_process:
            return

        for detection in self.inference.detect_and_embed(packet.frame):
            match = self.matcher.best_match(detection.embedding, self.targets)
            face_payload = self.privacy.alert_payload_for_match(
                detection.crop_jpg,
                None if match is None else {"person_id": match.person_id, "score": match.score},
            )
            if match is None or face_payload is None:
                continue
            if not self.alert_gate.accept(packet.camera_id, match):
                continue
            self._send_alert(
                packet.camera_id, match.person_id, match.name, match.score, face_payload
            )

    def _send_alert(
        self,
        camera_id: str,
        person_id: str,
        person_name: str,
        score: float,
        face_payload: bytes,
    ) -> None:
        try:
            alert = self.backend.send_alert(
                person_id=person_id,
                camera_id=camera_id,
                score=score,
                face_crop_jpg=face_payload,
                node_id=self.node_id,
                timestamp=datetime.now(UTC),
            )
            self._emit(
                "match",
                person_id=person_id,
                person_name=person_name,
                camera_id=camera_id,
                score=score,
                thumbnail_jpg=face_payload,
                alert_id=alert.get("sighting_id"),
            )
            self._emit("status", message=f"Match reported for {person_name} on {camera_id}")
            self._notify(f"Sightry match: {person_name}", f"{camera_id} score {score:.3f}")
        except Exception as exc:
            self._emit("status", message=f"Alert failed for {person_id}: {exc}")

    def _emit_thumbnail(self, packet: FramePacket) -> None:
        thumbnail = encode_thumbnail(packet.frame)
        if thumbnail is not None:
            self._emit("thumbnail", camera_id=packet.camera_id, jpg=thumbnail)

    def _on_status(self, camera_id: str, status: CameraStatus) -> None:
        self._emit("camera_status", camera_id=camera_id, status=status.value)
        self._emit("status", message=f"{camera_id}: {status.value}")

    def _emit(self, kind: str, **payload: object) -> None:
        self.emit(UiEvent(kind=kind, payload=payload))

    def _notify(self, title: str, message: str) -> None:
        try:
            from plyer import notification

            notification.notify(title=title, message=message, timeout=5)
        except Exception as exc:
            self._emit("status", message=f"OS notification skipped: {exc}")
