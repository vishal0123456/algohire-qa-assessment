import os, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
USER = os.environ["BWB_ADMIN_USER"]; PASS = os.environ["BWB_ADMIN_PASS"]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER); pg.fill("#password", PASS); pg.click("#doLogin"); pg.wait_for_timeout(4000)
    links = pg.eval_on_selector_all("a", "els => els.map(e => e.getAttribute('href'))")
    print("\n".join(sorted(set(links))))
    b.close()
