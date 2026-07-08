from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

CameraState = Literal["CONNECTING", "LIVE", "RETRYING", "DISABLED"]


class CameraConfig(BaseModel):
    camera_id: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=160)
    source: str | int
    enabled: bool = True
    sample_every_n: int = Field(default=5, ge=1)
    status: CameraState = "DISABLED"


def load_cameras(path: Path) -> list[CameraConfig]:
    if not path.exists():
        return []
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cameras = payload.get("cameras", payload if isinstance(payload, list) else [])
    return [CameraConfig(**camera) for camera in cameras]


def save_cameras(path: Path, cameras: list[CameraConfig]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"cameras": [camera.model_dump() for camera in cameras]}
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


def upsert_camera(path: Path, camera: CameraConfig) -> CameraConfig:
    cameras = load_cameras(path)
    replaced = False
    updated: list[CameraConfig] = []
    for existing in cameras:
        if existing.camera_id == camera.camera_id:
            updated.append(camera)
            replaced = True
        else:
            updated.append(existing)
    if not replaced:
        updated.append(camera)
    save_cameras(path, updated)
    return camera
