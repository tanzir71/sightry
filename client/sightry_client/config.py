from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .camera import CameraConfig, load_camera_config


@dataclass(frozen=True)
class ClientSettings:
    backend_url: str
    dashboard_url: str
    node_id: str
    cache_path: Path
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
            match_threshold=float(_env("MATCH_THRESHOLD", "0.45")),
            cooldown_seconds=int(_env("COOLDOWN_SECONDS", "60")),
            store_crops=_env("STORE_CROPS", "true").lower() in {"1", "true", "yes", "on"},
            embedder=_env("EMBEDDER", "insightface"),
            cameras=configured_cameras,
        )


def _env(name: str, default: str) -> str:
    return os.getenv(f"SIGHTRY_{name}") or os.getenv(f"AMBERMESH_{name}") or default
