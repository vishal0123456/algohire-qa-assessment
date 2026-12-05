"""Fix session 2 gap: open a message detail in admin messages inbox."""
import os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session2"
USER = os.environ["BWB_ADMIN_USER"]; PASS = os.environ["BWB_ADMIN_PASS"]
store = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER); pg.fill("#password", PASS); pg.click("#doLogin")
    pg.wait_for_timeout(4000)
    pg.goto("https://automationintesting.online/admin/message", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    pg.screenshot(path=str(OUT / "s2-10-messages-list.png"), full_page=True)
    # dump all clickable elements
    els = pg.eval_on_selector_all("*", "els => els.filter(e=>e.onclick||e.getAttribute('role')==='button'||e.tagName==='BUTTON'||e.tagName==='A').map(e=>e.tagName+'|'+e.className.substring(0,40)+'|'+e.innerText.substring(0,30))")
    print("Clickables:", [e for e in els if any(k in e.lower() for k in ["message","row","inbox","subject","name"])][:10])
    # Try clicking anything that looks like a message row
    for sel in ["div[class*='message']", "p[class*='subject']", "div[class*='row']", ".card", "li"]:
        items = pg.query_selector_all(sel)
        if items:
            print(f"Trying selector '{sel}': {len(items)} items")
            items[0].click()
            pg.wait_for_timeout(2000)
            new_text = pg.evaluate("document.body.innerText")
            if "Subject" in new_text or "From" in new_text or "@" in new_text:
                pg.screenshot(path=str(OUT / "s2-11-message-open.png"), full_page=True)
                (OUT / "s2-11-message-detail.txt").write_text(new_text, encoding="utf-8")
                print("Message detail opened!")
                break
    b.close()
save(store, str(OUT / "s2-messages-network.json"))
