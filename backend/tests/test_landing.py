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


def test_hero_card_sections():
    _has_section(
        "hero",
        ["Recognizes the people you choose.", "Forgets everyone else."],
        [".hero", ".hero-title", ".stream", ".stream-m"],
    )


def test_privacy_card_sections():
    _has_section("works", [], [])
    _has_section(
        "privacy",
        [
            "Most face recognition keeps a little of everyone.",
            "Sightry keeps only the people you asked for.",
        ],
        [".works", ".privacy", ".ledger", ".ledger-row"],
    )


def test_try_card_sections():
    _has_section(
        "try",
        ["Try it on your own face before you install anything."],
        [".try", ".steps", ".browser"],
    )


def test_ways_card_sections():
    _has_section("ways", [], [])
    _has_section(
        "alerts",
        [
            "Run it on its own, or as the face layer for what you already use.",
            "Alerts on your phone, with nothing new to sign up for.",
        ],
        [".ways", ".way", ".alerts", ".phone"],
    )


def test_compare_card_sections():
    _has_section("accuracy", [], [])
    _has_section(
        "compare",
        [
            "Built to be right on an ordinary CPU.",
            "Keep your cameras. Drop the face-recognition subscription.",
        ],
        [".accuracy", ".vote", ".compare", ".prices"],
    )


def test_faq_card_sections():
    _has_section("scope", [], [])
    _has_section(
        "faq",
        ["A face alert, not a surveillance system.", "Before you add a camera."],
        [".scope", ".scope-row", ".faq", ".faq-list"],
    )


def test_sections_follow_the_figma_order():
    names = re.findall(r'<section class="([a-z-]+)', HTML)
    assert names == [
        "hero",
        "works",
        "privacy",
        "try",
        "ways",
        "alerts",
        "accuracy",
        "compare",
        "scope",
        "faq",
        "final",
    ]
    assert {"privacy", "how", "integrations", "compare"} <= set(_parsed().ids)


def test_no_slot_markers_are_left():
    assert "slot:" not in HTML
    assert "slot:" not in CSS
