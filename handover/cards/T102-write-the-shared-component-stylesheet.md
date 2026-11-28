# T102: Write the shared component stylesheet

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T102 (build), phase 6 |
| Depends on | T101 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R20 |

**Create:** `site/assets/ui/components.css`, `backend/tests/test_ui_components.py`

**Modify:** none

**Read only:** `site/assets/ui/tokens.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T102`):

1. `python -m pytest backend/tests/test_ui_components.py -p no:cacheprovider` -> exit 0, output contains `2 passed`
2. `python -m ruff check backend/tests/test_ui_components.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_ui_components.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`site/assets/ui/components.css` styles the Figma components (buttons, chips, pill, toggle, fields, nav items, stat, avatar, event row, snapshot, detection, alert card, command, code, card, progress bar) and `backend/tests/test_ui_components.py` passes.

## Context

Phase 6 (UI kit). Component sizes follow the Figma page "Foundations": Button M padding 12/20, radius 10, Label/M; Button S 8/12, radius 6, Label/S; Primary on `--known` with `--on-known` text; chips and the network pill on `--known-bg`; detection box 1.5px `--known` border, radius 8, Mono/Caps tag. Icons are `<svg class="icon"><use href=".../assets/icons.svg#NAME"/></svg>` and take `currentColor`. Portrait snapshots are `<img>` tiles inside `.snapshot`. The landing page and Sightry Web both link this file after `tokens.css`. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/assets/ui/tokens.css` exists (T101). `components.css` does not exist.

## Steps

1. Create `site/assets/ui/components.css` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```css
/* Sightry UI kit: components (Figma page "Foundations"). Requires tokens.css. */

/* Button: Primary = the one main action per view; Secondary = tonal; Ghost = tertiary links */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 12px 20px; border: 0; border-radius: var(--radius-m);
  font: 500 14px/1.3 var(--font-sans); white-space: nowrap; cursor: pointer;
  background: var(--bg-overlay); color: var(--text-primary);
}
.btn .icon { width: 18px; height: 18px; }
.btn-s { padding: 8px 12px; border-radius: var(--radius-s); font: 500 12px/1.3 var(--font-sans); letter-spacing: 0.002em; }
.btn-s .icon { width: 16px; height: 16px; }
.btn-primary { background: var(--known); color: var(--on-known); }
.btn-primary:hover { background: #a3f4d4; }
.btn-secondary { background: var(--bg-overlay); color: var(--text-primary); }
.btn-secondary:hover { background: #2d373d; }
.btn-ghost { background: transparent; color: var(--text-secondary); }
.btn-ghost:hover { color: var(--text-primary); }
.btn-block { width: 100%; }
.btn[disabled], .btn[aria-disabled="true"] { opacity: 0.45; cursor: not-allowed; }

/* Chip: status label with a dot */
.chip {
  display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px;
  border-radius: var(--radius-full); white-space: nowrap;
  font: 500 11px/1.4 var(--font-mono); letter-spacing: 0.07em; text-transform: uppercase;
  background: var(--bg-overlay); color: var(--text-secondary);
}
.chip::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; flex: none; }
.chip-known { background: var(--known-bg); color: var(--known); }
.chip-warn { background: var(--warn-bg); color: var(--warn); }
.chip-danger { background: var(--danger-bg); color: var(--danger); }
.chip-ghost { background: transparent; color: var(--text-tertiary); }

/* Network pill: proves the page is quiet */
.pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px;
  border-radius: var(--radius-full); background: var(--known-bg); color: var(--known);
  font: 500 12px/1.3 var(--font-sans); letter-spacing: 0.002em; white-space: nowrap;
}
.pill .icon { width: 16px; height: 16px; }

/* Toggle: <input type="checkbox" class="toggle"> */
.toggle {
  appearance: none; -webkit-appearance: none; position: relative; flex: none; margin: 0;
  width: 36px; height: 20px; border-radius: var(--radius-full); background: var(--bg-overlay); cursor: pointer;
}
.toggle::before {
  content: ""; position: absolute; left: 2px; top: 2px; width: 16px; height: 16px;
  border-radius: 50%; background: var(--text-tertiary); transition: transform 120ms ease;
}
.toggle:checked { background: var(--known); }
.toggle:checked::before { background: var(--on-known); transform: translateX(16px); }

/* Field: label, input, hint */
.field { display: grid; gap: 8px; }
.field-label { font: 500 12px/1.3 var(--font-sans); letter-spacing: 0.002em; color: var(--text-secondary); }
.input {
  width: 100%; padding: 10px 12px; border: 0; border-radius: var(--radius-s);
  background: var(--bg-raised); color: var(--text-primary); font: 400 13px/1.5 var(--font-mono);
}
.input::placeholder { color: var(--text-tertiary); }
textarea.input { resize: vertical; min-height: 64px; }
.field-hint { font: 400 13px/1.5 var(--font-sans); color: var(--text-tertiary); }

/* Nav item (dashboard sidebar) */
.nav-item {
  display: flex; align-items: center; gap: 12px; padding: 8px 12px; border-radius: var(--radius-s);
  font: 500 14px/1.3 var(--font-sans); color: var(--text-secondary);
}
.nav-item .icon { width: 18px; height: 18px; }
.nav-item:hover { color: var(--text-primary); }
.nav-item.is-active { background: var(--bg-raised); color: var(--text-primary); }

/* Stat */
.stat { display: grid; gap: 6px; }
.stat-value { font: 600 28px/1.2 var(--font-sans); letter-spacing: -0.012em; color: var(--text-primary); }
.stat-label { font: 500 11px/1.4 var(--font-mono); letter-spacing: 0.07em; text-transform: uppercase; color: var(--text-tertiary); }

/* Avatar: initial in a circle */
.avatar {
  display: inline-grid; place-items: center; flex: none; width: 40px; height: 40px;
  border-radius: var(--radius-full); background: var(--bg-overlay); color: var(--text-primary);
  font: 500 14px/1.3 var(--font-sans);
}
.avatar-known { background: var(--known-bg); color: var(--known); }

/* Event row: avatar or snapshot, name, meta, time */
.event-row { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-radius: var(--radius-m); }
.event-row:hover { background: var(--bg-raised); }
.event-body { display: grid; gap: 2px; flex: 1; min-width: 0; }
.event-name { font: 500 14px/1.3 var(--font-sans); color: var(--text-primary); }
.event-meta { font: 400 13px/1.5 var(--font-sans); color: var(--text-secondary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.event-time { font: 400 12px/1.45 var(--font-mono); color: var(--text-tertiary); white-space: nowrap; }

/* Snapshot: a person, as a flat tile with a pixel-mosaic portrait standing on the bottom edge */
.snapshot { position: relative; flex: none; overflow: hidden; border-radius: var(--radius-l); background: var(--bg-raised); width: 120px; height: 120px; }
.snapshot > img { position: absolute; inset: 0; width: 100%; height: 100%; }
.snapshot-alt { background: var(--bg-surface); }
.size-36 { width: 36px; height: 36px; }
.size-40 { width: 40px; height: 40px; }
.size-44 { width: 44px; height: 44px; }
.size-48 { width: 48px; height: 48px; }
.size-56 { width: 56px; height: 56px; }
.size-60 { width: 60px; height: 60px; }
.size-64 { width: 64px; height: 64px; }
.size-72 { width: 72px; height: 72px; }
.size-88 { width: 88px; height: 88px; }
.size-104 { width: 104px; height: 104px; }
.size-112 { width: 112px; height: 112px; }

/* Detection overlay: a box around the head and a tag above it. Box top sits 30px below the element top */
.detection { position: absolute; }
.detection-box { position: absolute; left: 0; right: 0; top: 30px; bottom: 0; border: 1.5px solid var(--known); border-radius: 8px; }
.detection-tag {
  position: absolute; left: 0; top: 0; padding: 4px 8px; border-radius: var(--radius-s);
  background: var(--known); color: var(--on-known); white-space: nowrap;
  font: 500 11px/1.4 var(--font-mono); letter-spacing: 0.07em; text-transform: uppercase;
}
.detection-unknown .detection-box { border-color: var(--text-tertiary); }
.detection-unknown .detection-tag { background: var(--bg-overlay); color: var(--text-secondary); }

/* Alert card */
.alert-card { display: flex; align-items: center; gap: 14px; padding: 14px; border-radius: var(--radius-l); background: var(--bg-raised); }
.alert-card .snapshot { width: 48px; height: 48px; }
.alert-body { display: grid; gap: 4px; flex: 1; min-width: 0; }
.alert-title { font: 500 14px/1.3 var(--font-sans); color: var(--text-primary); }
.alert-meta { font: 400 12px/1.45 var(--font-mono); color: var(--text-tertiary); }
.alert-card .icon { width: 18px; height: 18px; color: var(--text-secondary); }

/* Command: copyable one-liner */
.command {
  display: inline-flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: var(--radius-s);
  background: var(--bg-raised); color: var(--text-primary); font: 400 13px/1.5 var(--font-mono); white-space: nowrap;
}
.command::before { content: "$"; color: var(--text-tertiary); }

/* Code block */
.code { padding: 16px; border-radius: var(--radius-m); background: var(--bg-raised); color: var(--text-primary); font: 400 12px/1.45 var(--font-mono); white-space: pre; overflow-x: auto; }

/* Surfaces */
.card { background: var(--bg-surface); border-radius: var(--radius-xl); padding: 32px; }
.divider { height: 1px; border: 0; margin: 0; background: var(--line-subtle); }

/* Browser-style progress bar (no inline widths: CSP forbids style attributes) */
progress.bar { appearance: none; -webkit-appearance: none; width: 100%; height: 4px; border: 0; border-radius: var(--radius-full); background: var(--bg-overlay); overflow: hidden; }
progress.bar::-webkit-progress-bar { background: var(--bg-overlay); }
progress.bar::-webkit-progress-value { background: var(--known); }
progress.bar::-moz-progress-bar { background: var(--known); }
```

2. Create `backend/tests/test_ui_components.py` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```python
"""Shared components in site/assets/ui/components.css (Figma page "Foundations")."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "site" / "assets" / "ui"

COMPONENTS = [
    ".btn",
    ".btn-primary",
    ".btn-secondary",
    ".btn-ghost",
    ".btn-s",
    ".chip",
    ".chip-known",
    ".chip-warn",
    ".chip-danger",
    ".pill",
    ".toggle",
    ".field",
    ".input",
    ".nav-item",
    ".stat",
    ".avatar",
    ".event-row",
    ".snapshot",
    ".detection",
    ".detection-tag",
    ".alert-card",
    ".command",
    ".code",
    ".card",
    "progress.bar",
]


def test_components_are_defined():
    css = (UI / "components.css").read_text(encoding="utf-8")
    for selector in COMPONENTS:
        assert re.search(rf"(^|\n){re.escape(selector)}[ ,:{{]", css), selector


def test_components_stylesheet_is_flat():
    css = (UI / "components.css").read_text(encoding="utf-8")
    for banned in ("gradient", "box-shadow", "text-shadow", "font-style: italic", "filter: blur"):
        assert banned not in css, banned
```

## Acceptance criteria

- THE stylesheet SHALL define every shared component class (test: "test_components_are_defined")
- THE stylesheet SHALL contain no gradient, shadow, blur or italic (test: "test_components_stylesheet_is_flat")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T102`.
The last line must be `GATE PASS T102`. On `GATE FAIL T102 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not restyle components with values that are not in the given content.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T102` prints `GATE PASS T102`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T102: Write the shared component stylesheet
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
