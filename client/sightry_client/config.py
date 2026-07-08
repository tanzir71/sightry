from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .camera import CameraConfig, load_camera_config


@dataclass(frozen=True)
class ClientRuntimeSettings:
    threshold: float
    cooldown_seconds: int
    store_crops: bool
    embedder_mode: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "threshold", min(0.7, max(0.3, self.threshold)))
        object.__setattr__(self, "cooldown_seconds", max(1, int(self.cooldown_seconds)))
        object.__setattr__(self, "embedder_mode", self.embedder_mode.lower())

    @property
    def embedder_label(self) -> str:
        return "REAL" if self.embedder_mode == "insightface" else "MOCK"

    def with_threshold(self, value: float) -> ClientRuntimeSettings:
        return ClientRuntimeSettings(
            threshold=value,
            cooldown_seconds=self.cooldown_seconds,
            store_crops=self.store_crops,
            embedder_mode=self.embedder_mode,
        )

    def with_cooldown(self, value: int) -> ClientRuntimeSettings:
        return ClientRuntimeSettings(
            threshold=self.threshold,
            cooldown_seconds=value,
            store_crops=self.store_crops,
            embedder_mode=self.embedder_mode,
        )

    def with_store_crops(self, value: bool) -> ClientRuntimeSettings:
        return ClientRuntimeSettings(
            threshold=self.threshold,
            cooldown_seconds=self.cooldown_seconds,
            store_crops=value,
            embedder_mode=self.embedder_mode,
        )


@dataclass(frozen=True)
class ClientSettings:
    backend_url: str
    dashboard_url: str
    node_id: str
    cache_path: Path
    camera_config_path: Path
    match_threshold: float
    cooldown_seconds: int
    store_crops: bool
    embedder: str
    cameras: list[CameraConfig]

    @classmethod
    def from_env(cls, cameras: list[str] | None = None) -> ClientSettings:
        load_dotenv()
        data_dir = Path(_env("DATA_DIR", str(Path.home() / ".sightry"))).expanduser()
        camera_config_path = Path(_env("CAMERAS_PATH", str(data_dir / "cameras.yaml"))).expanduser()
        if cameras:
            configured_cameras = [
                CameraConfig(
                    camera_id=f"cam-{index + 1}",
                    name=f"Camera {index + 1}",
                    source=source,
                )
                for index, source in enumerate(cameras)
            ]
        else:
            configured_cameras = load_camera_config(camera_config_path) or [
                CameraConfig(camera_id="cam-1", name="Mock Camera", source="mock:synthetic")
            ]
        backend_url = _env("BACKEND_URL", "http://127.0.0.1:8420")
        return cls(
            backend_url=backend_url,
            dashboard_url=backend_url,
            node_id=_env("NODE_ID", "sightry-node-1"),
            cache_path=Path(_env("TARGET_CACHE_PATH", str(data_dir / "targets.json"))).expanduser(),
            camera_config_path=camera_config_path,
            match_threshold=float(_env("MATCH_THRESHOLD", "0.45")),
            cooldown_seconds=int(_env("COOLDOWN_SECONDS", "60")),
            store_crops=_env("STORE_CROPS", "true").lower() in {"1", "true", "yes", "on"},
            embedder=_env("EMBEDDER", "insightface"),
            cameras=configured_cameras,
        )


def _env(name: str, default: str) -> str:
    return os.getenv(f"SIGHTRY_{name}") or os.getenv(f"AMBERMESH_{name}") or default
