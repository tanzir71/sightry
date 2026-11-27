# T022: Serve the site from a GitHub Pages project path

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T022 (build), phase 4 |
| Depends on | C3 |
| Effort | low |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R12 |

**Create:** `.github/workflows/pages.yml`, `backend/tests/test_site_paths.py`

**Modify:** `site/index.html`, `site/demo/index.html`

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T022`):

1. `python -m pytest backend/tests/test_site_paths.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
2. `python -m ruff check backend/tests/test_site_paths.py` -> exit 0
3. `python -m ruff format --check backend/tests/test_site_paths.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

The landing page and demo use relative links, the landing links to `app/`, and `.github/workflows/pages.yml` fetches the pinned assets and deploys `site/` to GitHub Pages; `test_site_paths.py` passes (4 tests).

## Context

GitHub Pages serves this repo at `https://tanzir71.github.io/sightry/`, so root-absolute links such as `/styles.css` break. Sightry Web (`site/app/`) already uses relative paths. The workflow runs `scripts/fetch_web_assets.py` from T009 because the runtime and models are not committed.

## Contracts (do not modify)

No contract names are used. The asset paths the workflow downloads are fixed in `scripts/fetch_web_assets.py` (T009).

## Current state

`site/index.html` and `site/demo/index.html` are minified single-line pages that use root-absolute paths (`href="/..."`, `src="/..."`, `content="/og.svg"`). `.github/` does not exist.

## Steps

1. Create `backend/tests/test_site_paths.py` with exactly this content:

```python
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
ROOT_ABSOLUTE = re.compile(r'(?:href|src|content)="/(?!/)')


def test_site_pages_use_relative_paths_so_they_work_under_a_project_path():
    for page in ["index.html", "demo/index.html", "app/index.html"]:
        text = (SITE / page).read_text(encoding="utf-8")
        assert not ROOT_ABSOLUTE.search(text), page


def test_landing_links_to_the_web_app_and_demo():
    text = (SITE / "index.html").read_text(encoding="utf-8")
    assert 'href="app/"' in text
    assert 'href="demo/"' in text
    assert 'href="styles.css"' in text


def test_demo_links_back_to_the_landing_page():
    text = (SITE / "demo" / "index.html").read_text(encoding="utf-8")
    assert 'href="../"' in text
    assert 'src="demo.js"' in text


def test_pages_workflow_fetches_assets_and_deploys_the_site_folder():
    text = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
    for needle in [
        "branches: [main]",
        "pages: write",
        "id-token: write",
        "run: python scripts/fetch_web_assets.py",
        "uses: actions/upload-pages-artifact@v5",
        "path: site",
        "uses: actions/deploy-pages@v5",
    ]:
        assert needle in text, needle
    assert text.index("fetch_web_assets.py") < text.index("upload-pages-artifact")
```

2. In `site/index.html`, first replace this exact text once (it adds the Web app link after Source):

```html
<a href="https://github.com/tanzir71/sightry">Source</a><a class="button compact" href="/demo/">
```

with:

```html
<a href="https://github.com/tanzir71/sightry">Source</a><a href="app/">Web app</a><a class="button compact" href="/demo/">
```

3. In `site/index.html`, replace every occurrence of each left string with the right string (use replace-all for each row):

| Find | Replace with |
|---|---|
| `href="/"` | `href="./"` |
| `href="/demo/"` | `href="demo/"` |
| `href="/favicon.svg"` | `href="favicon.svg"` |
| `href="/llms.txt"` | `href="llms.txt"` |
| `href="/styles.css"` | `href="styles.css"` |
| `src="/main.js"` | `src="main.js"` |
| `content="/og.svg"` | `content="og.svg"` |

4. In `site/demo/index.html`, replace every occurrence (replace-all for each row):

| Find | Replace with |
|---|---|
| `href="/"` | `href="../"` |
| `href="/demo/demo.css"` | `href="demo.css"` |
| `href="/favicon.svg"` | `href="../favicon.svg"` |
| `src="/demo/demo.js"` | `src="demo.js"` |

5. Create `.github/workflows/pages.yml` with exactly this content:

```yaml
name: Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
      - name: Fetch pinned web assets
        run: python scripts/fetch_web_assets.py
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v5
        with:
          path: site
      - id: deployment
        uses: actions/deploy-pages@v5
```

6. Run the gate (see Verify).

## Acceptance criteria

- THE SYSTEM SHALL use no root-absolute href, src or content path in the landing, demo or app page (test: "test_site_pages_use_relative_paths_so_they_work_under_a_project_path")
- THE SYSTEM SHALL link the landing page to app/ and demo/ (test: "test_landing_links_to_the_web_app_and_demo")
- THE SYSTEM SHALL link the demo back to the landing page (test: "test_demo_links_back_to_the_landing_page")
- WHEN main is pushed THE SYSTEM SHALL fetch the pinned assets before uploading site/ and deploying it (test: "test_pages_workflow_fetches_assets_and_deploys_the_site_folder")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T022`.
The last line must be `GATE PASS T022`. On `GATE FAIL T022 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not reformat or un-minify the HTML pages; change only the listed strings.
- Do not change `site/styles.css`, `site/main.js` or `site/demo/demo.js`.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T022` prints `GATE PASS T022`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T022: Serve the site from a GitHub Pages project path
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
