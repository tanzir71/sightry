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
