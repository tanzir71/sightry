from __future__ import annotations

import base64
import math
import sys

import numpy as np
import pytest
from sightry_backend.embedding import (
    EMBEDDING_DIMENSIONS,
    DeterministicMockEmbeddingProvider,
    create_embedding_provider,
    decode_base64_image,
)


def test_mock_embedding_is_deterministic_normalized_and_512_dimensions():
    provider = DeterministicMockEmbeddingProvider()

    first = provider.embed_image_bytes(b"same-face")
    second = provider.embed_image_bytes(b"same-face")

    assert first == second
    assert len(first) == EMBEDDING_DIMENSIONS
    assert math.isclose(math.sqrt(sum(value * value for value in first)), 1.0)


def test_provider_embed_alias_returns_numpy_vector_for_bytes_and_frames():
    provider = DeterministicMockEmbeddingProvider()
    frame = np.zeros((32, 32, 3), dtype=np.uint8)

    from_bytes = provider.embed(b"same-face")
    from_frame = provider.embed(frame)

    assert isinstance(from_bytes, np.ndarray)
    assert from_bytes.shape == (EMBEDDING_DIMENSIONS,)
    assert isinstance(from_frame, np.ndarray)
    assert from_frame.shape == (EMBEDDING_DIMENSIONS,)


def test_mock_provider_detects_one_center_face_from_frame():
    provider = DeterministicMockEmbeddingProvider()
    frame = np.zeros((64, 80, 3), dtype=np.uint8)

    faces = provider.detect(frame)

    assert len(faces) == 1
    assert faces[0].bbox.width == 32
    assert len(faces[0].embedding) == EMBEDDING_DIMENSIONS
    assert faces[0].crop_jpg


def test_decode_base64_image_rejects_invalid_payload():
    assert decode_base64_image(base64.b64encode(b"jpg").decode("ascii")) == b"jpg"

    with pytest.raises(ValueError, match="valid base64"):
        decode_base64_image("not-valid!")


def test_provider_selection_uses_mock_in_tests_and_legacy_env(monkeypatch, tmp_path):
    monkeypatch.delenv("SIGHTRY_EMBEDDER", raising=False)
    monkeypatch.setenv("AMBERMESH_EMBEDDER", "mock")

    bundle = create_embedding_provider(embedder=None, model_dir=tmp_path, testing=True)

    assert bundle.mode == "mock"
    assert isinstance(bundle.provider, DeterministicMockEmbeddingProvider)
    assert bundle.warning is None


def test_insightface_selection_falls_back_to_mock_when_import_fails(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "insightface", None)

    bundle = create_embedding_provider(embedder="insightface", model_dir=tmp_path)

    assert bundle.mode == "mock"
    assert isinstance(bundle.provider, DeterministicMockEmbeddingProvider)
    assert bundle.warning is not None
    assert "InsightFace unavailable" in bundle.warning


@pytest.mark.realmodel
def test_realmodel_provider_is_opt_in(tmp_path):
    bundle = create_embedding_provider(embedder="insightface", model_dir=tmp_path)
    if bundle.mode != "insightface":
        pytest.skip("InsightFace buffalo_l models are not available in this environment")

    frame = np.zeros((64, 64, 3), dtype=np.uint8)
    assert isinstance(bundle.provider.detect(frame), list)
