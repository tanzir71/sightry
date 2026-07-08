from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .embedding import EMBEDDING_DIMENSIONS

Score = Annotated[float, Field(ge=0.0, le=1.0)]
Embedding = Annotated[
    list[float],
    Field(min_length=EMBEDDING_DIMENSIONS, max_length=EMBEDDING_DIMENSIONS),
]


class PersonCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=160)
    active: bool = True


class Person(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    person_id: str = Field(default_factory=lambda: str(uuid4()))
    display_name: str
    active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class PersonProfileCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=160)
    case_reference: str | None = Field(default=None, max_length=120)
    embedding: Embedding
    active: bool = True

    @field_validator("embedding")
    @classmethod
    def embedding_values_are_finite(cls, embedding: list[float]) -> list[float]:
        if any(value != value or value in (float("inf"), float("-inf")) for value in embedding):
            raise ValueError("embedding values must be finite")
        return embedding


class PersonPhotoUpload(BaseModel):
    display_name: str = Field(min_length=1, max_length=160)
    face_photo_jpg_base64: str = Field(min_length=1)
    active: bool = True


class ReferencePhotoCreate(BaseModel):
    person_id: str = Field(min_length=1)
    file_path: str = Field(min_length=1)
    sha256: str = Field(min_length=1, max_length=128)
    status: str = "active"
    skipped_reason: str | None = None


class ReferencePhoto(BaseModel):
    photo_id: str = Field(default_factory=lambda: str(uuid4()))
    person_id: str
    file_path: str
    sha256: str
    status: str = "active"
    skipped_reason: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class TargetPerson(BaseModel):
    person_id: str
    name: str
    embeddings: list[Embedding]


class TargetSyncResponse(BaseModel):
    targets: list[TargetPerson]


class SightingCreate(BaseModel):
    person_id: str = Field(min_length=1)
    camera_id: str = Field(min_length=1, max_length=120)
    timestamp: datetime
    score: Score
    face_crop_jpg_base64: str = Field(min_length=1)
    crop_path: str | None = None
    node_id: str | None = Field(default=None, max_length=120)

    @model_validator(mode="before")
    @classmethod
    def accept_legacy_confidence(cls, data: Any) -> Any:
        if isinstance(data, dict) and "score" not in data and "confidence" in data:
            data = {**data, "score": data["confidence"]}
        return data


class Sighting(BaseModel):
    sighting_id: str = Field(default_factory=lambda: str(uuid4()))
    person_id: str
    camera_id: str
    timestamp: datetime
    score: Score
    face_crop_jpg_base64: str
    crop_path: str | None = None
    node_id: str | None = None
    received_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
