"""Download the pinned Sightry Web runtime and face models into site/app/ (idempotent).

Usage: python scripts/fetch_web_assets.py
Exit code 0 when every file is present with the expected SHA-256, 1 otherwise.
"""

from __future__ import annotations

import hashlib
import sys
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "site" / "app"


@dataclass(frozen=True)
class Asset:
    url: str
    dest: str
    sha256: str


ASSETS: tuple[Asset, ...] = (
    Asset(
        "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/ort.wasm.bundle.min.mjs",
        "vendor/ort.wasm.bundle.min.mjs",
        "51bd7168175767324ab0acfcfc4ca94a096a3826e3ebac9ccc4f195eb865f8dd",
    ),
    Asset(
        "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/ort-wasm-simd-threaded.wasm",
        "vendor/ort-wasm-simd-threaded.wasm",
        "4b884c203b0fa48d057be3332c65513ff85aa3c5bddd6946acc0fab7ecda001d",
    ),
    Asset(
        "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx",
        "models/face_detection_yunet_2023mar.onnx",
        "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
    ),
    Asset(
        "https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec_int8.onnx",
        "models/face_recognition_sface_2021dec_int8.onnx",
        "2b0e941e6f16cc048c20aee0c8e31f569118f65d702914540f7bfdc14048d78a",
    ),
)

Opener = Callable[[str], bytes]


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def default_opener(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310 - fixed https URLs
        return response.read()


def ensure_asset(asset: Asset, app_dir: Path, opener: Opener) -> str:
    """Return "present", "downloaded" or "mismatch". Never leaves a bad file in place."""
    dest = app_dir / asset.dest
    if dest.exists() and sha256_of(dest.read_bytes()) == asset.sha256:
        return "present"
    data = opener(asset.url)
    if sha256_of(data) != asset.sha256:
        return "mismatch"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(dest)
    return "downloaded"


def main(app_dir: Path = APP_DIR, opener: Opener = default_opener) -> int:
    failed = False
    for asset in ASSETS:
        try:
            status = ensure_asset(asset, app_dir, opener)
        except OSError as error:
            status = f"error: {error}"
        print(f"{status:>10}  {asset.dest}")
        failed = failed or status not in {"present", "downloaded"}
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
