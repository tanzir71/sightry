# T009: Write the pinned web asset fetcher

<!-- BEGIN GENERATED SCOPE -->
| Field | Value |
|---|---|
| Card | T009 (build), phase 3 |
| Depends on | C2 |
| Effort | high |
| Budget | 3 non-test files, ~300 changed lines, 40 turns, 3 fix attempts |
| Requirements | R7, R12 |

**Create:** `scripts/fetch_web_assets.py`, `backend/tests/test_fetch_web_assets.py`

**Modify:** none

**Read only:** none

**Forbidden:** every contract file (`backend/sightry_backend/contracts.py`, `site/app/js/contracts.js`), everything under `handover/` except PROGRESS.md and BLOCKED.md.

**Verify** (run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T009`):

1. `python -m pytest backend/tests/test_fetch_web_assets.py -p no:cacheprovider` -> exit 0, output contains `5 passed`
2. `python -m ruff check scripts/fetch_web_assets.py backend/tests/test_fetch_web_assets.py` -> exit 0
3. `python -m ruff format --check scripts/fetch_web_assets.py backend/tests/test_fetch_web_assets.py` -> exit 0
<!-- END GENERATED SCOPE -->

## Goal

`python scripts/fetch_web_assets.py` downloads the onnxruntime-web 1.31.1 runtime and both face models into `site/app/`, checks each SHA-256, and skips files already present; `backend/tests/test_fetch_web_assets.py` passes (5 tests).

## Context

Phase 3. The script runs on the developer machine (the run loop's init runs it once it exists) and in the GitHub Pages workflow (T022). It needs only the Python standard library. Its output folders are gitignored (T002).

## Contracts (do not modify)

```js
// site/app/js/contracts.js
export const ORT_VERSION = '1.31.1';

export const ASSETS = Object.freeze({
  runtime: 'vendor/ort.wasm.bundle.min.mjs',
  wasm: 'vendor/ort-wasm-simd-threaded.wasm',
  detector: 'models/face_detection_yunet_2023mar.onnx',
  embedder: 'models/face_recognition_sface_2021dec_int8.onnx',
});
```

## Current state

`scripts/fetch_web_assets.py` does not exist. `scripts/` already holds `verify_website.py` (leave it alone).

## Steps

1. Create `backend/tests/test_fetch_web_assets.py` with exactly this content:

```python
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
```

2. Create `scripts/fetch_web_assets.py` with exactly this content:

```python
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
```

3. Run the gate (see Verify). The tests use a fake opener; they never touch the network.

## Acceptance criteria

- THE SYSTEM SHALL pin exactly the four contract asset paths with SHA-256 hashes (test: "test_assets_are_pinned_to_the_contract_paths")
- WHEN an asset is missing THE SYSTEM SHALL download it, verify its SHA-256 and report downloaded (test: "test_ensure_asset_downloads_and_verifies")
- WHEN an asset is present with the right hash THE SYSTEM SHALL not download it and report present (test: "test_ensure_asset_skips_a_present_file")
- IF a download has the wrong hash THEN THE SYSTEM SHALL report mismatch and leave no file behind (test: "test_ensure_asset_rejects_a_hash_mismatch_without_writing")
- IF any asset fails THEN THE SYSTEM SHALL exit with status 1 (test: "test_main_returns_1_when_any_asset_fails")

## Verify

Run `powershell -NoProfile -ExecutionPolicy Bypass -File handover/verify.ps1 -Card T009`.
The last line must be `GATE PASS T009`. On `GATE FAIL T009 <step>`, open the log the
gate names under `handover/.run/logs/`, fix the cause inside the files this card lists, and
run the gate again. Use at most 3 fix attempts; then write a BLOCKED entry and stop.

## Do NOT

- Do not change a URL or a SHA-256 value.
- Do not add third-party imports (no requests, no httpx).
- Do not edit `backend/sightry_backend/contracts.py` or `site/app/js/contracts.js`.
- Do not add, remove or upgrade dependencies, and do not edit `pyproject.toml` or any `package.json` unless this card lists it.
- Do not rename any public name, file or test, and do not delete, skip or weaken a test.
- Do not touch files outside the scope block, and do not edit anything under `handover/` except PROGRESS.md and BLOCKED.md.
- Do not run `git commit`, `git stash`, `git reset` or `git checkout`; the run loop commits.

## Done when

- `verify.ps1 -Card T009` prints `GATE PASS T009`.
- No file outside the scope block changed (the gate's scope step checks this).
- Your report is appended to `handover/PROGRESS.md`.

## Report

Append to `handover/PROGRESS.md` under `## Log`:

```markdown
### T009: Write the pinned web asset fetcher
- Result: GATE PASS | GATE FAIL <step>
- Files changed: <list>
- Commands run: <command> -> <result>
- Deviations: none | <each choice this card did not dictate>
- Learnings: none | <one line for the Codebase Patterns section>
```
