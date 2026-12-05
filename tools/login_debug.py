import os, pathlib, json
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
USER = os.environ["BWB_ADMIN_USER"]; PASS = os.environ["BWB_ADMIN_PASS"]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width":1440,"height":900})
    events = []
    pg.on("response", lambda r: events.append(f"{r.status} {r.request.method} {r.url}"))
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER); pg.fill("#password", PASS); pg.click("#doLogin")
    pg.wait_for_timeout(6000)
    print("URL:", pg.url)
    txt = pg.evaluate("document.body.innerText")
    (OUT / "admin-after-login.txt").write_text(txt, encoding="utf-8")
    pg.screenshot(path=str(OUT / "admin-after-login.png"), full_page=True)
    (OUT / "admin-network.log").write_text("\n".join(events), encoding="utf-8")
    print(txt[:600])
    b.close()
