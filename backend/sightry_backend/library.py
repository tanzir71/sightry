from __future__ import annotations

import hashlib
import threading
from dataclasses import dataclass
from pathlib import Path

from .embedding import EmbeddingProvider
from .models import ReferencePhotoCreate
from .repository import Repository


@dataclass(frozen=True)
class ScanEntry:
    path: Path
    person_name: str
    status: str
    reason: str


@dataclass(frozen=True)
class ScanResult:
    ingested: int
    skipped: int
    entries: list[ScanEntry]


class LibraryScanner:
    def __init__(
        self,
        *,
        repository: Repository,
        embedding_provider: EmbeddingProvider,
        library_dir: Path,
    ) -> None:
        self.repository = repository
        self.embedding_provider = embedding_provider
        self.library_dir = library_dir
        self._seen_mtimes: dict[Path, float] = {}

    def scan_once(self, *, force: bool = False) -> ScanResult:
        self.library_dir.mkdir(parents=True, exist_ok=True)
        entries: list[ScanEntry] = []
        ingested = 0
        skipped = 0

        for path in sorted(self._photo_paths()):
            mtime = path.stat().st_mtime
            if not force and self._seen_mtimes.get(path) == mtime:
                continue
            self._seen_mtimes[path] = mtime
            person_name = path.parent.name
            image_bytes = path.read_bytes()
            faces = self.embedding_provider.detect_image_bytes(image_bytes)
            if len(faces) != 1:
                skipped += 1
                reason = "0 faces detected" if len(faces) == 0 else ">1 faces detected"
                entries.append(ScanEntry(path, person_name, "skipped", reason))
                continue

            person = self.repository.get_or_create_person(person_name)  # type: ignore[attr-defined]
            self.repository.delete_reference_photo_by_path(str(path))  # type: ignore[attr-defined]
            if len(self.repository.list_reference_photos(person.person_id)) >= 5:  # type: ignore[attr-defined]
                skipped += 1
                entries.append(
                    ScanEntry(path, person_name, "skipped", "person already has 5 photos")
                )
                continue
            photo = self.repository.add_reference_photo(
                ReferencePhotoCreate(
                    person_id=person.person_id,
                    file_path=str(path),
                    sha256=hashlib.sha256(image_bytes).hexdigest(),
                )
            )
            self.repository.add_embedding(person.person_id, photo.photo_id, faces[0].embedding)
            ingested += 1
            entries.append(ScanEntry(path, person_name, "ingested", "stored"))

        return ScanResult(ingested=ingested, skipped=skipped, entries=entries)

    def _photo_paths(self) -> list[Path]:
        paths: list[Path] = []
        for pattern in ("*.jpg", "*.jpeg", "*.png"):
            paths.extend(self.library_dir.glob(f"*/*{pattern.removeprefix('*')}"))
        return paths


class LibraryScanService:
    def __init__(self, scanner: LibraryScanner, *, interval_seconds: float = 30.0) -> None:
        self.scanner = scanner
        self.interval_seconds = interval_seconds
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="sightry-library-scan", daemon=True)

    def start(self) -> None:
        if not self._thread.is_alive():
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def _run(self) -> None:
        while not self._stop.is_set():
            self.scanner.scan_once()
            self._stop.wait(self.interval_seconds)
