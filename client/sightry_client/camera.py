from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import cv2
import numpy as np
import yaml

FrameCallback = Callable[["FramePacket"], None]
StatusCallback = Callable[[str, "CameraStatus"], None]


class CameraStatus(StrEnum):
    CONNECTING = "CONNECTING"
    LIVE = "LIVE"
    RETRYING = "RETRYING"
    DISABLED = "DISABLED"


@dataclass(frozen=True)
class CameraConfig:
    camera_id: str
    name: str
    source: str | int
    enabled: bool = True
    sample_every_n: int = 5
    status: CameraStatus = CameraStatus.DISABLED


@dataclass(frozen=True)
class FramePacket:
    camera_id: str
    frame_index: int
    frame: np.ndarray
    should_process: bool


class SyntheticCapture:
    def __init__(self, camera_id: str, width: int = 640, height: int = 360) -> None:
        self.camera_id = camera_id
        self.width = width
        self.height = height
        self.index = 0

    def isOpened(self) -> bool:
        return True

    def read(self) -> tuple[bool, np.ndarray]:
        self.index += 1
        canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        canvas[:, :] = (12, 20, 30)
        x = int((math.sin(self.index / 18.0) + 1) * 0.5 * max(1, self.width - 120)) + 60
        y = self.height // 2
        cv2.circle(canvas, (x, y), max(6, min(self.width, self.height) // 8), (68, 171, 220), -1)
        cv2.putText(
            canvas,
            f"{self.camera_id} mock",
            (16, min(self.height - 8, 36)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (230, 236, 244),
            1,
            cv2.LINE_AA,
        )
        return True, canvas

    def release(self) -> None:
        return None


class ExponentialBackoff:
    def __init__(self, *, initial_seconds: int = 2, max_seconds: int = 60) -> None:
        self.initial_seconds = initial_seconds
        self.max_seconds = max_seconds
        self._current = initial_seconds

    def next_delay(self) -> int:
        delay = self._current
        self._current = min(self.max_seconds, self._current * 2)
        return delay

    def reset(self) -> None:
        self._current = self.initial_seconds


class CameraWorker:
    def __init__(
        self,
        config: CameraConfig,
        on_frame: FrameCallback,
        on_status: StatusCallback,
        *,
        capture_factory: Callable[[str | int], object] | None = None,
    ) -> None:
        self.config = config
        self.on_frame = on_frame
        self.on_status = on_status
        self.capture_factory = capture_factory or self._open_capture
        self._stop = threading.Event()
        self._thread = threading.Thread(
            target=self._run, name=f"sightry-{config.camera_id}", daemon=True
        )

    def start(self) -> None:
        if not self.config.enabled:
            self.on_status(self.config.camera_id, CameraStatus.DISABLED)
            return
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def _run(self) -> None:
        backoff = ExponentialBackoff()
        frame_index = 0
        while not self._stop.is_set():
            self.on_status(self.config.camera_id, CameraStatus.CONNECTING)
            capture = self.capture_factory(self.config.source)
            if not capture.isOpened():
                self.on_status(self.config.camera_id, CameraStatus.RETRYING)
                capture.release()
                time.sleep(backoff.next_delay())
                continue
            backoff.reset()
            self.on_status(self.config.camera_id, CameraStatus.LIVE)
            while not self._stop.is_set():
                ok, frame = capture.read()
                if not ok:
                    self.on_status(self.config.camera_id, CameraStatus.RETRYING)
                    break
                frame_index += 1
                should_process = frame_index % max(1, self.config.sample_every_n) == 0
                self.on_frame(
                    FramePacket(self.config.camera_id, frame_index, frame, should_process)
                )
                time.sleep(0.01)
            capture.release()
            if not self._stop.is_set():
                time.sleep(backoff.next_delay())

    def _open_capture(self, source: str | int):
        if source == "mock:synthetic":
            return SyntheticCapture(self.config.camera_id)
        if isinstance(source, int):
            return cv2.VideoCapture(source)
        if isinstance(source, str) and source.startswith("webcam:"):
            return cv2.VideoCapture(int(source.split(":", 1)[1]))
        if isinstance(source, str) and source.startswith("mock:file:"):
            return cv2.VideoCapture(source.removeprefix("mock:file:"))
        return cv2.VideoCapture(source)


class RTSPManager:
    def __init__(self, on_frame: FrameCallback, on_status: StatusCallback) -> None:
        self.on_frame = on_frame
        self.on_status = on_status
        self._workers: list[CameraWorker] = []

    def configure(self, cameras: list[CameraConfig]) -> None:
        self.stop_all()
        self._workers = [CameraWorker(camera, self.on_frame, self.on_status) for camera in cameras]

    def start_all(self) -> None:
        for worker in self._workers:
            worker.start()

    def stop_all(self) -> None:
        for worker in self._workers:
            worker.stop()
        self._workers = []


def load_camera_config(path: Path) -> list[CameraConfig]:
    if not path.exists():
        return []
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cameras = payload.get("cameras", payload if isinstance(payload, list) else [])
    return [
        CameraConfig(
            camera_id=item.get("camera_id") or item["id"],
            name=item.get("name", item.get("camera_id") or item["id"]),
            source=item["source"],
            enabled=bool(item.get("enabled", True)),
            sample_every_n=int(item.get("sample_every_n", 5)),
            status=CameraStatus(item.get("status", CameraStatus.DISABLED.value)),
        )
        for item in cameras
    ]


def save_camera_config(path: Path, cameras: list[CameraConfig]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "cameras": [
            {
                "id": camera.camera_id,
                "name": camera.name,
                "source": camera.source,
                "enabled": camera.enabled,
                "sample_every_n": camera.sample_every_n,
                "status": camera.status.value,
            }
            for camera in cameras
        ]
    }
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


class CameraConfigWatcher:
    def __init__(self, path: Path, on_change: Callable[[list[CameraConfig]], None]) -> None:
        self.path = path
        self.on_change = on_change
        self._last_mtime: float | None = None

    def poll(self) -> bool:
        if not self.path.exists():
            if self._last_mtime is None:
                return False
            self._last_mtime = None
            self.on_change([])
            return True

        mtime = self.path.stat().st_mtime
        if self._last_mtime == mtime:
            return False

        self._last_mtime = mtime
        self.on_change(load_camera_config(self.path))
        return True
