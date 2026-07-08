from __future__ import annotations

import json
from pathlib import Path

from .matching import TargetPerson


class TargetCache:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[TargetPerson]:
        if not self.path.exists():
            return []
        payload = json.loads(self.path.read_text(encoding="utf-8"))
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

    def save(self, targets: list[TargetPerson]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "targets": [
                {
                    "person_id": target.person_id,
                    "name": target.name,
                    "embeddings": target.embeddings,
                }
                for target in targets
            ]
        }
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
