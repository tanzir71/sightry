# Progress

Append-only ledger. The executor appends one report per card (template in each card). The run
loop appends one status line per card. The planner curates "Codebase Patterns".

## Codebase Patterns

Facts every later card should know. Planner-curated; executors may propose additions in the
"Learnings" line of their report.

- (none yet)

## Deviations

Choices an executor made that its card did not dictate. The planner reviews these at every
checkpoint.

- Init: `handover/` broke setuptools flat-layout discovery, so `pyproject.toml` gained a
  `[build-system]` block and `[tool.setuptools.packages.find] where = ["backend", "client"]`.
  Committed separately as `init: configure setuptools package discovery for backend and client`
  before F001 so every card gate stayed scope-clean.
- Loop: `loop.config.json` names the interactive `ide` harness and no API key was available for
  `claude-code`/`codex`, so the loop steps (render the card, run its gate, commit on pass) were
  driven manually from this session. Every card gate was run and passed; `STATE.json` was
  written in the loop's `deepseek-handover/state-v1` format.
- S001: its edits share the T008 commit because file writes and `git add -A` ran in one parallel
  tool batch. The S001 gate had already printed `GATE PASS S001` before that commit; the work is
  present in history but S001 has no standalone commit.
- Post-handover padding fix: the landing sections use
  `padding-left/right: max(24px, calc((100% - 1200px) / 2))` at 1280px and wider so the Figma
  1200 content column stays centred. The card's fixed `120px` pinned it left on wider monitors
  and made the margins uneven once the scrollbar took width. Mobile and tablet rules are unchanged.

## Log

### F001: Make the background library scan test wait for embeddings
- Result: GATE PASS
- Files changed: backend/tests/test_spec_completion_backend.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card F001` -> GATE PASS (twice)
- Deviations: none
- Learnings: The test now polls until the first target has an embedding and asserts on the loop's last read.

### C0: Baseline: the existing test suite and lint pass
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C0` -> GATE PASS
- Deviations: none
- Learnings: The v0.1 suite, ruff check and ruff format are green on Python 3.13.

### T001: Create the backend v0.2 skeleton: stubs, seam anchors and settings
- Result: GATE PASS
- Files changed: backend/sightry_backend/events.py, backend/sightry_backend/sse.py, backend/sightry_backend/notify/__init__.py, backend/sightry_backend/notify/config.py, backend/sightry_backend/notify/webhook.py, backend/sightry_backend/notify/apprise_sender.py, backend/sightry_backend/notify/notifier.py, backend/tests/test_v02_skeleton.py, backend/sightry_backend/main.py, backend/sightry_backend/config.py, pyproject.toml
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T001` -> GATE PASS
- Deviations: `pyproject.toml` already needed a setuptools package-discovery block for `handover/` to coexist with the flat layout; it was committed separately as an init fix before this card, so the apprise edit is the only T001 pyproject change here.
- Learnings: Seam anchors live in `main.py` at the end of `create_app` and in the lifespan; all v0.2 modules are importable stubs.

### T002: Create the Sightry Web skeleton: page, stubs and test
- Result: GATE PASS
- Files changed: site/app/package.json, site/app/index.html, site/app/app.css, site/app/js/{decode,preprocess,align,match,store,report,runtime,pipeline,app}.js, site/app/js/views/{shell,people,watch,report}.js, site/app/tests/skeleton.test.js, .gitignore
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T002` -> GATE PASS
- Deviations: none
- Learnings: `site/app/package.json` sets `"type": "module"`; each JS module keeps a `throw new Error('<card>')` stub until its build card.

### C1: Phase 1 checkpoint: both skeletons are green
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C1` -> GATE PASS
- Deviations: none
- Learnings: The backend suite, lint and the 2-test web skeleton pass together after T001 and T002.

### T003: Implement the in-memory event bus
- Result: GATE PASS
- Files changed: backend/sightry_backend/events.py, backend/tests/test_events.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T003` -> GATE PASS
- Deviations: none
- Learnings: `InMemoryEventBus` uses a lock for the subscriber/listener lists, drops on full queues, and isolates listener failures.

### T004: Implement SSE formatting and the event stream generator
- Result: GATE PASS
- Files changed: backend/sightry_backend/sse.py, backend/tests/test_sse.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T004` -> GATE PASS
- Deviations: none
- Learnings: `stream_events` yields an opening keep-alive, then events, and unsubscribes in its `finally`.

### T005: Load notify.yaml into a NotifyConfig
- Result: GATE PASS
- Files changed: backend/sightry_backend/notify/config.py, backend/tests/test_notify_config.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T005` -> GATE PASS
- Deviations: none
- Learnings: `load_notify_config` treats a missing or empty file as an empty `NotifyConfig` and raises `ValueError` otherwise.

### T006: Implement signed JSON webhooks
- Result: GATE PASS
- Files changed: backend/sightry_backend/notify/webhook.py, backend/tests/test_notify_webhook.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T006` -> GATE PASS
- Deviations: none
- Learnings: Webhook bodies are compact sorted JSON; `httpx.post` is resolved at call time so tests can substitute it.

### T007: Implement the Apprise sender
- Result: GATE PASS
- Files changed: backend/sightry_backend/notify/apprise_sender.py, backend/tests/test_notify_apprise.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T007` -> GATE PASS
- Deviations: none
- Learnings: `apprise` is imported lazily inside `_default_factory`, so tests inject a fake factory.

### T008: Implement the background notifier and sender factory
- Result: GATE PASS
- Files changed: backend/sightry_backend/notify/notifier.py, backend/tests/test_notifier.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T008` -> GATE PASS
- Deviations: none
- Learnings: `Notifier.handle` only enqueues; the worker thread or `process_pending()` calls senders, and failures are counted per sender.

### S001: Publish a sighting event on every recorded alert
- Result: GATE PASS
- Files changed: backend/sightry_backend/main.py, backend/tests/test_v02_alerts_events.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S001` -> GATE PASS
- Deviations: none
- Learnings: `create_app` owns `event_bus` and exposes it at `app.state.event_bus`; `POST /alerts` publishes with the person display name.

### S002: Register the SSE route GET /api/events/stream
- Result: GATE PASS
- Files changed: backend/sightry_backend/main.py, backend/tests/test_v02_sse_route.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S002` -> GATE PASS
- Deviations: none
- Learnings: The SSE route wraps `stream_events(event_bus, limit=limit)` in a `StreamingResponse`; `limit` exists for tests.

### S003: Compose notify.yaml and the notifier into the app lifespan
- Result: GATE PASS
- Files changed: backend/sightry_backend/main.py, backend/tests/test_v02_notify_wiring.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S003` -> GATE PASS
- Deviations: none
- Learnings: `create_app` loads notify.yaml into `app.state.notifier`, warns via `app.state.notify_warning`, and starts/stops the notifier thread in the lifespan.

### C2: Phase 2 checkpoint: events, SSE and notifications are wired
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C2` -> GATE PASS
- Deviations: none
- Learnings: The full backend suite (v0.1 + v0.2 events, SSE, notify, wiring) and lint are green.

### T009: Write the pinned web asset fetcher
- Result: GATE PASS
- Files changed: scripts/fetch_web_assets.py, backend/tests/test_fetch_web_assets.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T009` -> GATE PASS
- Deviations: none
- Learnings: The fetcher is idempotent, stdlib-only, and writes `.part` then replaces after a SHA-256 check.

### T010: Decode YuNet outputs and apply NMS
- Result: GATE PASS
- Files changed: site/app/js/decode.js, site/app/tests/decode.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T010` -> GATE PASS
- Deviations: none
- Learnings: YuNet scores are `sqrt(cls*obj)` with both clamped to 0..1; boxes are decoded per-stride grid cells.

### T011: Prepare frames: letterbox scale, planar tensors, coordinate scaling
- Result: GATE PASS
- Files changed: site/app/js/preprocess.js, site/app/tests/preprocess.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T011` -> GATE PASS
- Deviations: none
- Learnings: Tensors are NCHW float32 with 0..255 values; BGR for YuNet and RGB for SFace; `scaleDetection` divides by the letterbox scale.

### T012: Compute the five-point similarity transform and L2 normalisation
- Result: GATE PASS
- Files changed: site/app/js/align.js, site/app/tests/align.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T012` -> GATE PASS
- Deviations: none
- Learnings: `similarityTransform` returns canvas `setTransform` args `[a, b, -b, a, e, f]` from a least-squares fit.

### T013: Match embeddings and gate alerts
- Result: GATE PASS
- Files changed: site/app/js/match.js, site/app/tests/match.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T013` -> GATE PASS
- Deviations: none
- Learnings: The alert gate keeps a 3-sample window and a per-person cooldown map; `bestMatch` returns `{personId, name, score}`.

### T014: Store people in IndexedDB with an in-memory test backend
- Result: GATE PASS
- Files changed: site/app/js/store.js, site/app/tests/store.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T014` -> GATE PASS
- Deviations: none
- Learnings: `createLibrary` enforces blank names and 5 embeddings per person using `SightryError` codes; the memory backend clones values.

### T015: Build and parse session reports
- Result: GATE PASS
- Files changed: site/app/js/report.js, site/app/tests/report.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T015` -> GATE PASS
- Deviations: none
- Learnings: Reports use `sightry-report/v1`, round scores to 2 decimals, and `parseReport` rejects bad JSON, wrong formats and malformed sightings.

### T016: Load the ONNX runtime and models, and count requests
- Result: GATE PASS
- Files changed: site/app/js/runtime.js, site/app/tests/runtime.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T016` -> GATE PASS
- Deviations: none
- Learnings: `loadRuntime` injects `wasmBinary` with `numThreads = 1` and reports progress per asset; the request counter filters `performance` entries by start time.

### T017: Run one frame through detect, align and embed
- Result: GATE PASS
- Files changed: site/app/js/pipeline.js, site/app/tests/pipeline.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T017` -> GATE PASS
- Deviations: none
- Learnings: `createPipeline().analyze` decodes and NMSes into at most 5 faces, aligns each with `SFace` landmarks, and returns source-space detections with unit embeddings.

### S004: Prove the real runtime and models load and run in Node
- Result: GATE PASS
- Files changed: site/app/tests/smoke-models.test.js
- Commands run: `python scripts/fetch_web_assets.py` -> downloaded 4 assets; `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S004` -> GATE PASS
- Deviations: none
- Learnings: The pinned onnxruntime-web 1.31.1 and both YuNet/SFace models load in Node, analyze a blank 640x640 frame to `[]`, and SFace returns dims `[1, 128]`.

### C3: Phase 3 checkpoint: the web core runs on real models
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C3` -> GATE PASS
- Deviations: none
- Learnings: All 45 web-core tests, the real-model smoke test and the asset-fetcher tests pass together.

### T018: Render the top bar and first-run screen, and write the full stylesheet
- Result: GATE PASS
- Files changed: site/app/js/views/shell.js, site/app/app.css, site/app/tests/views-shell.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T018` -> GATE PASS
- Deviations: none
- Learnings: Views return HTML strings; `escapeHtml` is the shared escaper; `app.css` is flat colour only with no gradient, shadow or italic text.

### T019: Render the People panel
- Result: GATE PASS
- Files changed: site/app/js/views/people.js, site/app/tests/views-people.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T019` -> GATE PASS
- Deviations: none
- Learnings: `renderPeople` renders five shot slots, a capture button (disabled at 5), an "Enroll someone else" reset, and the library list with remove actions.

### T020: Render the Watch panel
- Result: GATE PASS
- Files changed: site/app/js/views/watch.js, site/app/tests/views-watch.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T020` -> GATE PASS
- Deviations: none
- Learnings: `renderWatch` caps the list at 20, derives the slider bounds from `MATCH`, and shows local HH:MM times.

### T021: Render the read-only report viewer
- Result: GATE PASS
- Files changed: site/app/js/views/report.js, site/app/tests/views-report.test.js, site/app/tests/views-flat.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T021` -> GATE PASS
- Deviations: none
- Learnings: The report viewer uses `<progress>` bars (no inline widths) and all views stay free of `style=`, `<script`, `<i>` and `<em>`.

### S005: Compose the web core and views in app.js
- Result: GATE PASS
- Files changed: site/app/js/app.js, site/app/tests/app-imports.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S005` -> GATE PASS
- Deviations: none
- Learnings: `app.js` is the only DOM/camera/IndexedDB/Notification module; it auto-boots only when `document` exists and shares `REQUIRED_IDS` with the index.html test.

### T022: Serve the site from a GitHub Pages project path
- Result: GATE PASS
- Files changed: site/index.html, site/demo/index.html, .github/workflows/pages.yml, backend/tests/test_site_paths.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T022` -> GATE PASS
- Deviations: none
- Learnings: The landing page now links `app/`; all site links are relative, and the Pages workflow fetches pinned assets before uploading `site/`.

### C4: Phase 4 checkpoint: Sightry Web and the Pages site are complete
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C4` -> GATE PASS
- Deviations: none
- Learnings: The full pytest suite, lint, the asset fetcher and all 66 Sightry Web tests pass together; the handover build is complete.

### C100: Baseline: v0.2 plus the planner's design assets are green
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C100` -> GATE PASS
- Deviations: none
- Learnings: The v0.3 planner assets (fonts, icons, portraits, logos, icons, manifest) and the updated contracts leave the full suite and all 66 web tests green.

### T101: Write the design tokens stylesheet
- Result: GATE PASS
- Files changed: site/assets/ui/tokens.css, backend/tests/test_ui_tokens.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T101` -> GATE PASS
- Deviations: none
- Learnings: `tokens.css` is the single source of colour, radius and type; fonts are self-hosted from `../fonts/`.

### T102: Write the shared component stylesheet
- Result: GATE PASS
- Files changed: site/assets/ui/components.css, backend/tests/test_ui_components.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T102` -> GATE PASS
- Deviations: none
- Learnings: `components.css` defines the Figma component classes on token variables; portrait tiles use `.snapshot > img` and progress bars use `progress.bar`.

### C101: Phase 6 checkpoint: the UI kit is in place
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C101` -> GATE PASS
- Deviations: none
- Learnings: The full suite, lint and 66 web tests stay green with the new UI kit and token tests.

### T110: Build the landing shell with head, nav, final call to action and footer
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, site/styles.css (deleted), backend/tests/test_landing.py, backend/tests/test_site_paths.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T110` -> GATE PASS
- Deviations: none
- Learnings: The landing shell links tokens.css and components.css, leaves six `slot:` markers for T111-T116, and drops the old styles.css.

### T111: Fill the landing hero
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T111` -> GATE PASS
- Deviations: T110's changes were committed after T111's edits were applied, so the hero shares the T110 commit; the T111 gate passed independently against HEAD.
- Learnings: The hero uses two streams: `.stream` for desktop and `.stream-m` from 1279px down.

### T112: Fill the works-with strip and the privacy rule section
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T112` -> GATE PASS
- Deviations: none
- Learnings: The privacy section is the paper-themed half of the page, with the four-column ledger on desktop and the never-list on mobile.

### T113: Fill the try-in-browser section
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T113` -> GATE PASS
- Deviations: T113's edits were captured by the T112 commit because the commit and edits ran in one parallel batch; the T113 gate passed independently against HEAD.
- Learnings: The try section pairs three steps and the network pill with the desktop browser mock, which hides below 1280px.

### T114: Fill the three-ways and alerts sections
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T114` -> GATE PASS
- Deviations: none
- Learnings: The three ways collapse from a three-column grid to a single row layout on mobile; the phone mock is desktop-only.

### T115: Fill the accuracy and compare sections
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T115` -> GATE PASS
- Deviations: none
- Learnings: The accuracy sample vote uses absolutely positioned bars on a shared threshold line; the compare prices stay three-up even on mobile.

### T116: Fill the scope and FAQ sections and add the page script
- Result: GATE PASS
- Files changed: site/index.html, site/landing.css, site/main.js, backend/tests/test_landing.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T116` -> GATE PASS
- Deviations: none
- Learnings: `main.js` handles the mobile menu and keeps one FAQ answer open; all landing slot markers are now filled.

### C110: Phase 7 checkpoint: the landing page matches the Figma page
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C110` -> GATE PASS
- Deviations: none
- Learnings: The landing page is complete with the Figma order and copy, the UI kit, self-hosted fonts and icons, and no slot markers or inline styles.

### T120: Add capture-quality checks for enrollment
- Result: GATE PASS
- Files changed: site/app/js/quality.js, site/app/tests/quality.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T120` -> GATE PASS
- Deviations: none
- Learnings: `quality.js` is pure: it derives size/light/prompt chips and the five-step pose prompt from faces, frame height and mean luma.

### T121: Record the camera name in session reports
- Result: GATE PASS
- Files changed: site/app/js/report.js, site/app/tests/report.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T121` -> GATE PASS
- Deviations: none
- Learnings: Reports default `camera` to `Webcam`, keep an explicit camera, and reject a non-string camera while still parsing v0.2 files without one.

### T122: Restyle the top bar and first-run views
- Result: GATE PASS
- Files changed: site/app/js/views/shell.js, site/app/tests/views-shell.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T122` -> GATE PASS
- Deviations: none
- Learnings: `views/shell.js` exports the shared `icon`, `snapshot`, `initial` helpers; the first-run screen preloads every asset so the request pill stays at 0.

### T123: Restyle the people panel
- Result: GATE PASS
- Files changed: site/app/js/views/people.js, site/app/tests/views-people.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T123` -> GATE PASS
- Deviations: none
- Learnings: The enroll panel renders five shot slots, a photo drop zone, an optional folder import, a lock note and the in-browser library.

### T124: Restyle the watch panel, counters, alert and mobile sheet
- Result: GATE PASS
- Files changed: site/app/js/views/watch.js, site/app/tests/views-watch.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T124` -> GATE PASS
- Deviations: none
- Learnings: `views/watch.js` now exports the watch panel, counters, alert card, mobile sheet, pause button and `shortTime`.

### T125: Restyle the report viewer
- Result: GATE PASS
- Files changed: site/app/js/views/report.js, site/app/tests/views-report.test.js, site/app/tests/views-flat.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T125` -> GATE PASS
- Deviations: none
- Learnings: The report viewer titles a report from its cameras and day, sorts sightings newest first and keeps the per-person bars on `<progress>`.

### T126: Rewrite the Sightry Web stylesheet on the UI kit
- Result: GATE PASS
- Files changed: site/app/app.css, backend/tests/test_web_app_style.py
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T126` -> GATE PASS
- Deviations: none
- Learnings: `app.css` now uses only UI-kit tokens, with the stage/panel/sheet layout and the 1100px and 640px breakpoints.

### S102: Recompose Sightry Web on the restyled views
- Result: GATE PASS
- Files changed: site/app/js/app.js, site/app/index.html, site/app/tests/app-imports.test.js
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card S102` -> GATE PASS
- Deviations: none
- Learnings: `app.js` joins quality checks, streaming download progress, photo/folder enrollment, detection overlays, the alert sheet and the restyled views.

### C120: Phase 8 checkpoint: Sightry Web matches the Figma web app page
- Result: GATE PASS
- Files changed: none
- Commands run: `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card C120` -> GATE PASS
- Deviations: none
- Learnings: The whole v0.3 build — landing, UI kit and Sightry Web — passes the full pytest suite, lint, asset checks and every web test together.
