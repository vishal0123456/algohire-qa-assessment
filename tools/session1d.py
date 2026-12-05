"""Session 1d: submit booking (valid + edge cases), capture confirmation/error state."""
import pathlib, sys, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session1"
store = []

def shot(pg, name): pg.screenshot(path=str(OUT / name), full_page=True)

def open_reservation(pg, room=1, ci="2026-12-15", co="2026-12-17"):
    pg.goto(
        f"https://automationintesting.online/reservation/{room}?checkin={ci}&checkout={co}",
        wait_until="networkidle", timeout=60000
    )
    pg.wait_for_timeout(2500)
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(2000)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))

    # ── CASE 1: Valid booking ──────────────────────────────────────────────────
    open_reservation(pg)
    pg.fill("input[name=firstname]", "TestGuest")
    pg.fill("input[name=lastname]",  "QASynth")
    pg.fill("input[name=email]",     "testguest.qasynth@mailtest.example")
    pg.fill("input[name=phone]",     "07700900001")
    shot(pg, "s1-20-valid-booking-filled.png")
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(4000)
    shot(pg, "s1-21-valid-booking-result.png")
    result_text = pg.evaluate("document.body.innerText")
    (OUT / "s1-21-booking-result.txt").write_text(result_text, encoding="utf-8")
    print("CASE 1 (valid):", [l.strip() for l in result_text.splitlines()
                               if any(k in l.lower() for k in ["confirm","success","booking","error","ref","id"]) and l.strip()][:8])

    # ── CASE 2: Empty submit ───────────────────────────────────────────────────
    open_reservation(pg)
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-22-empty-submit.png")
    empty_text = pg.evaluate("document.body.innerText")
    print("CASE 2 (empty):", [l.strip() for l in empty_text.splitlines()
                               if any(k in l.lower() for k in ["required","valid","error","must","enter","fill"]) and l.strip()][:8])

    # ── CASE 3: Invalid email ──────────────────────────────────────────────────
    open_reservation(pg)
    pg.fill("input[name=firstname]", "TestGuest")
    pg.fill("input[name=lastname]",  "QASynth")
    pg.fill("input[name=email]",     "not-an-email")
    pg.fill("input[name=phone]",     "07700900002")
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-23-bad-email.png")
    email_text = pg.evaluate("document.body.innerText")
    print("CASE 3 (bad email):", [l.strip() for l in email_text.splitlines()
                                   if any(k in l.lower() for k in ["email","valid","error","invalid"]) and l.strip()][:5])

    # ── CASE 4: Short phone (3 digits) ────────────────────────────────────────
    open_reservation(pg)
    pg.fill("input[name=firstname]", "TestGuest")
    pg.fill("input[name=lastname]",  "QASynth")
    pg.fill("input[name=email]",     "testguest@mailtest.example")
    pg.fill("input[name=phone]",     "123")
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-24-short-phone.png")
    phone_text = pg.evaluate("document.body.innerText")
    print("CASE 4 (short phone):", [l.strip() for l in phone_text.splitlines()
                                     if any(k in l.lower() for k in ["phone","valid","error","digit"]) and l.strip()][:5])

    # ── CASE 5: Very long name (200 chars) ────────────────────────────────────
    open_reservation(pg)
    pg.fill("input[name=firstname]", "A" * 200)
    pg.fill("input[name=lastname]",  "B" * 200)
    pg.fill("input[name=email]",     "long@mailtest.example")
    pg.fill("input[name=phone]",     "07700900003")
    pg.click("text=Reserve Now")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-25-long-name.png")
    long_text = pg.evaluate("document.body.innerText")
    print("CASE 5 (long name):", [l.strip() for l in long_text.splitlines()
                                   if any(k in l.lower() for k in ["confirm","success","error","booking","long","max"]) and l.strip()][:6])

    b.close()

save(store, str(OUT / "s1d-network.json"))
print("\nTotal network entries:", len(store))
# print any booking API calls
for e in store:
    if "booking" in e["url"] and e["method"] in ("POST","PUT"):
        print(f"  {e['method']} {e['url']} → {e['status']} | resp: {str(e['resp_body'])[:300]}")
