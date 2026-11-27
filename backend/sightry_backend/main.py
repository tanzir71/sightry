from __future__ import annotations

import base64
import hashlib
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from .cameras import (
    CameraConfig,
    delete_camera,
    load_cameras,
    set_camera_enabled,
    update_camera,
    upsert_camera,
)
from .config import Settings
from .embedding import create_embedding_provider, decode_base64_image
from .library import LibraryScanner, LibraryScanService
from .models import (
    Person,
    PersonCreate,
    PersonPhotoUpload,
    PersonProfileCreate,
    ReferencePhoto,
    ReferencePhotoCreate,
    Sighting,
    SightingCreate,
    TargetSyncResponse,
)
from .repository import Repository, create_repository

PACKAGE_DIR = Path(__file__).parent
MAX_REFERENCE_PHOTOS = 5


class PersonUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=160)
    active: bool | None = None


class ReferencePhotoUpload(BaseModel):
    file_name: str | None = Field(default=None, max_length=180)
    face_photo_jpg_base64: str = Field(min_length=1)


class CameraEnableRequest(BaseModel):
    enabled: bool


class CameraUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    source: str | int
    enabled: bool = True
    sample_every_n: int = Field(default=5, ge=1)


def create_app(
    *,
    settings: Settings | None = None,
    repository: Repository | None = None,
) -> FastAPI:
    resolved_settings = settings or Settings.from_env()
    repo = repository or create_repository(
        resolved_settings.repository_mode,
        resolved_settings.database_path,
    )
    provider_bundle = create_embedding_provider(
        embedder=resolved_settings.embedder,
        model_dir=resolved_settings.model_dir,
    )
    provider = provider_bundle.provider
    library_scan_service = LibraryScanService(
        LibraryScanner(
            repository=repo,
            embedding_provider=provider,
            library_dir=resolved_settings.library_dir,
        ),
        interval_seconds=resolved_settings.library_scan_interval_seconds,
    )

    @asynccontextmanager
    async def lifespan(app_instance: FastAPI) -> AsyncIterator[None]:
        app_instance.state.library_scan_service.start()
        app_instance.state.notifier.start()
        # @seam:lifespan-start
        try:
            yield
        finally:
            app_instance.state.library_scan_service.stop()
            app_instance.state.notifier.stop()
            # @seam:lifespan-stop

    app = FastAPI(title="Sightry", version="0.1.0", lifespan=lifespan)
    app.state.settings = resolved_settings
    app.state.repository = repo
    app.state.embedding_provider = provider
    app.state.embedder_mode = provider_bundle.mode
    app.state.embedder_warning = provider_bundle.warning
    app.state.library_scan_service = library_scan_service
    from .events import InMemoryEventBus, event_from_sighting

    event_bus = InMemoryEventBus()
    app.state.event_bus = event_bus
    from .contracts import NOTIFY_FILE_NAME, NotifyConfig
    from .notify.config import load_notify_config
    from .notify.notifier import Notifier, build_senders

    notify_path = resolved_settings.notify_config_path or (
        resolved_settings.data_dir / NOTIFY_FILE_NAME
    )
    app.state.notify_warning = None
    try:
        notify_config = load_notify_config(notify_path)
    except ValueError as error:
        notify_config = NotifyConfig()
        app.state.notify_warning = f"notify.yaml ignored: {error}"
    notifier = Notifier(build_senders(notify_config))
    event_bus.add_listener(notifier.handle)
    app.state.notifier = notifier
    # @seam:compose

    templates = Jinja2Templates(directory=str(PACKAGE_DIR / "templates"))
    app.mount("/static", StaticFiles(directory=str(PACKAGE_DIR / "static")), name="static")

    @app.get("/health")
    def health() -> dict[str, str | None]:
        return {
            "status": "ok",
            "app": "Sightry",
            "repository": resolved_settings.repository_mode,
            "embedder": provider_bundle.mode,
            "warning": provider_bundle.warning,
        }

    @app.get("/", response_class=HTMLResponse)
    def dashboard(request: Request):
        return templates.TemplateResponse(
            request,
            "index.html",
            _template_context(request, repo, resolved_settings, provider_bundle.warning),
        )

    @app.get("/people", response_class=HTMLResponse)
    def people_page(request: Request):
        return templates.TemplateResponse(
            request,
            "people.html",
            _template_context(request, repo, resolved_settings, provider_bundle.warning),
        )

    @app.get("/events", response_class=HTMLResponse)
    def events_page(
        request: Request,
        person_id: str | None = None,
        camera_id: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ):
        context = _template_context(request, repo, resolved_settings, provider_bundle.warning)
        context["sightings"] = repo.list_sightings(
            person_id=person_id,
            camera_id=camera_id,
            date_from=date_from,
            date_to=date_to,
        )
        context["filters"] = {
            "person_id": person_id or "",
            "camera_id": camera_id or "",
            "date_from": date_from.isoformat() if date_from else "",
            "date_to": date_to.isoformat() if date_to else "",
        }
        return templates.TemplateResponse(request, "events.html", context)

    @app.get("/cameras", response_class=HTMLResponse)
    def cameras_page(request: Request):
        context = _template_context(request, repo, resolved_settings, provider_bundle.warning)
        context["cameras"] = load_cameras(resolved_settings.camera_config_path)
        return templates.TemplateResponse(request, "cameras.html", context)

    @app.post("/api/people", response_model=Person, status_code=status.HTTP_201_CREATED)
    def create_person_from_photo(upload: PersonPhotoUpload) -> Person:
        return _create_person_with_photo(upload, repo, provider, resolved_settings)

    @app.post("/api/people/upload", response_model=Person, status_code=status.HTTP_201_CREATED)
    async def create_person_from_upload(
        display_name: Annotated[str, Form()],
        photo: Annotated[UploadFile, File()],
        active: Annotated[bool, Form()] = True,
    ) -> Person:
        return _create_person_with_image_bytes(
            display_name=display_name,
            active=active,
            image_bytes=await photo.read(),
            file_name=photo.filename or "reference.jpg",
            repo=repo,
            provider=provider,
            settings=resolved_settings,
        )

    @app.patch("/api/people/{person_id}", response_model=Person)
    def update_person(person_id: str, update: PersonUpdate) -> Person:
        try:
            return repo.update_person(
                person_id,
                display_name=update.display_name,
                active=update.active,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="person not found",
            ) from exc

    @app.delete("/api/people/{person_id}")
    def delete_person(person_id: str) -> dict[str, int | bool]:
        crop_paths = [
            Path(sighting.crop_path)
            for sighting in repo.list_sightings(person_id=person_id)
            if sighting.crop_path
        ]
        deleted_crop_count = _delete_crop_paths(crop_paths)
        repo.delete_person(person_id)
        return {"deleted": True, "deleted_crop_count": deleted_crop_count}

    @app.get("/api/people/{person_id}/photos")
    def list_person_photos(person_id: str) -> dict[str, list[dict]]:
        return {
            "photos": [
                photo.model_dump(mode="json") for photo in repo.list_reference_photos(person_id)
            ]
        }

    @app.post(
        "/api/people/{person_id}/photos",
        status_code=status.HTTP_201_CREATED,
    )
    def add_person_photo(person_id: str, upload: ReferencePhotoUpload) -> dict[str, object]:
        person = repo.get_person(person_id)
        if person is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="person not found",
            )
        if len(repo.list_reference_photos(person_id)) >= MAX_REFERENCE_PHOTOS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each person must have 1-5 reference photos",
            )
        photo = _add_reference_photo_for_person(
            person,
            upload.face_photo_jpg_base64,
            upload.file_name,
            repo,
            provider,
            resolved_settings,
        )
        return {"photo": photo.model_dump(mode="json")}

    @app.post(
        "/api/people/{person_id}/photos/upload",
        status_code=status.HTTP_201_CREATED,
    )
    async def add_person_photo_upload(
        person_id: str,
        photo: Annotated[UploadFile, File()],
        file_name: Annotated[str | None, Form()] = None,
    ) -> dict[str, object]:
        person = repo.get_person(person_id)
        if person is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="person not found",
            )
        if len(repo.list_reference_photos(person_id)) >= MAX_REFERENCE_PHOTOS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each person must have 1-5 reference photos",
            )
        photo_model = _add_reference_photo_bytes_for_person(
            person,
            await photo.read(),
            file_name or photo.filename or "reference.jpg",
            repo,
            provider,
            resolved_settings,
        )
        return {"photo": photo_model.model_dump(mode="json")}

    @app.delete("/api/people/{person_id}/photos/{photo_id}")
    def delete_person_photo(person_id: str, photo_id: str) -> dict[str, bool]:
        removed = repo.delete_reference_photo(person_id, photo_id)
        if not removed:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="photo not found")
        return {"deleted": True}

    @app.post("/profiles", response_model=Person, status_code=status.HTTP_201_CREATED)
    def create_profile(profile: PersonProfileCreate) -> Person:
        return repo.create_profile(profile)  # type: ignore[attr-defined]

    @app.post("/profiles/photo", response_model=Person, status_code=status.HTTP_201_CREATED)
    def create_profile_from_photo(upload: PersonPhotoUpload) -> Person:
        return _create_person_with_photo(upload, repo, provider, resolved_settings)

    @app.get("/targets", response_model=TargetSyncResponse)
    def targets() -> TargetSyncResponse:
        return TargetSyncResponse(targets=repo.list_active_targets())

    @app.get("/api/cameras")
    def api_cameras() -> dict[str, list[dict]]:
        return {
            "cameras": [
                camera.model_dump() for camera in load_cameras(resolved_settings.camera_config_path)
            ]
        }

    @app.post("/api/cameras", status_code=status.HTTP_201_CREATED)
    def create_camera(camera: CameraConfig) -> CameraConfig:
        return upsert_camera(resolved_settings.camera_config_path, camera)

    @app.patch("/api/cameras/{camera_id}")
    def patch_camera(camera_id: str, camera: CameraUpdateRequest) -> CameraConfig:
        try:
            return update_camera(
                resolved_settings.camera_config_path,
                camera_id,
                CameraConfig(id=camera_id, **camera.model_dump()),
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="camera not found",
            ) from exc

    @app.post("/api/cameras/{camera_id}/enable")
    def enable_camera(camera_id: str, request: CameraEnableRequest) -> CameraConfig:
        try:
            return set_camera_enabled(
                resolved_settings.camera_config_path,
                camera_id,
                request.enabled,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="camera not found",
            ) from exc

    @app.delete("/api/cameras/{camera_id}")
    def remove_camera(camera_id: str) -> dict[str, bool]:
        deleted = delete_camera(resolved_settings.camera_config_path, camera_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="camera not found",
            )
        return {"deleted": True}

    @app.post("/alerts", response_model=Sighting, status_code=status.HTTP_201_CREATED)
    def create_alert(sighting: SightingCreate) -> Sighting:
        crop_path = _store_crop_if_enabled(sighting, resolved_settings)
        if crop_path is not None:
            sighting = sighting.model_copy(update={"crop_path": str(crop_path)})
        created = repo.create_sighting(sighting)
        person = repo.get_person(created.person_id)
        person_name = person.display_name if person else created.person_id
        event_bus.publish(event_from_sighting(created, person_name))
        # @seam:after-alert
        return created

    @app.get("/sightings", response_model=list[Sighting])
    def sightings() -> list[Sighting]:
        return repo.list_sightings()

    @app.get("/api/sightings")
    def api_sightings(
        person_id: str | None = None,
        camera_id: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> dict[str, list[dict]]:
        return {
            "sightings": [
                sighting.model_dump(mode="json")
                for sighting in repo.list_sightings(
                    person_id=person_id,
                    camera_id=camera_id,
                    date_from=date_from,
                    date_to=date_to,
                )
            ]
        }

    @app.get("/api/sightings/{sighting_id}/crop")
    def sighting_crop(sighting_id: str) -> FileResponse:
        for sighting in repo.list_sightings():
            if sighting.sighting_id == sighting_id and sighting.crop_path:
                crop_path = Path(sighting.crop_path)
                if crop_path.exists():
                    return FileResponse(crop_path, media_type="image/jpeg")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="crop not found")

    @app.post("/api/people/{person_id}/sightings/delete")
    def delete_sightings_for_person(person_id: str) -> dict[str, int]:
        return {"deleted": repo.delete_sightings_for_person(person_id)}  # type: ignore[attr-defined]

    @app.post("/api/library/scan")
    def scan_library() -> dict[str, object]:
        scanner = LibraryScanner(
            repository=repo,
            embedding_provider=provider,
            library_dir=resolved_settings.library_dir,
        )
        result = scanner.scan_once()
        return {
            "ingested": result.ingested,
            "skipped": result.skipped,
            "entries": [
                {
                    "path": str(entry.path),
                    "person_name": entry.person_name,
                    "status": entry.status,
                    "reason": entry.reason,
                }
                for entry in result.entries
            ],
        }

    from fastapi.responses import StreamingResponse

    from .contracts import SSE_MEDIA_TYPE, SSE_ROUTE
    from .sse import stream_events

    @app.get(SSE_ROUTE)
    def events_stream(limit: int | None = None) -> StreamingResponse:
        return StreamingResponse(stream_events(event_bus, limit=limit), media_type=SSE_MEDIA_TYPE)

    # @seam:routes
    return app


def _template_context(
    request: Request,
    repo: Repository,
    settings: Settings,
    warning: str | None,
) -> dict[str, object]:
    people = repo.list_people()
    return {
        "request": request,
        "people": people,
        "photos_by_person": {
            person.person_id: repo.list_reference_photos(person.person_id) for person in people
        },
        "targets": repo.list_active_targets(),
        "sightings": repo.list_sightings(),
        "cameras": load_cameras(settings.camera_config_path),
        "settings": settings,
        "warning": warning,
    }


def _create_person_with_photo(
    upload: PersonPhotoUpload,
    repo: Repository,
    provider,
    settings: Settings,
) -> Person:
    try:
        image_bytes = decode_base64_image(upload.face_photo_jpg_base64)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _create_person_with_image_bytes(
        display_name=upload.display_name,
        active=upload.active,
        image_bytes=image_bytes,
        file_name=None,
        repo=repo,
        provider=provider,
        settings=settings,
    )


def _create_person_with_image_bytes(
    *,
    display_name: str,
    active: bool,
    image_bytes: bytes,
    file_name: str | None,
    repo: Repository,
    provider,
    settings: Settings,
) -> Person:
    try:
        faces = provider.detect_image_bytes(image_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if len(faces) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expected exactly one face, found {len(faces)}",
        )

    person = repo.create_person(PersonCreate(display_name=display_name, active=active))
    _store_reference_photo(
        person=person,
        file_name=file_name or f"{person.person_id}.jpg",
        image_bytes=image_bytes,
        embedding=faces[0].embedding,
        repo=repo,
        settings=settings,
    )
    return person


def _add_reference_photo_for_person(
    person: Person,
    face_photo_jpg_base64: str,
    file_name: str | None,
    repo: Repository,
    provider,
    settings: Settings,
) -> ReferencePhoto:
    try:
        image_bytes = decode_base64_image(face_photo_jpg_base64)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _add_reference_photo_bytes_for_person(
        person,
        image_bytes,
        file_name,
        repo,
        provider,
        settings,
    )


def _add_reference_photo_bytes_for_person(
    person: Person,
    image_bytes: bytes,
    file_name: str | None,
    repo: Repository,
    provider,
    settings: Settings,
) -> ReferencePhoto:
    try:
        faces = provider.detect_image_bytes(image_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if len(faces) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expected exactly one face, found {len(faces)}",
        )
    generated_name = (
        file_name
        or f"{person.person_id}-{len(repo.list_reference_photos(person.person_id)) + 1}.jpg"
    )
    return _store_reference_photo(
        person=person,
        file_name=generated_name,
        image_bytes=image_bytes,
        embedding=faces[0].embedding,
        repo=repo,
        settings=settings,
    )


def _store_reference_photo(
    *,
    person: Person,
    file_name: str,
    image_bytes: bytes,
    embedding: list[float],
    repo: Repository,
    settings: Settings,
) -> ReferencePhoto:
    safe_file_name = Path(file_name).name or f"{person.person_id}.jpg"
    photo_dir = settings.library_dir / person.display_name
    photo_dir.mkdir(parents=True, exist_ok=True)
    photo_path = photo_dir / safe_file_name
    photo_path.write_bytes(image_bytes)
    repo.delete_reference_photo_by_path(str(photo_path))
    photo = repo.add_reference_photo(
        ReferencePhotoCreate(
            person_id=person.person_id,
            file_path=str(photo_path),
            sha256=hashlib.sha256(image_bytes).hexdigest(),
        )
    )
    repo.add_embedding(person.person_id, photo.photo_id, embedding)
    return photo


def _store_crop_if_enabled(sighting: SightingCreate, settings: Settings) -> Path | None:
    if not settings.store_crops:
        return None
    try:
        crop = base64.b64decode(sighting.face_crop_jpg_base64, validate=True)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="invalid crop base64"
        ) from exc
    settings.sightings_dir.mkdir(parents=True, exist_ok=True)
    timestamp = _safe_timestamp(sighting.timestamp)
    path = settings.sightings_dir / f"{timestamp}-{sighting.person_id}-{sighting.camera_id}.jpg"
    path.write_bytes(crop)
    return path


def _delete_crop_paths(paths: list[Path]) -> int:
    deleted = 0
    for path in paths:
        try:
            if path.exists():
                path.unlink()
                deleted += 1
        except OSError:
            continue
    return deleted


def _safe_timestamp(value: datetime) -> str:
    return value.isoformat().replace(":", "").replace("+", "Z")


def run() -> None:
    settings = Settings.from_env()
    uvicorn.run(
        "sightry_backend.main:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
    )


app = create_app()
