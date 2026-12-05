"""Capture guest-side rooms page and one room detail/booking page."""
import pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1440,"height":900})
    pg.goto("https://automationintesting.online/rooms", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(5000)
    (OUT / "rooms.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
    pg.screenshot(path=str(OUT / "rooms.png"), full_page=True)
    print("rooms url:", pg.url, "text len:", len((OUT/"rooms.txt").read_text()))
    # open first room detail
    try:
        pg.click("a:has-text('Single')", timeout=10000)
        pg.wait_for_timeout(3000)
        print("after click url:", pg.url)
        (OUT / "room-detail.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
        pg.screenshot(path=str(OUT / "room-detail.png"), full_page=True)
        (OUT / "room-detail-url.txt").write_text(pg.url, encoding="utf-8")
    except Exception as e:
        print("detail FAIL:", e)
    b.close()
