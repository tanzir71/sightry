# T101: Write the design tokens stylesheet

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T101 (build), phase 6 |
| Depends on | C100 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R20 |

**Create:** `site/assets/ui/tokens.css`, `backend/tests/test_ui_tokens.py`

**Modify:** none

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T101`):

1. `python -m pytest backend/tests/test_ui_tokens.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
2. `python -m ruff check backend/tests/test_ui_tokens.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_ui_tokens.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`site/assets/ui/tokens.css` defines the Figma variables, the 14 Figma text styles and the self-hosted fonts, and `backend/tests/test_ui_tokens.py` passes.

## Context

Phase 6 (UI kit). The Figma file "Sightry" (page "Foundations") defines colour, radius and type tokens. `tokens.css` is the single source for them; `components.css` (T102), the landing page (`site/landing.css`) and Sightry Web (`site/app/app.css`) only use `var(--...)` names and the `.t-*` / `.c-*` classes from it. Fonts load from `site/assets/fonts/` with paths relative to this file (`../fonts/...`). Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/assets/ui/` does not exist. `site/assets/fonts/` holds the five `.woff2` files this stylesheet loads.

## Steps

1. Create `site/assets/ui/tokens.css` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```css
/* Sightry UI kit: fonts, tokens, base and type.
   Mirrors the Figma file "Sightry" (page "Foundations"). Flat colour fills only. */

@font-face { font-family: "Host Grotesk"; src: url("../fonts/host-grotesk-400.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "Host Grotesk"; src: url("../fonts/host-grotesk-500.woff2") format("woff2"); font-weight: 500; font-style: normal; font-display: swap; }
@font-face { font-family: "Host Grotesk"; src: url("../fonts/host-grotesk-600.woff2") format("woff2"); font-weight: 600; font-style: normal; font-display: swap; }
@font-face { font-family: "Geist Mono"; src: url("../fonts/geist-mono-400.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "Geist Mono"; src: url("../fonts/geist-mono-500.woff2") format("woff2"); font-weight: 500; font-style: normal; font-display: swap; }

:root {
  --bg-canvas: #0b0e10;
  --bg-surface: #12171a;
  --bg-raised: #1a2125;
  --bg-overlay: #242c31;
  --bg-paper: #edefec;
  --bg-paper-raised: #e1e5e0;
  --line-subtle: #283135;
  --line-paper: #cbd1cb;
  --text-primary: #edf0ee;
  --text-secondary: #a3adb1;
  --text-tertiary: #6e797e;
  --text-ink: #0b0e10;
  --text-ink-secondary: #4b5559;
  --known: #86efc5;
  --known-bg: #163a2e;
  --on-known: #05231a;
  --warn: #f0c56e;
  --warn-bg: #372d16;
  --danger: #f08a80;
  --danger-bg: #3a1f1c;
  --face-silhouette: #414e55;
  --face-light: #5a686f;
  --face-shadow: #2b3439;
  --radius-s: 6px;
  --radius-m: 10px;
  --radius-l: 16px;
  --radius-xl: 24px;
  --radius-full: 999px;
  --font-sans: "Host Grotesk", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "Geist Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;
  color-scheme: dark;
}

*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--bg-canvas);
  color: var(--text-primary);
  font: 400 15px/1.55 var(--font-sans);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
h1, h2, h3, h4, h5, p, ul, ol, dl, dd, figure, blockquote, pre { margin: 0; }
ul, ol { padding: 0; list-style: none; }
a { color: inherit; text-decoration: none; }
button, input, select, textarea { font: inherit; color: inherit; }
img, svg, video, canvas { display: block; }
em, i, cite, var, address, dfn { font-style: normal; }
[hidden] { display: none !important; }
:focus-visible { outline: 2px solid var(--known); outline-offset: 2px; }
::selection { background: var(--known-bg); color: var(--known); }

/* Type styles (Figma text styles) */
.t-display-xl { font: 600 76px/1 var(--font-sans); letter-spacing: -0.032em; }
.t-display-l { font: 600 56px/1.04 var(--font-sans); letter-spacing: -0.026em; }
.t-h1 { font: 600 40px/1.1 var(--font-sans); letter-spacing: -0.02em; }
.t-h2 { font: 600 28px/1.2 var(--font-sans); letter-spacing: -0.012em; }
.t-h3 { font: 600 20px/1.3 var(--font-sans); letter-spacing: -0.006em; }
.t-h4 { font: 600 16px/1.35 var(--font-sans); letter-spacing: -0.002em; }
.t-body-l { font: 400 18px/1.55 var(--font-sans); letter-spacing: -0.002em; }
.t-body-m { font: 400 15px/1.55 var(--font-sans); }
.t-body-s { font: 400 13px/1.5 var(--font-sans); }
.t-label-m { font: 500 14px/1.3 var(--font-sans); }
.t-label-s { font: 500 12px/1.3 var(--font-sans); letter-spacing: 0.002em; }
.t-mono-m { font: 400 13px/1.5 var(--font-mono); }
.t-mono-s { font: 400 12px/1.45 var(--font-mono); }
.t-caps { font: 500 11px/1.4 var(--font-mono); letter-spacing: 0.07em; text-transform: uppercase; }

.c-primary { color: var(--text-primary); }
.c-secondary { color: var(--text-secondary); }
.c-tertiary { color: var(--text-tertiary); }
.c-known { color: var(--known); }
.c-warn { color: var(--warn); }
.c-danger { color: var(--danger); }
.c-ink { color: var(--text-ink); }
.c-ink-2 { color: var(--text-ink-secondary); }

/* Icons: <svg class="icon"><use href="…/assets/icons.svg#name"></use></svg> */
.icon { width: 24px; height: 24px; flex: none; }
.icon-16 { width: 16px; height: 16px; }
.icon-18 { width: 18px; height: 18px; }
.icon-20 { width: 20px; height: 20px; }
.icon-22 { width: 22px; height: 22px; }

.visually-hidden {
  position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
  overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0;
}

@media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition: none !important; animation: none !important; } }
```

2. Create `backend/tests/test_ui_tokens.py` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```python
"""Design tokens and type styles in site/assets/ui/tokens.css mirror the Figma variables."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "site" / "assets" / "ui"

FIGMA_TOKENS = {
    "--bg-canvas": "#0b0e10",
    "--bg-surface": "#12171a",
    "--bg-raised": "#1a2125",
    "--bg-overlay": "#242c31",
    "--bg-paper": "#edefec",
    "--bg-paper-raised": "#e1e5e0",
    "--line-subtle": "#283135",
    "--line-paper": "#cbd1cb",
    "--text-primary": "#edf0ee",
    "--text-secondary": "#a3adb1",
    "--text-tertiary": "#6e797e",
    "--text-ink": "#0b0e10",
    "--text-ink-secondary": "#4b5559",
    "--known": "#86efc5",
    "--known-bg": "#163a2e",
    "--on-known": "#05231a",
    "--warn": "#f0c56e",
    "--warn-bg": "#372d16",
    "--danger": "#f08a80",
    "--danger-bg": "#3a1f1c",
    "--radius-s": "6px",
    "--radius-m": "10px",
    "--radius-l": "16px",
    "--radius-xl": "24px",
}

TYPE_STYLES = {
    ".t-display-xl": "600 76px/1",
    ".t-display-l": "600 56px/1.04",
    ".t-h1": "600 40px/1.1",
    ".t-h2": "600 28px/1.2",
    ".t-h3": "600 20px/1.3",
    ".t-h4": "600 16px/1.35",
    ".t-body-l": "400 18px/1.55",
    ".t-body-m": "400 15px/1.55",
    ".t-body-s": "400 13px/1.5",
    ".t-label-m": "500 14px/1.3",
    ".t-label-s": "500 12px/1.3",
    ".t-mono-m": "400 13px/1.5",
    ".t-mono-s": "400 12px/1.45",
    ".t-caps": "500 11px/1.4",
}


def test_tokens_match_the_figma_variables():
    css = (UI / "tokens.css").read_text(encoding="utf-8")
    for name, value in FIGMA_TOKENS.items():
        assert re.search(rf"{name}:\s*{re.escape(value)};", css), name


def test_type_styles_match_the_figma_text_styles():
    css = (UI / "tokens.css").read_text(encoding="utf-8")
    for selector, font in TYPE_STYLES.items():
        assert re.search(rf"{re.escape(selector)} {{ font: {re.escape(font)} ", css), selector


def test_fonts_are_self_hosted():
    css = (UI / "tokens.css").read_text(encoding="utf-8")
    for weight in ("400", "500", "600"):
        assert f'url("../fonts/host-grotesk-{weight}.woff2")' in css
    for weight in ("400", "500"):
        assert f'url("../fonts/geist-mono-{weight}.woff2")' in css
    assert "fonts.googleapis" not in css


def test_tokens_stylesheet_is_flat():
    css = (UI / "tokens.css").read_text(encoding="utf-8")
    for banned in ("gradient", "box-shadow", "text-shadow", "font-style: italic", "filter: blur"):
        assert banned not in css, banned
```

## Acceptance criteria

- THE stylesheet SHALL define every Figma colour and radius variable with its Figma value (test: "test_tokens_match_the_figma_variables")
- THE stylesheet SHALL define the 14 type classes with the Figma weight, size and line height (test: "test_type_styles_match_the_figma_text_styles")
- THE stylesheet SHALL load Host Grotesk and Geist Mono from `../fonts/` and no font CDN (test: "test_fonts_are_self_hosted")
- THE stylesheet SHALL contain no gradient, shadow, blur or italic (test: "test_tokens_stylesheet_is_flat")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T101`.
The last line must be `GATE PASS T101`. On `GATE FAIL T101 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not change any value, class name or `@font-face` path in the given content.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T101` prints `GATE PASS T101`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T101: Write the design tokens stylesheet
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
