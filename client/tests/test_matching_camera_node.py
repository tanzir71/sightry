from __future__ import annotations

from pathlib import Path

import numpy as np
from sightry_client.cache import TargetCache
from sightry_client.camera import (
    CameraConfig,
    CameraStatus,
    ExponentialBackoff,
    FramePacket,
    SyntheticCapture,
    load_camera_config,
    save_camera_config,
)
from sightry_client.inference import DetectedFace
from sightry_client.matching import DebouncedAlertGate, MatchEngine, MatchResult, TargetPerson
from sightry_client.node import SurveillanceNode
from sightry_client.privacy import PrivacyFilter


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_match_engine_scores_max_embedding_per_person():
    engine = MatchEngine(threshold=0.45)
    targets = [
        TargetPerson(person_id="p1", name="Low", embeddings=[[1.0, 0.0], [0.9, 0.1]]),
        TargetPerson(person_id="p2", name="High", embeddings=[[0.0, 1.0], [0.1, 0.9]]),
    ]

    match = engine.best_match([0.0, 1.0], targets)

    assert match == MatchResult(person_id="p2", name="High", score=1.0)


def test_debounce_requires_two_of_three_hits_and_respects_cooldown():
    clock = Clock()
    gate = DebouncedAlertGate(required_hits=2, window_size=3, cooldown_seconds=60, clock=clock)
    match = MatchResult(person_id="p1", name="Ada", score=0.9)

    assert gate.accept("front", match) is False
    assert gate.accept("front", match) is True
    assert gate.accept("front", match) is False

    clock.advance(61)

    assert gate.accept("front", match) is False
    assert gate.accept("front", match) is True


def test_camera_config_yaml_backoff_status_and_mock_capture(tmp_path):
    path = tmp_path / "cameras.yaml"
    cameras = [
        CameraConfig(
            camera_id="front",
            name="Front Door",
            source="mock:synthetic",
            enabled=True,
            sample_every_n=2,
            status=CameraStatus.CONNECTING,
        )
    ]

    save_camera_config(path, cameras)

    loaded = load_camera_config(path)
    assert loaded == cameras

    backoff = ExponentialBackoff(initial_seconds=2, max_seconds=60)
    assert [backoff.next_delay() for _ in range(6)] == [2, 4, 8, 16, 32, 60]
    backoff.reset()
    assert backoff.next_delay() == 2

    capture = SyntheticCapture("front", width=48, height=32)
    ok, frame = capture.read()
    assert ok is True
    assert frame.shape == (32, 48, 3)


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
        return [DetectedFace(bbox=(0, 0, 10, 10), crop_jpg=b"jpg", embedding=[1.0, 0.0])]


def test_node_discards_non_matches_and_alerts_once_per_cooldown(tmp_path):
    backend = FakeBackend()
    cache = TargetCache(tmp_path / "targets.json")
    clock = Clock()
    events = []
    node = SurveillanceNode(
        backend=backend,
        cache=cache,
        matcher=MatchEngine(threshold=0.45),
        inference=StaticInference(),
        privacy=PrivacyFilter(),
        node_id="node-1",
        alert_gate=DebouncedAlertGate(
            required_hits=2,
            window_size=3,
            cooldown_seconds=60,
            clock=clock,
        ),
        emit=events.append,
    )
    node.sync_targets()

    packet = FramePacket(
        camera_id="front",
        frame_index=1,
        frame=np.zeros((16, 16, 3), dtype=np.uint8),
        should_process=True,
    )

    node.process_packet(packet)
    assert backend.alerts == []

    node.process_packet(packet)
    assert len(backend.alerts) == 1
    assert backend.alerts[0]["person_id"] == "p1"
    assert backend.alerts[0]["face_crop_jpg"] == b"jpg"

    node.process_packet(packet)
    assert len(backend.alerts) == 1

    clock.advance(61)
    node.process_packet(packet)
    node.process_packet(packet)
    assert len(backend.alerts) == 2
    assert any(event.kind == "match" for event in events)


def test_target_cache_round_trips_targets(tmp_path: Path):
    cache = TargetCache(tmp_path / "targets.json")
    targets = [TargetPerson(person_id="p1", name="Ada", embeddings=[[1.0, 0.0]])]

    cache.save(targets)

    assert cache.load() == targets


def test_privacy_filter_never_persists_non_match_crop():
    assert PrivacyFilter().alert_payload_for_match(b"crop", match=None) is None
    assert PrivacyFilter().alert_payload_for_match(b"crop", match={"person_id": "p1"}) == b"crop"
