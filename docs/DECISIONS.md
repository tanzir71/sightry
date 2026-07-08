# Sightry v1 Decisions

- 2026-07-08: The root project is implemented as `sightry_backend` and `sightry_client` from the start because this workspace only contains `sample/` as reference, not a live AmberMesh package to preserve.
- 2026-07-08: Tests default to the mock embedder. InsightFace is wrapped behind guarded imports so the app remains import-safe and usable when model downloads or package installation are unavailable.
- 2026-07-08: SQLite is the default runtime repository. Supabase is left out of the active Sightry v1 path because the spec says it must not be a v1 dependency.
- 2026-07-08: Dashboard UI is server-rendered Jinja2 with htmx-friendly forms and no frontend build step.
- 2026-07-08: `sample/` remains ignored and is treated only as behavioral reference.
- 2026-07-08: Dashboard form submissions use htmx JSON encoding against the same API routes covered by httpx/TestClient tests, keeping the app buildless while avoiding a separate form-only controller layer.
