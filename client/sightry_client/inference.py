from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from sightry_backend.embedding import DeterministicMockEmbeddingProvider


@dataclass(frozen=True)
class DetectedFace:
    bbox: tuple[int, int, int, int]
    crop_jpg: bytes
    embedding: list[float]


class LocalInferenceEngine:
    def __init__(
        self, embedding_provider: DeterministicMockEmbeddingProvider | None = None
    ) -> None:
        self.embedding_provider = embedding_provider or DeterministicMockEmbeddingProvider()

    def detect_and_embed(self, frame: np.ndarray) -> list[DetectedFace]:
        faces = self.embedding_provider.detect(frame)
        detections: list[DetectedFace] = []
        for face in faces:
            detections.append(
                DetectedFace(
                    bbox=(face.bbox.x, face.bbox.y, face.bbox.width, face.bbox.height),
                    crop_jpg=face.crop_jpg,
                    embedding=face.embedding,
                )
            )
        return detections


def encode_thumbnail(frame: np.ndarray, *, size: tuple[int, int] = (320, 180)) -> bytes | None:
    thumbnail = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
    ok, encoded = cv2.imencode(".jpg", thumbnail, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
    if not ok:
        return None
    return encoded.tobytes()
