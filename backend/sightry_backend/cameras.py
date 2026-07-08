from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

CameraState = Literal["CONNECTING", "LIVE", "RETRYING", "DISABLED"]


class CameraConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    camera_id: str = Field(alias="id", min_length=1, max_length=120)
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
    payload = {"cameras": [camera.model_dump(by_alias=True) for camera in cameras]}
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


def update_camera(path: Path, camera_id: str, camera: CameraConfig) -> CameraConfig:
    cameras = load_cameras(path)
    updated: list[CameraConfig] = []
    changed: CameraConfig | None = None
    for existing in cameras:
        if existing.camera_id == camera_id:
            changed = camera.model_copy(update={"camera_id": camera_id})
            updated.append(changed)
        else:
            updated.append(existing)
    if changed is None:
        raise KeyError(camera_id)
    save_cameras(path, updated)
    return changed


def set_camera_enabled(path: Path, camera_id: str, enabled: bool) -> CameraConfig:
    cameras = load_cameras(path)
    updated: list[CameraConfig] = []
    changed: CameraConfig | None = None
    for camera in cameras:
        if camera.camera_id == camera_id:
            changed = camera.model_copy(
                update={"enabled": enabled, "status": "DISABLED" if not enabled else "CONNECTING"}
            )
            updated.append(changed)
        else:
            updated.append(camera)
    if changed is None:
        raise KeyError(camera_id)
    save_cameras(path, updated)
    return changed


def delete_camera(path: Path, camera_id: str) -> bool:
    cameras = load_cameras(path)
    remaining = [camera for camera in cameras if camera.camera_id != camera_id]
    save_cameras(path, remaining)
    return len(remaining) != len(cameras)
