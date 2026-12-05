"""Explore rooms page and admin area (login via env credentials), capture text + screenshots + network log."""
import os, pathlib, json
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
OUT.mkdir(parents=True, exist_ok=True)
USER = os.environ.get("BWB_ADMIN_USER", "")
PASS = os.environ.get("BWB_ADMIN_PASS", "")
assert USER and PASS, "set BWB_ADMIN_USER / BWB_ADMIN_PASS environment variables"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    reqs = []
    pg.on("request", lambda r: reqs.append(f"{r.method} {r.url}"))
    pg.on("response", lambda r: reqs.append(f"  -> {r.status}"))

    # Rooms page, patient wait
    pg.goto("https://automationintesting.online/rooms", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(4000)
    (OUT / "rooms.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
    pg.screenshot(path=str(OUT / "rooms.png"), full_page=True)

    # Admin login
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER)
    pg.fill("#password", PASS)
    pg.click("#doLogin")
    pg.wait_for_url("**/admin/**", timeout=30000)
    pg.wait_for_timeout(3000)
    (OUT / "admin-home.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
    pg.screenshot(path=str(OUT / "admin-home.png"), full_page=True)
    (OUT / "admin-network.log").write_text("\n".join(reqs), encoding="utf-8")
    print("login OK, url:", pg.url)

    # Admin subpages
    for path, name in [("/admin/rooms", "admin-rooms"), ("/admin/booking", "admin-booking"),
                       ("/admin/messages", "admin-messages"), ("/admin/report", "admin-report"),
                       ("/branding", "admin-branding")]:
        try:
            pg.goto("https://automationintesting.online" + path, wait_until="networkidle", timeout=45000)
            pg.wait_for_timeout(2500)
            (OUT / f"{name}.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
            pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
            print(f"{name}: {pg.url}")
        except Exception as e:
            print(f"{name} FAIL: {e}")
    b.close()
