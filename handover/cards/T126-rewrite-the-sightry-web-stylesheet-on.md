# T126: Rewrite the Sightry Web stylesheet on the UI kit

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T126 (build), phase 8 |
| Depends on | T125 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R25 |

**Create:** `backend/tests/test_web_app_style.py`

**Modify:** `site/app/app.css`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T126`):

1. `python -m pytest backend/tests/test_web_app_style.py -p no:cacheprovider` -> exit 0, output contains `3 passed`
2. `python -m ruff check backend/tests/test_web_app_style.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_web_app_style.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`site/app/app.css` lays out the Figma web app frames (top bar, first run, stage with overlays, people and watch panels, report, mobile sheet at 640 px and below) using only UI kit tokens, and `backend/tests/test_web_app_style.py` passes.

## Context

Phase 8 (Sightry Web restyle). Sightry Web follows the Figma page "Web app · GitHub Pages": frames "First run", "Enroll", "Watch", "Report viewer" and "Mobile · watch". Views are pure functions that return HTML strings; `app.js` (seam S102) puts them into the page and handles every `data-action`. Views use the UI kit classes (`.btn`, `.chip`, `.pill`, `.snapshot`, `.event-row`, `.stat`, `progress.bar`, `.t-*`, `.c-*`) and the helpers `icon(name)` and `snapshot(index, size)` from `views/shell.js`. The page Content-Security-Policy forbids inline styles, so bars are `<progress>` elements and hidden things use the `hidden` attribute. `app.css` is linked after `tokens.css` and `components.css` (S102 adds the links). Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file.

## Current state

`site/app/app.css` is the v0.2 stylesheet with its own colour variables. This card replaces it.

## Steps

1. Create `backend/tests/test_web_app_style.py` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```python
"""Sightry Web's stylesheet (Figma page "Web app · GitHub Pages") builds on the shared UI kit."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSS = (ROOT / "site" / "app" / "app.css").read_text(encoding="utf-8")


def test_app_stylesheet_styles_every_screen():
    for selector in (".topbar", ".firstrun", ".workspace", ".stage", ".panel", ".sheet", ".report"):
        assert f"\n{selector}" in CSS, selector
    assert "@media (max-width: 640px)" in CSS


def test_app_stylesheet_uses_tokens_not_raw_colours():
    assert CSS.count("var(--") > 40
    assert ":root" not in CSS
    for hex_value in ("#0b0e10", "#12171a", "#1a2125", "#86efc5", "#edf0ee"):
        assert hex_value not in CSS.lower(), hex_value


def test_app_stylesheet_is_flat():
    for banned in ("gradient", "box-shadow", "text-shadow", "font-style: italic", "filter: blur"):
        assert banned not in CSS, banned
```

2. Replace the whole content of `site/app/app.css` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```css
/* Sightry Web. Figma file "Sightry", page "Web app · GitHub Pages" (first run, enroll, watch, report, mobile watch).
   Requires ../assets/ui/tokens.css and ../assets/ui/components.css. Flat colour fills only; no inline styles (CSP). */

html, body { height: 100%; }
body { overflow-x: hidden; }

/* Top bar */
.topbar { display: flex; align-items: center; gap: 32px; height: 58px; padding: 12px 24px; }
.brand { display: flex; align-items: center; flex: none; }
.brand-mark, .topbar-title { display: none; }
.tabs { display: flex; gap: 4px; flex: 1; }
.tab { padding: 8px 14px; border: 0; border-radius: var(--radius-s); background: transparent; color: var(--text-secondary); font: 500 14px/1.3 var(--font-sans); cursor: pointer; }
.tab:hover { color: var(--text-primary); }
.tab.is-active { background: var(--bg-raised); color: var(--text-primary); }
.status { display: flex; align-items: center; gap: 8px; margin-left: auto; }
.pill-short { display: none; }

/* First run */
.firstrun { display: grid; place-items: center; min-height: 100%; padding: 48px 24px; }
.firstrun-inner { display: flex; flex-direction: column; gap: 28px; width: min(600px, 100%); }
.firstrun-head { display: flex; flex-direction: column; gap: 12px; }
.assets { display: flex; flex-direction: column; gap: 8px; }
.asset { display: flex; flex-direction: column; gap: 10px; padding: 14px 16px; border-radius: var(--radius-m); background: var(--bg-surface); }
.asset-top { display: flex; align-items: center; gap: 12px; min-height: 18px; }
.asset-detail { flex: 1; min-width: 0; }
.promises { display: flex; flex-direction: column; gap: 12px; }
.promises li { display: flex; align-items: center; gap: 10px; font: 400 15px/1.55 var(--font-sans); }
.actions { display: flex; flex-wrap: wrap; gap: 12px; }
.error { padding: 10px 14px; border-radius: var(--radius-s); background: var(--warn-bg); color: var(--warn); font: 400 13px/1.5 var(--font-sans); }

/* Workspace: stage + side panel */
.workspace { display: flex; gap: 16px; height: calc(100% - 58px); padding: 8px 24px 24px; }
.stage { position: relative; flex: 1; min-width: 0; overflow: hidden; border-radius: var(--radius-l); background: var(--bg-raised); }
.stage video, .stage .overlay { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
.hud { position: absolute; left: 24px; top: 24px; }
.counters { position: absolute; left: 24px; top: 52px; display: flex; gap: 32px; color: var(--text-secondary); white-space: pre; }
.memory-note { position: absolute; left: 24px; bottom: 26px; color: var(--text-tertiary); }
.stage-alert { position: absolute; right: 24px; top: 56px; width: min(400px, calc(100% - 48px)); }
.stage-actions { position: absolute; right: 24px; bottom: 24px; }
.guide { position: absolute; left: 50%; top: 34.6%; width: 354px; height: 446px; margin-left: -177px; border: 2px dashed var(--known); border-radius: 50%; pointer-events: none; }
.quality { position: absolute; left: 0; right: 0; top: 28.9%; display: flex; justify-content: center; gap: 8px; }
.hud-short { display: none; }
.preload { position: absolute; width: 1px; height: 1px; overflow: hidden; opacity: 0; pointer-events: none; }
.icon-button { display: inline-grid; place-items: center; padding: 0; border: 0; background: transparent; color: var(--text-secondary); cursor: pointer; }
.icon-button:hover { color: var(--text-primary); }

.panel { display: flex; flex-direction: column; gap: 20px; width: 360px; flex: none; overflow-y: auto; padding: 20px; border-radius: var(--radius-l); background: var(--bg-surface); }
.workspace[data-route="people"] .panel { width: 400px; gap: 24px; padding: 24px; }
.sheet { display: none; }

/* Enroll panel */
.input-sans { font: 400 15px/1.55 var(--font-sans); }
.shots-block { display: flex; flex-direction: column; gap: 10px; }
.shots { display: flex; gap: 8px; }
.slot { width: 60px; height: 60px; flex: none; border: 1.5px dashed var(--line-subtle); border-radius: var(--radius-s); }
.slot.is-next { border-color: var(--known); }
.panel .actions { flex-wrap: nowrap; gap: 8px; }
.btn-grow { flex: 1; }
.message { color: var(--warn); font: 400 13px/1.5 var(--font-sans); }
.drop { display: flex; align-items: center; gap: 12px; width: 100%; padding: 12px 14px; border: 0; border-radius: var(--radius-m); background: var(--bg-raised); color: var(--text-primary); text-align: left; cursor: pointer; }
.drop:hover { background: #20282d; }
.drop.is-disabled { cursor: default; opacity: 0.6; }
.drop .icon { color: var(--text-secondary); }
.drop-text { display: flex; flex-direction: column; gap: 2px; }
.lock-note { display: flex; gap: 10px; color: var(--text-tertiary); font: 400 13px/1.5 var(--font-sans); }
.lock-note .icon { margin-top: 2px; }
.people { display: flex; flex-direction: column; gap: 2px; }

/* Watch panel */
.sightings { display: flex; flex-direction: column; gap: 2px; }
.setting-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; cursor: pointer; }
.threshold { display: flex; flex-direction: column; gap: 10px; }
.slider { appearance: none; -webkit-appearance: none; width: 100%; height: 16px; margin: 0; background: transparent; cursor: pointer; }
.slider::-webkit-slider-runnable-track { height: 4px; border-radius: 2px; background: var(--bg-overlay); }
.slider::-moz-range-track { height: 4px; border-radius: 2px; background: var(--bg-overlay); }
.slider::-moz-range-progress { height: 4px; border-radius: 2px; background: var(--known); }
.slider::-webkit-slider-thumb { -webkit-appearance: none; width: 16px; height: 16px; margin-top: -6px; border: 0; border-radius: 50%; background: var(--text-primary); }
.slider::-moz-range-thumb { width: 16px; height: 16px; border: 0; border-radius: 50%; background: var(--text-primary); }
.setting-scale { display: flex; justify-content: space-between; color: var(--text-tertiary); font: 400 13px/1.5 var(--font-sans); }
.panel-spacer { flex: 1; }
.panel-export { align-self: flex-start; }

/* Report viewer */
.report { padding: 32px 120px; }
.report-inner { display: flex; flex-direction: column; gap: 32px; max-width: 1200px; margin: 0 auto; }
.report-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 24px; }
.report-title { display: flex; flex-direction: column; gap: 8px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { padding: 24px; border-radius: var(--radius-l); background: var(--bg-surface); }
.report-grid { display: grid; grid-template-columns: 764fr 420fr; gap: 16px; }
.report-card { border-radius: var(--radius-l); background: var(--bg-surface); }
.report-sightings { display: flex; flex-direction: column; gap: 4px; padding: 16px; }
.report-people { display: flex; flex-direction: column; gap: 20px; padding: 24px; }
.bars { display: flex; flex-direction: column; gap: 20px; }
.bars li { display: flex; flex-direction: column; gap: 8px; }
.bar-row { display: flex; justify-content: space-between; align-items: center; }
progress.bar-8 { height: 8px; }

/* Tablet */
@media (max-width: 1100px) {
  .report { padding: 32px 24px; }
  .report-grid { grid-template-columns: 1fr; }
  .stats { grid-template-columns: repeat(2, 1fr); }
}

/* Mobile (Figma "Web · 5 Mobile watch", 390 wide) */
@media (max-width: 640px) {
  .topbar { gap: 10px; height: 48px; padding: 8px 16px; }
  .brand-logo { display: none; }
  .brand-mark { display: block; }
  .topbar-title { display: block; flex: 1; font: 500 14px/1.3 var(--font-sans); }
  .tabs { display: none; }
  .topbar-keep, .pill-long { display: none; }
  .pill-short { display: inline; }
  body:not([data-route="watch"]) .topbar-title { display: none; }
  body:not([data-route="watch"]) .tabs { display: flex; }

  .workspace { flex-direction: column; gap: 0; height: auto; min-height: calc(100% - 48px); padding: 8px 16px 0; }
  .stage { flex: none; height: 470px; }
  .hud { left: 16px; top: 16px; }
  .hud-long { display: none; }
  .hud-short { display: inline; }
  .counters, .stage-actions { display: none; }
  .stage-alert { display: none; }
  .guide { width: 220px; height: 280px; margin-left: -110px; top: 30%; }
  .quality { top: 14%; flex-wrap: wrap; padding: 0 16px; }
  .memory-note { left: 16px; bottom: 16px; }

  .workspace[data-route="watch"] .panel { display: none; }
  .workspace[data-route="watch"] .sheet { display: flex; flex-direction: column; gap: 14px; margin: 8px -16px 0; padding: 20px 16px 28px; border-radius: 24px 24px 0 0; background: var(--bg-surface); }
  .sheet .chip { align-self: flex-start; }
  .sheet-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .workspace[data-route="people"] .panel { width: auto; margin: 16px 0 24px; padding: 20px 16px; }

  .firstrun { padding: 32px 20px; }
  .actions .btn { width: 100%; }
  .report { padding: 24px 16px; }
  .report-head { flex-direction: column; align-items: flex-start; }
}
```

## Acceptance criteria

- THE stylesheet SHALL satisfy test_app_stylesheet_styles_every_screen (test: "test_app_stylesheet_styles_every_screen")
- THE stylesheet SHALL satisfy test_app_stylesheet_uses_tokens_not_raw_colours (test: "test_app_stylesheet_uses_tokens_not_raw_colours")
- THE stylesheet SHALL satisfy test_app_stylesheet_is_flat (test: "test_app_stylesheet_is_flat")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T126`.
The last line must be `GATE PASS T126`. On `GATE FAIL T126 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T126` prints `GATE PASS T126`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T126: Rewrite the Sightry Web stylesheet on the UI kit
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
