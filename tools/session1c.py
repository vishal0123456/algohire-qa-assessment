"""Session 1c: reservation page deep-dive + complete a booking with synthetic data."""
import pathlib, sys, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session1"
store = []

FIRST = "TestGuest"
LAST  = "QASynthetic"
EMAIL = "testguest.qasynth@mailtest.example"
PHONE = "07700900001"

def shot(pg, name, full=True):
    pg.screenshot(path=str(OUT / name), full_page=full)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))

    # Open room 1 reservation for 2 nights
    pg.goto(
        "https://automationintesting.online/reservation/1?checkin=2026-12-15&checkout=2026-12-17",
        wait_until="networkidle", timeout=60000
    )
    pg.wait_for_timeout(3000)
    shot(pg, "s1-10-reservation-load.png")
    page_text = pg.evaluate("document.body.innerText")
    (OUT / "s1-10-reservation.txt").write_text(page_text, encoding="utf-8")
    print("--- Reservation page content ---")
    print(page_text[:2000])

    # Inspect booking form fields on reservation page
    print("\n--- Reservation form fields ---")
    for el in pg.query_selector_all("input, select, textarea"):
        print(el.evaluate("e => e.tagName+'|id='+(e.id||'-')+'|name='+(e.name||'-')+'|type='+(e.type||'-')+'|ph='+(e.placeholder||'-')"))

    # Click Reserve Now
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-11-after-reserve-click.png")
    print("\n--- After Reserve Now click ---")
    after_text = pg.evaluate("document.body.innerText")
    (OUT / "s1-11-after-reserve.txt").write_text(after_text, encoding="utf-8")
    print(after_text[:1500])

    # Inspect any new form fields
    print("\n--- Form fields after Reserve Now ---")
    for el in pg.query_selector_all("input, select, textarea"):
        print(el.evaluate("e => e.tagName+'|id='+(e.id||'-')+'|name='+(e.name||'-')+'|type='+(e.type||'-')+'|ph='+(e.placeholder||'-')"))

    b.close()

save(store, str(OUT / "s1c-network.json"))
print("\nNetwork entries:", len(store))
