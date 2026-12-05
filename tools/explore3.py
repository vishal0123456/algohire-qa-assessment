"""Login to admin, visit each admin section, save text/screenshot + API calls seen."""
import os, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
USER = os.environ["BWB_ADMIN_USER"]; PASS = os.environ["BWB_ADMIN_PASS"]
SECTIONS = [("/admin/message","admin-messages"),("/admin/branding","admin-branding")]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1440,"height":900})
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER); pg.fill("#password", PASS); pg.click("#doLogin")
    pg.wait_for_timeout(5000)
    print("post-login url:", pg.url)
    for path, name in SECTIONS:
        try:
            api = []
            pg.on("response", lambda r, api=api: api.append(f"{r.status} {r.request.method} {r.url}"))
            pg.goto("https://automationintesting.online" + path, wait_until="networkidle", timeout=45000)
            pg.wait_for_timeout(3000)
            (OUT / f"{name}.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
            pg.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
            (OUT / f"{name}-api.log").write_text("\n".join(a for a in api if "ui-api" in a or "booking" in a), encoding="utf-8")
            print(f"{name}: captured ({len(api)} requests)")
            pg.remove_listener("response", None) if False else None
        except Exception as e:
            print(f"{name} FAIL: {e}")
    b.close()
