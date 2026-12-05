"""Renders SPA pages with Playwright, saves visible text + screenshot for product understanding."""
import sys, pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"; OUT.mkdir(parents=True, exist_ok=True)
PAGES = {
    "home": "https://automationintesting.online/",
    "rooms": "https://automationintesting.online/rooms",
    "admin": "https://automationintesting.online/admin",
}

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    for name, url in PAGES.items():
        try:
            pg.goto(url, wait_until="networkidle", timeout=45000)
            pg.wait_for_timeout(2000)
            text = pg.evaluate("document.body.innerText")
            (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
            pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
            print(f"=== {name} OK ===")
        except Exception as e:
            print(f"=== {name} FAIL: {e} ===")
    b.close()
