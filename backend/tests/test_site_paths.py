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
