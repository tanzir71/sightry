# Sightry v0.2: overview

> Planner-owned. The executor reads this for context only; it never edits it.

## Product

Sightry matches faces from home cameras against a small library of people the user chooses and
sends debounced alerts, with nothing uploaded. v0.1 is a Windows desktop client plus a local
FastAPI dashboard. v0.2 makes it integrable and viewable from GitHub Pages:

1. The backend publishes every confirmed sighting on an in-process event bus, streams it as
   Server-Sent Events, and fans it out to Apprise URLs and signed JSON webhooks (Home
   Assistant, n8n, ntfy, Discord, Telegram and the other services Apprise supports).
2. **Sightry Web** (`site/app/`) runs the whole recognition loop inside a browser tab: YuNet face
   detection and SFace embeddings on onnxruntime-web (WebAssembly), people stored in IndexedDB,
   the same 2-of-3 + 60 s cooldown alert gate as the client, browser notifications, and a
   read-only viewer for exported session reports.
3. The landing page, the synthetic demo and Sightry Web deploy to
   `https://tanzir71.github.io/sightry/` from a GitHub Actions workflow.

Design source: Figma file "Sightry" (key `4jLlu8apla7lngXvNwzWav`), page "Web app · GitHub
Pages" (first run, enroll, watch, report viewer, mobile watch). Flat colour only: no gradients,
no shadows, no italics.

## Requirements (EARS)

| Id | Requirement |
|---|---|
| R1 | WHEN the backend records a sighting through POST /alerts THE SYSTEM SHALL publish a SightingEvent carrying the person's display name on the in-process event bus. |
| R2 | WHILE a client is connected to GET /api/events/stream THE SYSTEM SHALL deliver each published event as an SSE `sighting` event and send a keep-alive comment at least every 15 seconds. |
| R3 | WHERE notify.yaml lists webhooks THE SYSTEM SHALL POST each event as compact JSON and, when a secret is set, sign it with HMAC-SHA256 in X-Sightry-Signature. |
| R4 | WHERE notify.yaml lists Apprise URLs THE SYSTEM SHALL send "<name> seen at <camera> · score <s>" to each, attaching the face crop only when attach_thumbnail is true. |
| R5 | IF notify.yaml is malformed THEN THE SYSTEM SHALL start with no targets and record a warning, and IF a sender fails THEN THE SYSTEM SHALL count it and continue with the other senders. |
| R6 | THE SYSTEM SHALL deliver notifications on a background thread so that POST /alerts never waits on a network call. |
| R7 | WHEN Sightry Web loads THE SYSTEM SHALL fetch the runtime and both models from its own origin only, show per-asset progress, and then show how many network requests were made since the models loaded. |
| R8 | WHILE a camera or video file is running THE SYSTEM SHALL sample a frame every 250 ms, detect up to 5 faces, embed each and match it against enrolled people at the user's threshold (0.30-0.60, default 0.40). |
| R9 | WHEN the same person matches in 2 of the last 3 samples and was not alerted in the last 60 s THE SYSTEM SHALL record a sighting and, if enabled and permitted, show a browser notification. |
| R10 | THE SYSTEM SHALL keep enrolled people (name plus at most 5 embeddings) only in this browser's IndexedDB, never store frames or crops, and count unknown faces as dropped. |
| R11 | WHEN the user exports a session THE SYSTEM SHALL download a sightry-report/v1 JSON file with names, times, scores and the dropped count, and the report viewer SHALL open such a file read-only and reject malformed files with a clear message. |
| R12 | THE SYSTEM SHALL serve the landing page, the demo and Sightry Web from a GitHub Pages project path, with the runtime and models fetched and SHA-256 checked in CI. |
| R13 | THE SYSTEM SHALL render Sightry Web flat (no gradients, shadows or italics) after the Figma web app page, with no inline styles or inline scripts, under a strict Content-Security-Policy. |

## Non-goals

- No change to the desktop client, the dashboard templates or the backend embedding model in
  this handover (the backend still uses its 512-d InsightFace embedder).
- No MQTT or Home Assistant discovery, no Frigate companion, no Docker image, no ONVIF, no LAN
  PIN. These are the next phases (see "Later phases").
- No landing-page redesign from Figma in this handover; T022 only fixes paths and adds the
  Web app link.
- No cloud service, account, analytics or third-party request from Sightry Web.

## Assumptions

- Executor: DeepSeek built into the user's IDE (Trae, Cursor, Kilo Code, Antigravity or
  similar), one fresh chat per card, driven by `run-loop.ps1` with the `ide` harness. No API
  key is needed.
- The loop runs on the Windows machine that holds `D:\claude-upgrade-26\sightry`, with
  Python 3.11+, Node 22+ and git on PATH, and network access to pypi, jsdelivr and Hugging Face
  for the init step.
- Default branch is `main`; GitHub Pages is set to "GitHub Actions" as its source in the repo
  settings (a one-time click by the user).
- Model choice: YuNet 2023mar (MIT, 0.2 MB) and SFace 2021dec int8 (Apache-2.0, 9.9 MB) from the
  OpenCV Zoo mirrors on Hugging Face, pinned by SHA-256. The planner validated decode, alignment
  and embeddings against OpenCV's FaceDetectorYN and FaceRecognizerSF before writing the cards.
- The planner wrote and ran every test and every reference implementation in the cards. Build
  cards therefore give the code verbatim; the executor's job is to apply it, run the gates and
  fix platform-specific failures (Windows paths, line endings) inside its files.

## Stack (pinned)

| Tool | Version | Used for |
|---|---|---|
| Python | 3.11+ | Backend (FastAPI, pydantic 2, httpx, PyYAML), scripts, pytest |
| apprise | >=1.9.0 | Notification fan-out (new dependency, T001) |
| ruff | >=0.6.0 | Lint and format check (line length 100) |
| Node | 22+ | Runs the Sightry Web unit tests (`node --test`) |
| onnxruntime-web | 1.31.1 | `ort.wasm.bundle.min.mjs` + `ort-wasm-simd-threaded.wasm`, single thread |
| YuNet | 2023mar | Face detector, input 640x640 BGR |
| SFace | 2021dec int8 | Face embedder, input 112x112 RGB, 128-d output |

Commands used in cards (copy these exactly):

| Purpose | Command |
|---|---|
| Install | `python -m pip install -e ".[dev]"` |
| Fetch web assets | `python scripts/fetch_web_assets.py` |
| Backend tests (one file) | `python -m pytest backend/tests/<file>.py -p no:cacheprovider` |
| Backend tests (all) | `python -m pytest -p no:cacheprovider` |
| Lint | `python -m ruff check <paths>` and `python -m ruff format --check <paths>` |
| Web tests (one file) | `node --test --test-reporter=tap site/app/tests/<file>.test.js` |
| Web tests (all) | `node --test --test-reporter=tap "site/app/tests/*.test.js"` |
| Gate for a card | `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card <ID>` |

## Module map

| Module | Paths | Responsibility | Provides | Consumes |
|---|---|---|---|---|
| contracts | `backend/sightry_backend/contracts.py`, `site/app/js/contracts.js` | Shared names, models, ports, constants (planner-owned) | - | - |
| events | `backend/sightry_backend/events.py` | In-process pub/sub for SightingEvent | InMemoryEventBus, event_from_sighting | - |
| sse | `backend/sightry_backend/sse.py` | SSE formatting and the stream generator | format_sse, stream_events | - |
| notify | `backend/sightry_backend/notify/**` | notify.yaml, webhook and Apprise senders, background notifier | load_notify_config, WebhookSender, AppriseSender, Notifier, build_senders | - |
| api | `backend/sightry_backend/main.py`, `config.py` | Existing FastAPI app; composition root for the backend seams | create_app | events, sse, notify |
| assets | `scripts/fetch_web_assets.py` | Pinned, hash-checked download of runtime and models | web assets | - |
| web-core | `site/app/js/{decode,preprocess,align,match,store,report,runtime,pipeline}.js` | Pure recognition, storage and report logic (Node-testable) | see contracts.js module map | web assets |
| web-ui | `site/app/js/views/**`, `site/app/app.css` | HTML-string views and the flat stylesheet | escapeHtml, render* | - |
| web-app | `site/app/js/app.js`, `site/app/index.html`, `site/app/package.json` | Page, CSP, composition root (DOM, camera, IndexedDB, notifications) | boot | web-core, web-ui |
| site | `site/index.html`, `site/demo/**`, `.github/workflows/pages.yml` | Landing, demo, Pages deployment | - | - |

## Seam matrix

| Seam | Producer -> consumer | Type | Where |
|---|---|---|---|
| S001 | events -> api | wire-call | `# @seam:compose`, `# @seam:after-alert` in main.py |
| S002 | sse -> api | register | `# @seam:routes` in main.py |
| S003 | notify -> api | compose | `# @seam:compose`, `# @seam:lifespan-start`, `# @seam:lifespan-stop` |
| S004 | assets -> web-core | contract-test | `site/app/tests/smoke-models.test.js` (real runtime and models) |
| S005 | web-core, web-ui -> web-app | compose | `// @seam:compose` in app.js |

## Data flow

Backend: client node -> `POST /alerts` -> repository -> `event_from_sighting` ->
`InMemoryEventBus.publish` -> (a) each SSE subscriber queue -> `GET /api/events/stream`;
(b) `Notifier.handle` -> notifier queue -> worker thread -> Apprise / webhook senders.

Sightry Web: video element -> 640x640 letterboxed canvas -> BGR tensor -> YuNet -> `decodeYunet`
-> `nms` -> per face `similarityTransform` -> 112x112 aligned crop canvas -> RGB tensor -> SFace
-> `l2normalize` -> `bestMatch` against IndexedDB people -> `createAlertGate` -> sighting list,
browser notification, export report. Frames and crops live only in canvases.

## Phases

| Phase | Cards | Ends with |
|---|---|---|
| 0 Baseline | C0 | existing suite green |
| 1 Skeletons | T001, T002 | C1 |
| 2 Backend events and notifications | T003-T008, S001-S003 | C2 |
| 3 Sightry Web core | T009-T017, S004 | C3 |
| 4 Sightry Web UI and GitHub Pages | T018-T022, S005 | C4 |

## v0.3 design upgrade (phases 5-8)

v0.2 delivered the features, but the landing page was out of its scope and Sightry Web's CSS was a
token-based approximation that was never compared with the Figma frames. v0.3 rebuilds the landing
page and restyles Sightry Web from code the planner rendered in headless Chrome and compared with
Figma screenshots (desktop landing sections within 1 px of the frame heights, mobile within a few
px). Cards give that code verbatim; the executor's job is to place it exactly.

| ID | Requirement |
|---|---|
| R20 | THE SYSTEM SHALL style the landing page and Sightry Web from one UI kit (`site/assets/ui/tokens.css`, `site/assets/ui/components.css`) whose values equal the Figma variables and text styles. |
| R21 | WHEN the landing page is opened at 1440 px or 390 px wide THE SYSTEM SHALL show the sections, copy and layout of the Figma page "Landing" (frames Desktop and Mobile), reflowing at 1279, 1023 and 767 px. |
| R22 | THE SYSTEM SHALL ship the Sightry logo, favicons (SVG, ICO, Apple touch, 192, 512, maskable 512), a web manifest and a 1200x630 social card exported from the Figma file. |
| R23 | WHILE the user enrolls a person THE SYSTEM SHALL show face-size, light and one-face checks and a pose prompt per shot, and SHALL accept photos by drag and drop or, in Chrome and Edge, from a folder. |
| R24 | THE SYSTEM SHALL record a camera name on every sighting (`Webcam` or `Video file`) and keep reading v0.2 reports. |
| R25 | THE SYSTEM SHALL render Sightry Web after the Figma frames First run, Enroll, Watch, Report viewer and Mobile · watch, with no inline styles and no network request after the models load. |

Assumptions for v0.3:

- Art is planner-provided and hash-checked by `backend/tests/test_ui_assets.py` against
  `site/assets/MANIFEST.json`: fonts (Host Grotesk, Geist Mono, OFL-1.1, from @fontsource 5.3.0),
  the 35-icon sprite, the pixel-mosaic portraits, the logo, favicons, manifest and social card.
  Cards write code only.
- Figma shows only the first FAQ answer; the planner wrote the other four.
- Landing copy follows Figma, including features planned for later phases (Docker, uvx, MQTT,
  Frigate, OpenVINO).
- The first-run screen shows the real download sizes (runtime 14.9 MB, YuNet 0.2 MB, SFace 9.9 MB)
  instead of Figma's sample numbers.
- The enroll lock note reads "Photos never leave this browser. Remove a person to delete their
  shots." because shots are kept as embeddings, not images.
- S102 is about 7K tokens (above the 6K guideline) because `app.js` is one composition closure;
  splitting it would mean refactoring verified code. Accepted.

| Phase | Cards | Ends with |
|---|---|---|
| 5 Design baseline | C100 | C100 |
| 6 UI kit | T101, T102 | C101 |
| 7 Landing page | T110-T116 | C110 |
| 8 Sightry Web restyle | T120-T126, S102 | C120 |

Module map additions: `ui-kit` = `site/assets/ui/*.css`; `site` now also owns `site/landing.css`
and `site/main.js`; `web-core` gains `site/app/js/quality.js`. Seam S102 joins web-core and web-ui
into `app.js`.

## Later phases (not in this handover; ask the planner to extend)

1. Local dashboard, onboarding wizard, tray window and alert surfaces from the Figma file (the landing page and Sightry Web are phases 5-8 above).
2. Backend switch to SFace (128-d) so enrolments export between Sightry Web and the desktop app
   (`EMBEDDING_DIMENSIONS = 512` is hard-coded in `models.py` today).
3. MQTT with Home Assistant discovery; Frigate companion mode (subscribe to Frigate events,
   label known faces).
4. Docker image and `uv` install; ONVIF discovery; LAN dashboard PIN; PRIVACY-DESIGN.md.

## Running with an IDE executor (no API key)

`loop.config.json` defaults to the `ide` harness. For each card the loop rewrites
`handover/.run/CURRENT.md` (rules, contracts and the card in one file) and waits. Open a **new**
chat in the IDE with this repo as the workspace, point it at `handover/START.md` (always the
same file; it sends the agent to CURRENT.md), let DeepSeek work until
it reports `GATE PASS <ID>` or writes a BLOCKED entry, then press Enter in the loop window. The
loop then runs the gate itself and commits or stashes. See `handover/README.md`.

## Glossary

| Term | Meaning |
|---|---|
| Sighting | A confirmed match of a known person on a camera, after the alert gate |
| Alert gate | 2 matching samples inside the last 3, then a 60 s per-person cooldown |
| Dropped | A face that matched nobody; it is counted and discarded immediately |
| Letterbox | The video frame scaled into the top-left of a 640x640 square, the rest black |
| Embedding | 128 floats from SFace, L2-normalised; compared by cosine similarity |
