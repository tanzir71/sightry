from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

import pytest
from sightry_backend.embedding import EMBEDDING_DIMENSIONS
from sightry_backend.models import PersonCreate, ReferencePhotoCreate, SightingCreate
from sightry_backend.repository import InMemoryRepository, SqliteRepository


def _vector(seed: float) -> list[float]:
    values = [0.0] * EMBEDDING_DIMENSIONS
    values[0] = seed
    values[1] = 1.0 - seed
    return values


@pytest.fixture(params=["memory", "sqlite"])
def repo(request: pytest.FixtureRequest, tmp_path):
    if request.param == "memory":
        return InMemoryRepository()
    return SqliteRepository(tmp_path / "sightry.sqlite3")


def test_repository_contract_groups_targets_and_persists_sightings(repo):
    person = repo.create_person(PersonCreate(display_name="Ada Lovelace"))
    photo = repo.add_reference_photo(
        ReferencePhotoCreate(
            person_id=person.person_id,
            file_path="library/Ada Lovelace/one.jpg",
            sha256="a" * 64,
        )
    )
    repo.add_embedding(person.person_id, photo.photo_id, _vector(0.25))
    repo.add_embedding(person.person_id, photo.photo_id, _vector(0.75))

    targets = repo.list_active_targets()

    assert len(targets) == 1
    assert targets[0].person_id == person.person_id
    assert targets[0].name == "Ada Lovelace"
    assert targets[0].embeddings == [_vector(0.25), _vector(0.75)]

    sighting = repo.create_sighting(
        SightingCreate(
            person_id=person.person_id,
            camera_id="front-door",
            timestamp=datetime(2026, 7, 8, 12, 0, tzinfo=UTC),
            score=0.91,
            face_crop_jpg_base64="ZmFrZQ==",
            crop_path="sightings/example.jpg",
            node_id="node-1",
        )
    )

    assert sighting.sighting_id
    assert repo.list_sightings(person_id=person.person_id)[0].score == 0.91

    deleted = repo.delete_sightings_for_person(person.person_id)
    assert deleted == 1
    assert repo.list_sightings(person_id=person.person_id) == []

    repo.delete_person(person.person_id)
    assert repo.list_people() == []
    assert repo.list_active_targets() == []


def test_sqlite_repository_sets_schema_version(tmp_path):
    db_path = tmp_path / "sightry.sqlite3"
    SqliteRepository(db_path)

    with sqlite3.connect(db_path) as connection:
        schema_version = connection.execute("PRAGMA user_version").fetchone()[0]

    assert schema_version >= 1
