from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_SCRIPT = ROOT / "scripts" / "fetch_web_assets.py"
_spec = importlib.util.spec_from_file_location("fetch_web_assets", _SCRIPT)
fwa = importlib.util.module_from_spec(_spec)
sys.modules["fetch_web_assets"] = fwa
_spec.loader.exec_module(fwa)


def _asset(data: bytes) -> object:
    return fwa.Asset("https://example.test/x.bin", "vendor/x.bin", hashlib.sha256(data).hexdigest())


def test_assets_are_pinned_to_the_contract_paths():
    dests = [a.dest for a in fwa.ASSETS]
    assert dests == [
        "vendor/ort.wasm.bundle.min.mjs",
        "vendor/ort-wasm-simd-threaded.wasm",
        "models/face_detection_yunet_2023mar.onnx",
        "models/face_recognition_sface_2021dec_int8.onnx",
    ]
    assert all(len(a.sha256) == 64 for a in fwa.ASSETS)
    assert all(a.url.startswith("https://") for a in fwa.ASSETS)


def test_ensure_asset_downloads_and_verifies(tmp_path):
    asset = _asset(b"hello")
    assert fwa.ensure_asset(asset, tmp_path, lambda url: b"hello") == "downloaded"
    assert (tmp_path / "vendor" / "x.bin").read_bytes() == b"hello"


def test_ensure_asset_skips_a_present_file(tmp_path):
    asset = _asset(b"hello")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "x.bin").write_bytes(b"hello")

    def boom(url: str) -> bytes:
        raise AssertionError("must not download")

    assert fwa.ensure_asset(asset, tmp_path, boom) == "present"


def test_ensure_asset_rejects_a_hash_mismatch_without_writing(tmp_path):
    asset = _asset(b"hello")
    assert fwa.ensure_asset(asset, tmp_path, lambda url: b"evil") == "mismatch"
    assert not (tmp_path / "vendor" / "x.bin").exists()


def test_main_returns_1_when_any_asset_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(fwa, "ASSETS", (_asset(b"ok"), _asset(b"other")))
    assert fwa.main(tmp_path, lambda url: b"ok") == 1
