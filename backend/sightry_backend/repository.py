from __future__ import annotations

import sqlite3
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import Protocol

import numpy as np

from .models import (
    Person,
    PersonCreate,
    PersonProfileCreate,
    ReferencePhoto,
    ReferencePhotoCreate,
    Sighting,
    SightingCreate,
    TargetPerson,
)


class Repository(Protocol):
    def create_person(self, person: PersonCreate) -> Person: ...

    def list_people(self) -> list[Person]: ...

    def list_active_targets(self) -> list[TargetPerson]: ...

    def create_sighting(self, sighting: SightingCreate) -> Sighting: ...

    def list_sightings(
        self,
        *,
        person_id: str | None = None,
        camera_id: str | None = None,
    ) -> list[Sighting]: ...


class InMemoryRepository:
    def __init__(self) -> None:
        self._people: dict[str, Person] = {}
        self._photos: dict[str, ReferencePhoto] = {}
        self._embeddings: list[tuple[str, str, str, list[float]]] = []
        self._sightings: list[Sighting] = []
        self._lock = Lock()

    def create_person(self, person: PersonCreate) -> Person:
        created = Person(**person.model_dump())
        with self._lock:
            self._people[created.person_id] = created
        return created

    def create_profile(self, profile: PersonProfileCreate) -> Person:
        person = self.create_person(
            PersonCreate(display_name=profile.display_name, active=profile.active)
        )
        photo = self.add_reference_photo(
            ReferencePhotoCreate(
                person_id=person.person_id,
                file_path=f"legacy/{person.person_id}.jpg",
                sha256=person.person_id,
            )
        )
        self.add_embedding(person.person_id, photo.photo_id, profile.embedding)
        return person

    def get_or_create_person(self, display_name: str) -> Person:
        with self._lock:
            for person in self._people.values():
                if person.display_name == display_name:
                    return person
        return self.create_person(PersonCreate(display_name=display_name))

    def list_people(self) -> list[Person]:
        with self._lock:
            return sorted(self._people.values(), key=lambda person: person.display_name.lower())

    def delete_person(self, person_id: str) -> None:
        with self._lock:
            self._people.pop(person_id, None)
            self._photos = {
                photo_id: photo
                for photo_id, photo in self._photos.items()
                if photo.person_id != person_id
            }
            self._embeddings = [item for item in self._embeddings if item[0] != person_id]
            self._sightings = [
                sighting for sighting in self._sightings if sighting.person_id != person_id
            ]

    def add_reference_photo(self, photo: ReferencePhotoCreate) -> ReferencePhoto:
        created = ReferencePhoto(**photo.model_dump())
        with self._lock:
            self._photos[created.photo_id] = created
        return created

    def add_embedding(self, person_id: str, photo_id: str, embedding: list[float]) -> None:
        with self._lock:
            self._embeddings.append(
                (person_id, photo_id, f"emb-{len(self._embeddings) + 1}", embedding)
            )

    def list_active_targets(self) -> list[TargetPerson]:
        with self._lock:
            people = dict(self._people)
            embeddings = list(self._embeddings)
        grouped: dict[str, list[list[float]]] = defaultdict(list)
        for person_id, _photo_id, _embedding_id, vector in embeddings:
            grouped[person_id].append(vector)
        return [
            TargetPerson(
                person_id=person.person_id,
                name=person.display_name,
                embeddings=grouped.get(person.person_id, []),
            )
            for person in people.values()
            if person.active
        ]

    def create_sighting(self, sighting: SightingCreate) -> Sighting:
        created = Sighting(**sighting.model_dump())
        with self._lock:
            self._sightings.append(created)
        return created

    def list_sightings(
        self,
        *,
        person_id: str | None = None,
        camera_id: str | None = None,
    ) -> list[Sighting]:
        with self._lock:
            sightings = list(self._sightings)
        if person_id is not None:
            sightings = [sighting for sighting in sightings if sighting.person_id == person_id]
        if camera_id is not None:
            sightings = [sighting for sighting in sightings if sighting.camera_id == camera_id]
        return sorted(sightings, key=lambda sighting: sighting.timestamp, reverse=True)

    def delete_sightings_for_person(self, person_id: str) -> int:
        with self._lock:
            before = len(self._sightings)
            self._sightings = [
                sighting for sighting in self._sightings if sighting.person_id != person_id
            ]
            return before - len(self._sightings)


class SqliteRepository:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        self._migrate()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _migrate(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS people (
                    person_id TEXT PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    active INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reference_photos (
                    photo_id TEXT PRIMARY KEY,
                    person_id TEXT NOT NULL REFERENCES people(person_id) ON DELETE CASCADE,
                    file_path TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    status TEXT NOT NULL,
                    skipped_reason TEXT,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS embeddings (
                    embedding_id TEXT PRIMARY KEY,
                    person_id TEXT NOT NULL REFERENCES people(person_id) ON DELETE CASCADE,
                    photo_id TEXT NOT NULL REFERENCES reference_photos(photo_id) ON DELETE CASCADE,
                    vector BLOB NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sightings (
                    sighting_id TEXT PRIMARY KEY,
                    person_id TEXT NOT NULL,
                    camera_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    score REAL NOT NULL CHECK(score >= 0 AND score <= 1),
                    face_crop_jpg_base64 TEXT NOT NULL,
                    crop_path TEXT,
                    node_id TEXT,
                    received_at TEXT NOT NULL
                );
                PRAGMA user_version = 1;
                """
            )

    def create_person(self, person: PersonCreate) -> Person:
        created = Person(**person.model_dump())
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO people(person_id, display_name, active, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    created.person_id,
                    created.display_name,
                    int(created.active),
                    created.created_at.isoformat(),
                ),
            )
        return created

    def create_profile(self, profile: PersonProfileCreate) -> Person:
        person = self.create_person(
            PersonCreate(display_name=profile.display_name, active=profile.active)
        )
        photo = self.add_reference_photo(
            ReferencePhotoCreate(
                person_id=person.person_id,
                file_path=f"legacy/{person.person_id}.jpg",
                sha256=person.person_id,
            )
        )
        self.add_embedding(person.person_id, photo.photo_id, profile.embedding)
        return person

    def get_or_create_person(self, display_name: str) -> Person:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM people WHERE display_name = ? LIMIT 1",
                (display_name,),
            ).fetchone()
        if row is not None:
            return _person_from_row(row)
        return self.create_person(PersonCreate(display_name=display_name))

    def list_people(self) -> list[Person]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM people ORDER BY lower(display_name)"
            ).fetchall()
        return [_person_from_row(row) for row in rows]

    def delete_person(self, person_id: str) -> None:
        with self._lock, self._connect() as connection:
            connection.execute("DELETE FROM sightings WHERE person_id = ?", (person_id,))
            connection.execute("DELETE FROM people WHERE person_id = ?", (person_id,))

    def add_reference_photo(self, photo: ReferencePhotoCreate) -> ReferencePhoto:
        created = ReferencePhoto(**photo.model_dump())
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO reference_photos(
                    photo_id, person_id, file_path, sha256, status, skipped_reason, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    created.photo_id,
                    created.person_id,
                    created.file_path,
                    created.sha256,
                    created.status,
                    created.skipped_reason,
                    created.created_at.isoformat(),
                ),
            )
        return created

    def add_embedding(self, person_id: str, photo_id: str, embedding: list[float]) -> None:
        vector_blob = np.asarray(embedding, dtype=np.float32).tobytes()
        created_at = datetime.now(UTC).isoformat()
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO embeddings(embedding_id, person_id, photo_id, vector, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"emb-{person_id}-{photo_id}-{created_at}",
                    person_id,
                    photo_id,
                    sqlite3.Binary(vector_blob),
                    created_at,
                ),
            )

    def list_active_targets(self) -> list[TargetPerson]:
        with self._connect() as connection:
            people = connection.execute(
                "SELECT * FROM people WHERE active = 1 ORDER BY lower(display_name)"
            ).fetchall()
            rows = connection.execute("SELECT person_id, vector FROM embeddings").fetchall()

        grouped: dict[str, list[list[float]]] = defaultdict(list)
        for row in rows:
            grouped[row["person_id"]].append(_blob_to_vector(row["vector"]))

        return [
            TargetPerson(
                person_id=row["person_id"],
                name=row["display_name"],
                embeddings=grouped.get(row["person_id"], []),
            )
            for row in people
        ]

    def create_sighting(self, sighting: SightingCreate) -> Sighting:
        created = Sighting(**sighting.model_dump())
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO sightings(
                    sighting_id, person_id, camera_id, timestamp, score,
                    face_crop_jpg_base64, crop_path, node_id, received_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    created.sighting_id,
                    created.person_id,
                    created.camera_id,
                    created.timestamp.isoformat(),
                    created.score,
                    created.face_crop_jpg_base64,
                    created.crop_path,
                    created.node_id,
                    created.received_at.isoformat(),
                ),
            )
        return created

    def list_sightings(
        self,
        *,
        person_id: str | None = None,
        camera_id: str | None = None,
    ) -> list[Sighting]:
        clauses: list[str] = []
        params: list[str] = []
        if person_id is not None:
            clauses.append("person_id = ?")
            params.append(person_id)
        if camera_id is not None:
            clauses.append("camera_id = ?")
            params.append(camera_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as connection:
            rows = connection.execute(
                f"SELECT * FROM sightings {where} ORDER BY timestamp DESC",
                params,
            ).fetchall()
        return [_sighting_from_row(row) for row in rows]

    def delete_sightings_for_person(self, person_id: str) -> int:
        with self._lock, self._connect() as connection:
            before = connection.total_changes
            connection.execute("DELETE FROM sightings WHERE person_id = ?", (person_id,))
            return connection.total_changes - before


def create_repository(repository_mode: str, database_path: Path) -> Repository:
    if repository_mode == "memory":
        return InMemoryRepository()
    if repository_mode == "sqlite":
        return SqliteRepository(database_path)
    raise ValueError(f"Unknown repository mode: {repository_mode}")


def _person_from_row(row: sqlite3.Row) -> Person:
    return Person(
        person_id=row["person_id"],
        display_name=row["display_name"],
        active=bool(row["active"]),
        created_at=row["created_at"],
    )


def _sighting_from_row(row: sqlite3.Row) -> Sighting:
    return Sighting(
        sighting_id=row["sighting_id"],
        person_id=row["person_id"],
        camera_id=row["camera_id"],
        timestamp=row["timestamp"],
        score=row["score"],
        face_crop_jpg_base64=row["face_crop_jpg_base64"],
        crop_path=row["crop_path"],
        node_id=row["node_id"],
        received_at=row["received_at"],
    )


def _blob_to_vector(blob: bytes) -> list[float]:
    return np.frombuffer(blob, dtype=np.float32).astype(float).tolist()
