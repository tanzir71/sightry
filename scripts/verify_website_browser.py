from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = os.environ.get("SIGHTRY_SITE_URL", "http://127.0.0.1:4193")
OUTPUT = Path(__file__).resolve().parents[1] / "test-results" / "website"
OUTPUT.mkdir(parents=True, exist_ok=True)
errors: list[str] = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page.on(
        "console",
        lambda message: errors.append(message.text) if message.type == "error" else None,
    )
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="networkidle")
    page.get_by_role(
        "heading", name="Know when someone you know shows up. Nothing leaves your PC."
    ).wait_for()
    page.screenshot(path=OUTPUT / "home.png", full_page=True)
    page.goto(f"{BASE}/demo/", wait_until="networkidle")
    page.get_by_text("Browser-drawn frames", exact=False).wait_for()
    page.get_by_text("Ada · confirmed", exact=False).wait_for(timeout=10_000)
    page.locator('[data-scenario="unknown"]').click()
    page.get_by_text("Unknown synthetic face discarded", exact=False).wait_for(timeout=5_000)
    page.locator('.sidebar [data-view="events"]').click()
    page.get_by_role("heading", name="Confirmed events").wait_for()
    page.screenshot(path=OUTPUT / "demo-events.png", full_page=False)
    page.close()

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    mobile.goto(f"{BASE}/demo/", wait_until="networkidle")
    mobile.get_by_role("button", name="Open navigation").click()
    mobile.locator(".sidebar.open").wait_for()
    overflow = mobile.evaluate(
        "document.documentElement.scrollWidth-document.documentElement.clientWidth"
    )
    if overflow > 1:
        errors.append(f"mobile overflow: {overflow}px")
    mobile.screenshot(path=OUTPUT / "demo-mobile.png", full_page=False)
    browser.close()

if errors:
    raise SystemExit("\n".join(f"- {error}" for error in errors))
print(
    "Browser verification passed: home, alert gate, unknown discard, events, and mobile navigation."
)
