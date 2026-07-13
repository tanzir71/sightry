from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "site"
FILES = [
    "index.html",
    "styles.css",
    "main.js",
    "demo/index.html",
    "demo/demo.css",
    "demo/demo.js",
    "favicon.svg",
    "og.svg",
    "llms.txt",
]

failures: list[str] = []
for relative in FILES:
    path = ROOT / relative
    if not path.is_file() or path.stat().st_size == 0:
        failures.append(f"{relative} is missing or empty")

for relative in ("index.html", "demo/index.html"):
    html = (ROOT / relative).read_text(encoding="utf-8")
    for token in ("<!doctype html", "<title", 'name="description"'):
        if token.lower() not in html.lower():
            failures.append(f"{relative} lacks {token}")
    if "�" in html:
        failures.append(f"{relative} contains replacement characters")
    for reference in re.findall(r'(?:href|src)="(/[^"]+)"', html):
        local = reference.split("?", 1)[0].split("#", 1)[0]
        if local in {"/", "/demo/"}:
            continue
        if not (ROOT / local.lstrip("/")).is_file():
            failures.append(f"{relative} references missing {local}")

home = (ROOT / "index.html").read_text(encoding="utf-8").lower()
for phrase in (
    "raw video never lands",
    "unknown faces",
    "not another nvr",
    "one windows pc",
    "mock:synthetic",
):
    if phrase not in home:
        failures.append(f"homepage lacks scope phrase: {phrase}")

demo = (ROOT / "demo/index.html").read_text(encoding="utf-8").lower()
script = (ROOT / "demo/demo.js").read_text(encoding="utf-8").lower()
for phrase in ("synthetic demo", "no camera", "nothing leaves this page"):
    if phrase not in demo:
        failures.append(f"demo lacks disclosure: {phrase}")
for phrase in ("frame/18", "hits.length>3", "count>=2", "cooldown=60"):
    if phrase not in script.replace(" ", ""):
        failures.append(f"demo does not mirror matcher behavior: {phrase}")

if failures:
    raise SystemExit("\n".join(f"- {failure}" for failure in failures))
print("Website verified: privacy boundary, honest scope, and synthetic matcher contract.")
