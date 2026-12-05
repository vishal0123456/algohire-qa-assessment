"""Session 2: Admin area exploration — rooms CRUD, messages, report calendar, branding.
Heuristic: SFDIPOT (Structure, Function, Data, Interfaces, Platform, Operations, Time)."""
import os, pathlib, sys, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session2"
OUT.mkdir(parents=True, exist_ok=True)
USER = os.environ["BWB_ADMIN_USER"]; PASS = os.environ["BWB_ADMIN_PASS"]
store = []

def shot(pg, name): pg.screenshot(path=str(OUT / name), full_page=True)
def txt(pg, name):  (OUT / name).write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")

def login(pg):
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    pg.fill("#username", USER); pg.fill("#password", PASS); pg.click("#doLogin")
    pg.wait_for_timeout(4000)
    print("Post-login URL:", pg.url)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))
    login(pg)

    # ── 1. Rooms list ──────────────────────────────────────────────────────────
    shot(pg, "s2-01-rooms-list.png"); txt(pg, "s2-01-rooms.txt")

    # ── 2. Create a room (synthetic data) ─────────────────────────────────────
    # Look for create/add button
    add_btn = pg.query_selector("button:has-text('Create'), button:has-text('Add'), button:has-text('New')")
    if add_btn:
        print("Add button found:", add_btn.inner_text())
        add_btn.click(); pg.wait_for_timeout(2000)
        shot(pg, "s2-02-create-room-form.png")
        # Inspect form
        for el in pg.query_selector_all("input, select, textarea"):
            print(el.evaluate("e => e.tagName+'|id='+e.id+'|name='+e.name+'|type='+e.type"))
    else:
        print("No Add button found — looking for inline form...")
        # Sometimes the form is always visible at bottom of room list
        for el in pg.query_selector_all("input, select, textarea"):
            print(el.evaluate("e => e.tagName+'|id='+e.id+'|name='+e.name+'|type='+e.type"))

    # ── 3. Fill room creation form ─────────────────────────────────────────────
    try:
        # common field ids in restful-booker-platform
        pg.fill("#roomName", "999")
        pg.select_option("#type", "Single")
        pg.select_option("#accessible", "false")
        pg.fill("#roomPrice", "120")
        # tick features
        for feat in ["WiFi", "TV"]:
            cb = pg.query_selector(f"input[value='{feat}'], label:has-text('{feat}') input")
            if cb: cb.check()
        pg.click("id=createRoom")
        pg.wait_for_timeout(3000)
        shot(pg, "s2-03-after-create-room.png")
        txt(pg, "s2-03-rooms-after-create.txt")
        print("Room created, page:", pg.url)
    except Exception as e:
        print("Room create ERROR:", e)
        shot(pg, "s2-03-create-error.png")

    # ── 4. Validation: missing room number ────────────────────────────────────
    try:
        pg.fill("#roomName", "")
        pg.click("id=createRoom")
        pg.wait_for_timeout(2000)
        shot(pg, "s2-04-no-roomnum.png")
        body = pg.evaluate("document.body.innerText")
        err = [l.strip() for l in body.splitlines()
               if any(k in l.lower() for k in ["error","required","must","valid","room"]) and l.strip()]
        print("Empty room number errors:", err[:5] or "NONE VISIBLE")
    except Exception as e:
        print("Room validation test ERROR:", e)

    # ── 5. Messages ───────────────────────────────────────────────────────────
    pg.goto("https://automationintesting.online/admin/message", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s2-10-messages-list.png"); txt(pg, "s2-10-messages.txt")
    # Click first message to read it
    rows = pg.query_selector_all("tr[data-testid], tbody tr, .row div[class*='message'], div[class*='inbox'] div")
    print(f"Found {len(rows)} message rows")
    if rows:
        rows[0].click(); pg.wait_for_timeout(2000)
        shot(pg, "s2-11-message-open.png"); txt(pg, "s2-11-message-detail.txt")

    # ── 6. Report / Calendar ──────────────────────────────────────────────────
    pg.goto("https://automationintesting.online/admin/report", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s2-20-report.png"); txt(pg, "s2-20-report.txt")
    # Navigate to next month
    next_btn = pg.query_selector("button:has-text('Next'), a:has-text('Next')")
    if next_btn:
        next_btn.click(); pg.wait_for_timeout(2000)
        shot(pg, "s2-21-report-next-month.png")

    # ── 7. Branding ───────────────────────────────────────────────────────────
    pg.goto("https://automationintesting.online/admin/branding", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s2-30-branding.png"); txt(pg, "s2-30-branding.txt")
    for el in pg.query_selector_all("input, textarea"):
        v = el.evaluate("e => 'id='+e.id+' | val='+e.value.substring(0,30)")
        print("Branding field:", v)

    # ── 8. Logout + try protected page unauth ─────────────────────────────────
    pg.click("text=Logout"); pg.wait_for_timeout(2000)
    shot(pg, "s2-40-after-logout.png")
    # Try to access admin rooms directly
    pg.goto("https://automationintesting.online/admin/rooms", wait_until="networkidle", timeout=30000)
    pg.wait_for_timeout(2000)
    shot(pg, "s2-41-unauth-access.png")
    unauth_txt = pg.evaluate("document.body.innerText")
    print("Unauth access attempt shows:", unauth_txt[:200])

    b.close()

save(store, str(OUT / "s2-network.json"))
print("\nTotal network entries:", len(store))
