from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import UTC, datetime

import requests

from .matching import TargetPerson


@dataclass(frozen=True)
class BackendClient:
    base_url: str
    timeout_seconds: float = 8.0

    def sync_targets(self) -> list[TargetPerson]:
        response = requests.get(
            f"{self.base_url.rstrip('/')}/targets", timeout=self.timeout_seconds
        )
        response.raise_for_status()
        payload = response.json()
        return [
            TargetPerson(
                person_id=item["person_id"],
                name=item.get("name", item["person_id"]),
                embeddings=[
                    [float(value) for value in embedding]
                    for embedding in item.get("embeddings", [])
                ],
            )
            for item in payload.get("targets", [])
        ]

    def send_alert(
        self,
        *,
        person_id: str,
        camera_id: str,
        score: float,
        face_crop_jpg: bytes,
        node_id: str | None = None,
        timestamp: datetime | None = None,
    ) -> dict:
        payload = self.build_alert_payload(
            person_id=person_id,
            camera_id=camera_id,
            score=score,
            face_crop_jpg=face_crop_jpg,
            node_id=node_id,
            timestamp=timestamp,
        )
        response = requests.post(
            f"{self.base_url.rstrip('/')}/alerts",
            json=payload,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response.json()

    def build_alert_payload(
        self,
        *,
        person_id: str,
        camera_id: str,
        score: float,
        face_crop_jpg: bytes,
        node_id: str | None = None,
        timestamp: datetime | None = None,
    ) -> dict:
        event_time = timestamp or datetime.now(UTC)
        return {
            "person_id": person_id,
            "camera_id": camera_id,
            "timestamp": event_time.isoformat(),
            "score": score,
            "face_crop_jpg_base64": base64.b64encode(face_crop_jpg).decode("ascii"),
            "node_id": node_id,
        }
