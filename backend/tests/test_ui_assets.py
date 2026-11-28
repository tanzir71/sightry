"""Planner-provided art for the v0.3 design: fonts, icons, portraits, logos, favicons, social card.

These files were exported from the Figma file "Sightry" and must not be edited by hand.
"""

from __future__ import annotations

import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MANIFEST = json.loads((ROOT / "site" / "assets" / "MANIFEST.json").read_text(encoding="utf-8"))

ICONS = [
    "arrow-right",
    "check",
    "plus",
    "x",
    "chevron-right",
    "viewfinder",
    "users",
    "camera",
    "bell",
    "plug",
    "sliders",
    "shield",
    "signal-off",
    "terminal",
    "folder",
    "upload",
    "download",
    "cpu",
    "lock",
    "code",
    "clock",
    "pause",
    "eye-off",
    "webcam",
    "home",
    "link",
    "send",
    "refresh",
    "info",
    "star",
    "globe",
    "phone",
    "image",
    "trash",
    "search",
]


TEXT_SUFFIXES = (".svg", ".txt", ".webmanifest")
CRITICAL_PNG_CHUNKS = (b"IHDR", b"PLTE", b"IDAT")


def canonical(rel: str, data: bytes) -> bytes:
    """Content that must not change. Ignores metadata that delivery tools may add (PNG ancillary
    chunks, an SVG <metadata> element) and line endings that git may convert."""
    if rel.endswith(".png"):
        parts, i = [], 8
        while i < len(data):
            (size,) = struct.unpack(">I", data[i : i + 4])
            kind = data[i + 4 : i + 8]
            if kind in CRITICAL_PNG_CHUNKS:
                parts.append(kind + data[i + 8 : i + 8 + size])
            i += 12 + size
        return b"".join(parts)
    if rel.endswith(TEXT_SUFFIXES):
        data = data.replace(b"\r\n", b"\n")
        data = re.sub(rb"<metadata>.*?</metadata>", b"", data, flags=re.S)
        data = data.replace(b' xmlns:c2pa="http://c2pa.org/manifest"', b"")
    return data


def test_every_planner_asset_is_present_and_unchanged():
    assert len(MANIFEST["files"]) == 24
    for rel, digest in MANIFEST["files"].items():
        data = canonical(rel, (ROOT / rel).read_bytes())
        assert hashlib.sha256(data).hexdigest() == digest, rel


def test_icon_sprite_has_every_figma_icon_as_a_symbol():
    text = (ROOT / "site" / "assets" / "icons.svg").read_text(encoding="utf-8")
    assert re.findall(r'<symbol id="([a-z-]+)"', text) == ICONS
    assert "#EDF0EE" not in text.upper().replace("CURRENTCOLOR", "")


def test_manifest_lists_the_app_icons():
    manifest = json.loads((ROOT / "site" / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifest["name"] == "Sightry"
    assert manifest["theme_color"] == "#0B0E10"
    assert {icon["src"] for icon in manifest["icons"]} == {
        "icon-192.png",
        "icon-512.png",
        "icon-maskable-512.png",
    }
