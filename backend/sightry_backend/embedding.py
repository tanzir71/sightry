from __future__ import annotations

import base64
import hashlib
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import cv2
import numpy as np

EMBEDDING_DIMENSIONS = 512
INSIGHTFACE_MODEL_URL = (
    "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip"
)


@dataclass(frozen=True)
class BoundingBox:
    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True)
class FaceBox:
    bbox: BoundingBox | tuple[int, int, int, int]
    crop_jpg: bytes
    embedding: list[float]

    def __post_init__(self) -> None:
        if isinstance(self.bbox, tuple):
            object.__setattr__(self, "bbox", BoundingBox(*self.bbox))


class EmbeddingProvider(Protocol):
    def embed(self, image: bytes | np.ndarray) -> np.ndarray: ...

    def embed_image_bytes(self, image_bytes: bytes) -> list[float]: ...

    def detect(self, frame: np.ndarray) -> list[FaceBox]: ...

    def detect_image_bytes(self, image_bytes: bytes) -> list[FaceBox]: ...


@dataclass(frozen=True)
class ProviderBundle:
    provider: EmbeddingProvider
    mode: str
    warning: str | None = None


class DeterministicMockEmbeddingProvider:
    """CPU-cheap deterministic provider for tests and graceful fallback."""

    def __init__(self, dimensions: int = EMBEDDING_DIMENSIONS) -> None:
        self.dimensions = dimensions

    def embed_image_bytes(self, image_bytes: bytes) -> list[float]:
        if not image_bytes:
            raise ValueError("image_bytes must not be empty")

        values: list[float] = []
        seed = image_bytes
        while len(values) < self.dimensions:
            digest = hashlib.sha512(seed).digest()
            values.extend(((byte / 255.0) * 2.0) - 1.0 for byte in digest)
            seed = digest

        vector = values[: self.dimensions]
        magnitude = math.sqrt(sum(value * value for value in vector))
        if magnitude == 0.0:
            return [0.0] * self.dimensions
        return [value / magnitude for value in vector]

    def embed(self, image: bytes | np.ndarray) -> np.ndarray:
        if isinstance(image, bytes):
            return np.asarray(self.embed_image_bytes(image), dtype=np.float32)
        ok, encoded = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
        if not ok:
            raise ValueError("image must be encodable")
        return np.asarray(self.embed_image_bytes(encoded.tobytes()), dtype=np.float32)

    def detect(self, frame: np.ndarray) -> list[FaceBox]:
        if frame.size == 0:
            return []
        height, width = frame.shape[:2]
        side = max(1, min(width, height) // 2)
        x1 = max(0, (width - side) // 2)
        y1 = max(0, (height - side) // 2)
        crop = frame[y1 : y1 + side, x1 : x1 + side]
        ok, encoded = cv2.imencode(".jpg", crop, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
        if not ok:
            return []
        crop_jpg = encoded.tobytes()
        return [
            FaceBox(
                bbox=(x1, y1, side, side),
                crop_jpg=crop_jpg,
                embedding=self.embed_image_bytes(crop_jpg),
            )
        ]

    def detect_image_bytes(self, image_bytes: bytes) -> list[FaceBox]:
        if not image_bytes:
            return []
        return [
            FaceBox(
                bbox=(0, 0, 1, 1),
                crop_jpg=image_bytes,
                embedding=self.embed_image_bytes(image_bytes),
            )
        ]


class InsightFaceProvider:
    """InsightFace buffalo_l wrapper, guarded so tests and fallback run without the package."""

    def __init__(self, model_dir: Path) -> None:
        from insightface.app import FaceAnalysis

        self.model_dir = model_dir
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self._app = FaceAnalysis(name="buffalo_l", root=str(model_dir))
        self._app.prepare(ctx_id=-1, det_size=(640, 640))

    def embed_image_bytes(self, image_bytes: bytes) -> list[float]:
        faces = self.detect_image_bytes(image_bytes)
        if len(faces) != 1:
            raise ValueError(f"expected exactly one face, found {len(faces)}")
        return faces[0].embedding

    def embed(self, image: bytes | np.ndarray) -> np.ndarray:
        if isinstance(image, bytes):
            return np.asarray(self.embed_image_bytes(image), dtype=np.float32)
        faces = self.detect(image)
        if len(faces) != 1:
            raise ValueError(f"expected exactly one face, found {len(faces)}")
        return np.asarray(faces[0].embedding, dtype=np.float32)

    def detect_image_bytes(self, image_bytes: bytes) -> list[FaceBox]:
        array = np.frombuffer(image_bytes, dtype=np.uint8)
        frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
        if frame is None:
            raise ValueError("image_bytes must be a decodable image")
        return self.detect(frame)

    def detect(self, frame: np.ndarray) -> list[FaceBox]:
        faces = []
        for face in self._app.get(frame):
            x1, y1, x2, y2 = [int(value) for value in face.bbox]
            crop = frame[max(0, y1) : max(0, y2), max(0, x1) : max(0, x2)]
            ok, encoded = cv2.imencode(".jpg", crop, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
            if not ok:
                continue
            embedding = np.asarray(face.embedding, dtype=np.float32)
            norm = float(np.linalg.norm(embedding))
            if norm > 0:
                embedding = embedding / norm
            faces.append(
                FaceBox(
                    bbox=(x1, y1, max(0, x2 - x1), max(0, y2 - y1)),
                    crop_jpg=encoded.tobytes(),
                    embedding=embedding.astype(float).tolist(),
                )
            )
        return faces


def decode_base64_image(payload: str) -> bytes:
    try:
        return base64.b64decode(payload, validate=True)
    except Exception as exc:  # pragma: no cover - Python exposes several concrete errors.
        raise ValueError("face_photo_jpg_base64 must be valid base64") from exc


def create_embedding_provider(
    *,
    embedder: str | None = None,
    model_dir: Path | str | None = None,
    testing: bool = False,
) -> ProviderBundle:
    selected = (
        embedder
        or os.getenv("SIGHTRY_EMBEDDER")
        or os.getenv("AMBERMESH_EMBEDDER")
        or ("mock" if testing or os.getenv("PYTEST_CURRENT_TEST") else "insightface")
    ).lower()
    resolved_model_dir = Path(
        model_dir
        or os.getenv("SIGHTRY_MODEL_DIR")
        or os.getenv("AMBERMESH_MODEL_DIR")
        or (Path.home() / ".sightry" / "models")
    )

    if selected == "mock":
        return ProviderBundle(provider=DeterministicMockEmbeddingProvider(), mode="mock")

    if selected != "insightface":
        warning = f"Unknown embedder '{selected}', falling back to mock."
        return ProviderBundle(
            provider=DeterministicMockEmbeddingProvider(),
            mode="mock",
            warning=warning,
        )

    try:
        return ProviderBundle(provider=InsightFaceProvider(resolved_model_dir), mode="insightface")
    except Exception as exc:
        warning = (
            "InsightFace unavailable; falling back to deterministic mock embeddings. "
            "Install with `pip install numpy onnxruntime insightface --no-build-isolation` "
            f"then download buffalo_l from {INSIGHTFACE_MODEL_URL} and extract it under "
            f"{resolved_model_dir}. Original error: {exc}"
        )
        return ProviderBundle(
            provider=DeterministicMockEmbeddingProvider(),
            mode="mock",
            warning=warning,
        )
