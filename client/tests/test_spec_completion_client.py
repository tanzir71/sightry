from __future__ import annotations

import inspect
import time
from pathlib import Path

import numpy as np
from sightry_client.cache import TargetCache
from sightry_client.camera import (
    CameraConfig,
    CameraConfigWatcher,
    CameraStatus,
    FramePacket,
    load_camera_config,
    save_camera_config,
)
from sightry_client.config import ClientRuntimeSettings
from sightry_client.inference import DetectedFace
from sightry_client.matching import DebouncedAlertGate, MatchEngine, TargetPerson
from sightry_client.node import SurveillanceNode
from sightry_client.privacy import PrivacyFilter
from sightry_client.ui import SightryDashboard


class FakeBackend:
    def __init__(self) -> None:
        self.alerts: list[dict] = []

    def sync_targets(self) -> list[TargetPerson]:
        return [TargetPerson(person_id="p1", name="Ada", embeddings=[[1.0, 0.0]])]

    def send_alert(self, **payload):
        self.alerts.append(payload)
        return {"sighting_id": f"s-{len(self.alerts)}"}


class StaticInference:
    def detect_and_embed(self, frame: np.ndarray):
        return [DetectedFace(bbox=(0, 0, 10, 10), crop_jpg=b"face-jpg", embedding=[1.0, 0.0])]


class RecordingManager:
    def __init__(self) -> None:
        self.configured: list[list[CameraConfig]] = []
        self.started = 0
        self.stopped = 0

    def configure(self, cameras: list[CameraConfig]) -> None:
        self.configured.append(cameras)

    def start_all(self) -> None:
        self.started += 1

    def stop_all(self) -> None:
        self.stopped += 1


def _node(tmp_path: Path, manager: RecordingManager) -> tuple[SurveillanceNode, list]:
    events = []
    node = SurveillanceNode(
        backend=FakeBackend(),
        cache=TargetCache(tmp_path / "targets.json"),
        matcher=MatchEngine(threshold=0.45),
        inference=StaticInference(),
        privacy=PrivacyFilter(),
        node_id="node-1",
        alert_gate=DebouncedAlertGate(required_hits=2, window_size=3, cooldown_seconds=60),
        emit=events.append,
        manager=manager,
    )
    return node, events


def test_camera_config_loads_backend_id_shape_and_watcher_detects_changes(tmp_path):
    path = tmp_path / "cameras.yaml"
    path.write_text(
        """
cameras:
  - id: front
    name: Front Door
    source: mock:synthetic
    enabled: true
    sample_every_n: 3
    status: LIVE
""",
        encoding="utf-8",
    )

    loaded = load_camera_config(path)
    assert loaded == [
        CameraConfig(
            camera_id="front",
            name="Front Door",
            source="mock:synthetic",
            enabled=True,
            sample_every_n=3,
            status=CameraStatus.LIVE,
        )
    ]

    changes: list[list[CameraConfig]] = []
    watcher = CameraConfigWatcher(path, changes.append)
    assert watcher.poll() is True
    assert changes[-1][0].camera_id == "front"

    time.sleep(0.01)
    save_camera_config(
        path,
        [CameraConfig(camera_id="lobby", name="Lobby", source="webcam:0", enabled=False)],
    )
    assert watcher.poll() is True
    assert changes[-1][0].camera_id == "lobby"
    assert watcher.poll() is False


def test_runtime_settings_clamp_threshold_and_update_controls():
    settings = ClientRuntimeSettings(
        threshold=0.1,
        cooldown_seconds=0,
        store_crops=True,
        embedder_mode="mock",
    )

    assert settings.threshold == 0.3
    assert settings.cooldown_seconds == 1
    assert settings.embedder_label == "MOCK"

    updated = settings.with_threshold(0.9).with_cooldown(120).with_store_crops(False)

    assert updated.threshold == 0.7
    assert updated.cooldown_seconds == 120
    assert updated.store_crops is False


def test_node_start_stop_reload_and_match_event_includes_thumbnail(tmp_path):
    manager = RecordingManager()
    node, events = _node(tmp_path, manager)
    first = [CameraConfig(camera_id="front", name="Front", source="mock:synthetic")]
    second = [CameraConfig(camera_id="lobby", name="Lobby", source="mock:synthetic")]

    node.start(first)
    assert node.running is True
    assert manager.configured == [first]
    assert manager.started == 1

    node.reload_cameras(second)
    assert manager.stopped == 1
    assert manager.configured[-1] == second
    assert manager.started == 2

    packet = FramePacket(
        camera_id="lobby",
        frame_index=1,
        frame=np.zeros((16, 16, 3), dtype=np.uint8),
        should_process=True,
    )
    node.process_packet(packet)
    node.process_packet(packet)

    match_events = [event for event in events if event.kind == "match"]
    assert match_events
    assert match_events[-1].payload["thumbnail_jpg"] == b"face-jpg"

    node.stop()
    assert node.running is False


def test_desktop_ui_exposes_start_stop_settings_and_thumbnail_popup_controls():
    source = inspect.getsource(SightryDashboard)

    assert "Start All" in source
    assert "Stop All" in source
    assert "CTkSlider" in source
    assert "CTkSwitch" in source
    assert "cooldown_entry" in source
    assert "_set_cooldown" in source
    assert "_show_match_popup" in source
