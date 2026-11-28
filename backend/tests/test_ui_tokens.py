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
