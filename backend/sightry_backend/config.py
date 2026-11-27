from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    database_path: Path
    library_dir: Path
    sightings_dir: Path
    camera_config_path: Path
    repository_mode: str
    embedder: str
    model_dir: Path
    host: str
    port: int
    match_threshold: float
    cooldown_seconds: int
    store_crops: bool
    library_scan_interval_seconds: float = 30.0
    notify_config_path: Path | None = None

    @classmethod
    def from_env(cls, *, testing: bool = False) -> Settings:
        load_dotenv()
        data_dir = Path(_env("DATA_DIR", str(Path.home() / ".sightry"))).expanduser()
        return cls(
            data_dir=data_dir,
            database_path=Path(
                _env("DATABASE_PATH", str(data_dir / "sightry.sqlite3"))
            ).expanduser(),
            library_dir=Path(_env("LIBRARY_DIR", str(data_dir / "library"))).expanduser(),
            sightings_dir=Path(_env("SIGHTINGS_DIR", str(data_dir / "sightings"))).expanduser(),
            camera_config_path=Path(
                _env("CAMERAS_PATH", str(data_dir / "cameras.yaml"))
            ).expanduser(),
            repository_mode=_env("REPOSITORY_MODE", "sqlite").lower(),
            embedder=_env("EMBEDDER", "mock" if testing else "insightface").lower(),
            model_dir=Path(_env("MODEL_DIR", str(data_dir / "models"))).expanduser(),
            host=_env("HOST", "127.0.0.1"),
            port=int(_env("PORT", "8420")),
            match_threshold=float(_env("MATCH_THRESHOLD", "0.45")),
            cooldown_seconds=int(_env("COOLDOWN_SECONDS", "60")),
            store_crops=_env("STORE_CROPS", "true").lower() in {"1", "true", "yes", "on"},
            library_scan_interval_seconds=float(_env("LIBRARY_SCAN_INTERVAL_SECONDS", "30")),
            notify_config_path=Path(
                _env("NOTIFY_PATH", str(data_dir / "notify.yaml"))
            ).expanduser(),
        )


def _env(name: str, default: str) -> str:
    return os.getenv(f"SIGHTRY_{name}") or os.getenv(f"AMBERMESH_{name}") or default
