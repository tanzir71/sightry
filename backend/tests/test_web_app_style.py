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
