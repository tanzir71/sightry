# T110: Build the landing shell with head, nav, final call to action and footer

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T110 (build), phase 7 |
| Depends on | C101 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R21, R22 |

**Create:** `site/landing.css`, `backend/tests/test_landing.py`

**Modify:** `site/index.html`, `site/styles.css`, `backend/tests/test_site_paths.py`

**Read only:** `site/assets/ui/tokens.css`, `site/assets/ui/components.css`

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T110`):

1. `python -m pytest backend/tests/test_landing.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
2. `python -m pytest backend/tests/test_site_paths.py -p no:cacheprovider` -> exit 0, output contains `4 passed`
3. `python -m ruff check backend/tests/test_landing.py backend/tests/test_site_paths.py` -> exit 0
4. `python -m ruff format --check backend/tests/test_landing.py backend/tests/test_site_paths.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`site/index.html` is the new landing shell (head with favicons, manifest and social card; nav; six slot markers; final call to action; footer), `site/landing.css` styles it, the old `site/styles.css` is gone, and both landing tests pass.

## Context

Phase 7 (landing). The page follows the Figma page "Landing": desktop frame 1440 wide, mobile frame 390 wide, with breakpoints at 1279, 1023 and 767 px. The shell leaves one slot line per later card: `<!-- slot:hero -->` ... `<!-- slot:faq -->` in the HTML and `/* slot:NAME */` lines in `landing.css` (top level for section rules, inside each `@media` block for that breakpoint's rules). Cards T111-T116 each replace their own slot lines. `.d-only` elements are desktop-only and `.m-only` elements are mobile-only. All links are relative (GitHub Pages serves the site under `/sightry/`); only the social card meta uses the absolute Pages URL. Design rules from the user, enforced by tests: flat colour fills only (no gradients, shadows, blur or glow), no italics anywhere, no inline `style=` attributes, self-hosted fonts and icons only.

## Contracts (do not modify)

None. This card touches no contract file and no exported name.

## Current state

`site/index.html` is the v0.2 landing that links `styles.css`. `site/styles.css` is that page's stylesheet and nothing else uses it. `site/main.js` stays as it is until T116. The UI kit exists in `site/assets/ui/`.

## Steps

1. Replace the whole content of `site/index.html` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sightry · Local face alerts for the cameras you already have</title>
<meta name="description" content="Sightry recognizes the people you choose on the cameras you already have, and forgets everyone else. Local, free, no cloud account.">
<meta name="theme-color" content="#0B0E10">
<meta property="og:type" content="website">
<meta property="og:title" content="Sightry · Recognizes the people you choose. Forgets everyone else.">
<meta property="og:description" content="Local face alerts for the cameras you already have. No video archive, no cloud account, no subscription.">
<meta property="og:url" content="https://tanzir71.github.io/sightry/">
<meta property="og:image" content="https://tanzir71.github.io/sightry/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/host-grotesk-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/host-grotesk-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/ui/tokens.css">
<link rel="stylesheet" href="assets/ui/components.css">
<link rel="stylesheet" href="landing.css">
<script src="main.js" defer></script>
</head>
<body>

<header class="nav" id="top">
  <a class="nav-logo" href="./" aria-label="Sightry home"><img src="assets/logo.svg" width="108" height="32" alt="Sightry"></a>
  <nav class="nav-links" id="nav-links" aria-label="Main">
    <a href="#how">How it works</a>
    <a href="#privacy">Privacy</a>
    <a href="#integrations">Integrations</a>
    <a href="#compare">Compare</a>
    <a href="https://github.com/tanzir71/sightry#readme">Docs</a>
  </nav>
  <div class="nav-actions">
    <a class="btn btn-s btn-ghost" href="https://github.com/tanzir71/sightry">GitHub<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#code"></use></svg></a>
    <a class="btn btn-s btn-primary" href="app/">Try in browser<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></a>
  </div>
  <button class="btn btn-s btn-secondary nav-menu" type="button" aria-expanded="false" aria-controls="nav-links">Menu</button>
</header>

<main>
<!-- slot:hero -->

<!-- slot:privacy -->

<!-- slot:try -->

<!-- slot:ways -->

<!-- slot:compare -->

<!-- slot:faq -->

<section class="final">
  <div class="final-box">
    <h2 class="final-title">Start with your webcam.<br class="d-only"> Add cameras when you are ready.</h2>
    <div class="final-ctas">
      <a class="btn btn-primary" href="app/">Try it in your browser<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#arrow-right"></use></svg></a>
      <a class="btn btn-secondary d-only" href="https://github.com/tanzir71/sightry#install">Install on your PC<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#download"></use></svg></a>
      <code class="command d-only">docker compose up -d</code>
      <code class="command m-only">uvx sightry</code>
    </div>
  </div>
</section>
</main>

<footer class="footer">
  <div class="footer-brand">
    <img src="assets/logo.svg" width="108" height="32" alt="Sightry">
    <p class="t-body-s c-tertiary d-only">Local face alerts. Unknown faces are never kept.</p>
    <p class="t-body-s c-tertiary m-only">Privacy design · Model licenses · GitHub · Docs</p>
    <p class="t-body-s c-tertiary"><a href="https://tanziro.com">A tanziro.com project</a></p>
  </div>
  <nav class="footer-col d-only" aria-label="Product"><p class="t-caps c-tertiary">Product</p><a href="app/">Try in browser</a><a href="https://github.com/tanzir71/sightry#install">Install</a><a href="#integrations">Integrations</a><a href="https://github.com/tanzir71/sightry/releases">Changelog</a></nav>
  <nav class="footer-col d-only" aria-label="Trust"><p class="t-caps c-tertiary">Trust</p><a href="https://github.com/tanzir71/sightry#privacy">Privacy design</a><a href="https://github.com/tanzir71/sightry#models">Model licenses</a><a href="https://github.com/tanzir71/sightry#benchmarks">Benchmarks</a><a href="https://github.com/tanzir71/sightry#responsible-use">Responsible use</a></nav>
  <nav class="footer-col d-only" aria-label="Project"><p class="t-caps c-tertiary">Project</p><a href="https://github.com/tanzir71/sightry">GitHub</a><a href="https://github.com/tanzir71/sightry#readme">Docs</a><a href="llms.txt">llms.txt</a><a href="https://github.com/tanzir71/sightry/issues">Contact</a></nav>
</footer>
</body>
</html>
```

2. Create `site/landing.css` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```css
/* Sightry landing page. Figma file "Sightry", page "Landing" (desktop 1440, mobile 390).
   Requires assets/ui/tokens.css and assets/ui/components.css. Flat colour fills only. */

.m-only { display: none !important; }

/* Nav */
.nav { display: flex; align-items: center; justify-content: space-between; height: 72px; padding: 20px 120px; }
.nav-logo img { width: 108px; height: 32px; }
.nav-links { display: flex; gap: 32px; font: 500 14px/1.3 var(--font-sans); color: var(--text-secondary); }
.nav-links a:hover { color: var(--text-primary); }
.nav-actions { display: flex; gap: 8px; align-items: center; }
.nav-actions .btn-primary .icon { color: var(--on-known); }
.nav-menu { display: none; }

/* Shared section rhythm */
.section-head { display: flex; flex-direction: column; gap: 20px; max-width: 820px; }

/* slot:hero */

/* slot:privacy */

/* slot:try */

/* slot:ways */

/* slot:compare */

/* slot:faq */

/* Final CTA */
.final { padding: 96px 120px 128px; }
.final-box { display: flex; flex-direction: column; gap: 28px; max-width: 1200px; padding: 72px 64px; border-radius: var(--radius-xl); background: var(--known-bg); }
.final-title { max-width: 900px; font: 600 56px/1.04 var(--font-sans); letter-spacing: -0.026em; }
.final-ctas { display: flex; gap: 12px; align-items: center; }

/* Footer */
.footer { display: flex; gap: 64px; padding: 56px 120px 72px; }
.footer-brand { display: flex; flex-direction: column; gap: 12px; flex: 0 1 468px; }
.footer-brand img { width: 108px; height: 32px; }
.footer-col { display: flex; flex-direction: column; align-items: flex-start; gap: 10px; flex: 0 1 180px; font: 500 14px/1.3 var(--font-sans); color: var(--text-secondary); }
.footer-col a:hover, .footer-brand a:hover { color: var(--text-primary); }

/* ---------- Responsive ---------- */
@media (max-width: 1279px) {
  /* slot:hero-1279 */
  .nav, .hero, .works, .privacy, .try, .ways, .alerts, .accuracy, .compare, .scope, .faq, .final, .footer { padding-left: 48px; padding-right: 48px; }
  /* slot:try-1279 */
  /* slot:ways-1279 */
  /* slot:compare-1279 */
  /* slot:faq-1279 */
}

@media (max-width: 1023px) {
  .nav-links { display: none; }
  /* slot:hero-1023 */
  /* slot:privacy-1023 */
  /* slot:ways-1023 */
  /* slot:compare-1023 */
  /* slot:faq-1023 */
}

@media (max-width: 767px) {
  .m-only { display: revert !important; }
  .d-only { display: none !important; }

  .nav { height: 64px; padding: 16px 20px; }
  .nav-actions { display: none; }
  .nav-menu { display: inline-flex; }
  .nav-links { position: absolute; top: 64px; left: 0; right: 0; z-index: 10; flex-direction: column; gap: 0; padding: 8px 20px 16px; background: var(--bg-canvas); border-bottom: 1px solid var(--line-subtle); }
  .nav-links a { padding: 12px 0; }
  .nav.is-open .nav-links { display: flex; }
  .nav { position: relative; }

  /* slot:hero-767 */

  /* slot:privacy-767 */

  /* slot:try-767 */

  /* slot:ways-767 */

  /* slot:compare-767 */

  .final { padding: 0; }
  .final-box { gap: 20px; padding: 40px 20px; border-radius: 0; }
  .final-title { font: 600 28px/1.2 var(--font-sans); letter-spacing: -0.012em; }
  .final-ctas { flex-direction: column; align-items: flex-start; width: 100%; }
  .final-ctas .btn { width: 100%; }
  .final-ctas .command.m-only { display: inline-flex !important; }

  .footer { flex-direction: column; gap: 12px; padding: 40px 20px 48px; }
  .footer-brand { flex: none; gap: 12px; }
}
```

3. Delete the file `site/styles.css` (for example `git rm -q site/styles.css` or delete it in the file explorer).

4. Create `backend/tests/test_landing.py` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

```python
"""Landing page (Figma page "Landing": desktop 1440, mobile 390). Each landing card adds tests."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
HTML = (SITE / "index.html").read_text(encoding="utf-8")
CSS = (SITE / "landing.css").read_text(encoding="utf-8")


class Refs(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []
        self.ids: list[str] = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.refs.append(value)
            if key == "id" and value:
                self.ids.append(value)


def _parsed() -> Refs:
    parser = Refs()
    parser.feed(HTML)
    return parser


def _has_section(name: str, copy: list[str], selectors: list[str]) -> None:
    assert f'<section class="{name}' in HTML, name
    for text in copy:
        assert text in HTML, text
    for selector in selectors:
        assert f"\n{selector} {{" in CSS, selector


def test_landing_uses_the_ui_kit_favicons_and_manifest():
    for href in (
        "assets/ui/tokens.css",
        "assets/ui/components.css",
        "landing.css",
        "favicon.ico",
        "favicon.svg",
        "apple-touch-icon.png",
        "site.webmanifest",
    ):
        assert f'href="{href}"' in HTML, href
    assert 'content="https://tanzir71.github.io/sightry/og.png"' in HTML
    assert not (SITE / "styles.css").exists()


def test_every_local_reference_exists():
    for ref in _parsed().refs:
        if ref.startswith(("http", "#", "mailto:")):
            continue
        path = ref.split("#")[0]
        if path in ("", "./"):
            continue
        assert (SITE / path).exists(), ref


def test_page_has_no_inline_styles_or_scripts():
    assert "style=" not in HTML
    assert re.search(r"<script(?![^>]*\bsrc=)", HTML) is None


def test_landing_stylesheet_is_flat():
    for banned in ("gradient", "box-shadow", "text-shadow", "font-style: italic", "filter: blur"):
        assert banned not in CSS, banned


def test_shell_has_nav_final_call_to_action_and_footer():
    assert '<header class="nav" id="top">' in HTML
    assert "Add cameras when you are ready." in HTML
    assert "A tanziro.com project" in HTML
    for selector in (".nav", ".final-box", ".footer"):
        assert f"\n{selector} {{" in CSS, selector
```

5. Replace the whole content of `backend/tests/test_site_paths.py` with exactly this content. Copy it character for character; do not reformat, reorder or shorten it.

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


def test_landing_links_to_the_web_app():
    text = (SITE / "index.html").read_text(encoding="utf-8")
    assert 'href="app/"' in text
    assert 'href="landing.css"' in text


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

6. Do not fill any slot line in this card; T111-T116 do that.

## Acceptance criteria

- THE landing SHALL link tokens.css, components.css, landing.css, the favicons, the manifest and the social card, and `styles.css` SHALL no longer exist (test: "test_landing_uses_the_ui_kit_favicons_and_manifest")
- THE landing SHALL reference only files that exist (test: "test_every_local_reference_exists")
- THE landing SHALL have no inline styles or inline scripts (test: "test_page_has_no_inline_styles_or_scripts")
- THE landing stylesheet SHALL be flat (test: "test_landing_stylesheet_is_flat")
- THE shell SHALL render the nav, the final call to action and the footer (test: "test_shell_has_nav_final_call_to_action_and_footer")
- THE landing SHALL still link to `app/` and `landing.css` (test: "test_landing_links_to_the_web_app")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T110`.
The last line must be `GATE PASS T110`. On `GATE FAIL T110 <step>`, open the log the gate names under `handover/.run/logs/`, compare the file it complains about with the content in this card, fix the difference inside the files this card lists, and run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not fill or remove any `slot:` line.
- Do not change link targets; they are relative on purpose.
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not edit, regenerate, rename or delete planner art: everything under `site/assets/` except `site/assets/ui/`, plus `site/favicon.svg`, `site/favicon.ico`, `site/apple-touch-icon.png`, `site/icon-*.png`, `site/og.png` and `site/site.webmanifest`.
- Do not add, remove or upgrade dependencies, and do not add a CSS framework, font CDN or icon library.
- Do not add gradients, shadows, blur, italics or inline `style=` attributes.
- Do not rename any public name, file, CSS class or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T110` prints `GATE PASS T110`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T110: Build the landing shell with head, nav, final call to action and footer
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
