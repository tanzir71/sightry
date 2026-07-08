from __future__ import annotations

import base64
import hashlib
from datetime import datetime
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .cameras import CameraConfig, load_cameras, upsert_camera
from .config import Settings
from .embedding import create_embedding_provider, decode_base64_image
from .library import LibraryScanner
from .models import (
    Person,
    PersonCreate,
    PersonPhotoUpload,
    PersonProfileCreate,
    ReferencePhotoCreate,
    Sighting,
    SightingCreate,
    TargetSyncResponse,
)
from .repository import Repository, create_repository

PACKAGE_DIR = Path(__file__).parent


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

    app = FastAPI(title="Sightry", version="0.1.0")
    app.state.settings = resolved_settings
    app.state.repository = repo
    app.state.embedding_provider = provider
    app.state.embedder_mode = provider_bundle.mode
    app.state.embedder_warning = provider_bundle.warning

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
    ):
        context = _template_context(request, repo, resolved_settings, provider_bundle.warning)
        context["sightings"] = repo.list_sightings(person_id=person_id, camera_id=camera_id)
        return templates.TemplateResponse(request, "events.html", context)

    @app.get("/cameras", response_class=HTMLResponse)
    def cameras_page(request: Request):
        context = _template_context(request, repo, resolved_settings, provider_bundle.warning)
        context["cameras"] = load_cameras(resolved_settings.camera_config_path)
        return templates.TemplateResponse(request, "cameras.html", context)

    @app.post("/api/people", response_model=Person, status_code=status.HTTP_201_CREATED)
    def create_person_from_photo(upload: PersonPhotoUpload) -> Person:
        return _create_person_with_photo(upload, repo, provider, resolved_settings)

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

    @app.post("/alerts", response_model=Sighting, status_code=status.HTTP_201_CREATED)
    def create_alert(sighting: SightingCreate) -> Sighting:
        crop_path = _store_crop_if_enabled(sighting, resolved_settings)
        if crop_path is not None:
            sighting = sighting.model_copy(update={"crop_path": str(crop_path)})
        return repo.create_sighting(sighting)

    @app.get("/sightings", response_model=list[Sighting])
    def sightings() -> list[Sighting]:
        return repo.list_sightings()

    @app.get("/api/sightings")
    def api_sightings(
        person_id: str | None = None,
        camera_id: str | None = None,
    ) -> dict[str, list[dict]]:
        return {
            "sightings": [
                sighting.model_dump(mode="json")
                for sighting in repo.list_sightings(person_id=person_id, camera_id=camera_id)
            ]
        }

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

    return app


def _template_context(
    request: Request,
    repo: Repository,
    settings: Settings,
    warning: str | None,
) -> dict[str, object]:
    return {
        "request": request,
        "people": repo.list_people(),  # type: ignore[attr-defined]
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
        faces = provider.detect_image_bytes(image_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if len(faces) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expected exactly one face, found {len(faces)}",
        )

    person = repo.create_person(
        PersonCreate(display_name=upload.display_name, active=upload.active)
    )
    photo_dir = settings.library_dir / upload.display_name
    photo_dir.mkdir(parents=True, exist_ok=True)
    photo_path = photo_dir / f"{person.person_id}.jpg"
    photo_path.write_bytes(image_bytes)
    photo = repo.add_reference_photo(  # type: ignore[attr-defined]
        ReferencePhotoCreate(
            person_id=person.person_id,
            file_path=str(photo_path),
            sha256=hashlib.sha256(image_bytes).hexdigest(),
        )
    )
    repo.add_embedding(person.person_id, photo.photo_id, faces[0].embedding)  # type: ignore[attr-defined]
    return person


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
