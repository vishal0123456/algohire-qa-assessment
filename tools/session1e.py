"""Session 1e: confirmation page details + contact form edge cases. Use January 2027 dates."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session1"
store = []

def shot(pg, name): pg.screenshot(path=str(OUT / name), full_page=True)

def open_and_click_reserve(pg, room, ci, co):
    """Navigate to reservation page and click Reserve Now, return False if button not found."""
    pg.goto(
        f"https://automationintesting.online/reservation/{room}?checkin={ci}&checkout={co}",
        wait_until="networkidle", timeout=60000
    )
    pg.wait_for_timeout(2500)
    btn = pg.query_selector("button:has-text('Reserve Now')")
    if not btn:
        print(f"  Reserve Now button NOT found at {ci}–{co}")
        return False
    btn.click()
    pg.wait_for_timeout(2000)
    return True

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))

    # ── A: Confirmation screen — use room 2 Jan 2027 (very likely free) ───────
    if open_and_click_reserve(pg, 2, "2027-01-10", "2027-01-12"):
        pg.fill("input[name=firstname]", "ConfirmTest")
        pg.fill("input[name=lastname]",  "QAVerify")
        pg.fill("input[name=email]",     "confirm.test@mailtest.example")
        pg.fill("input[name=phone]",     "07700900010")
        shot(pg, "s1-30-before-submit.png")
        pg.click("button:has-text('Reserve Now')")
        pg.wait_for_timeout(4000)
        shot(pg, "s1-30-confirmation.png")
        conf = pg.evaluate("document.body.innerText")
        (OUT / "s1-30-confirmation.txt").write_text(conf, encoding="utf-8")
        print("CONFIRMATION PAGE:")
        print(conf[:2000])
    else:
        print("CASE A SKIPPED – Reserve Now not available")

    # ── B: Short phone — room 2, different dates ──────────────────────────────
    if open_and_click_reserve(pg, 2, "2027-01-13", "2027-01-14"):
        pg.fill("input[name=firstname]", "PhoneTest")
        pg.fill("input[name=lastname]",  "QAShort")
        pg.fill("input[name=email]",     "phonetest@mailtest.example")
        pg.fill("input[name=phone]",     "123")
        pg.click("button:has-text('Reserve Now')")
        pg.wait_for_timeout(3000)
        shot(pg, "s1-31-shortphone-response.png")
        short_txt = pg.evaluate("document.body.innerText")
        (OUT / "s1-31-shortphone.txt").write_text(short_txt, encoding="utf-8")
        err_lines = [l.strip() for l in short_txt.splitlines()
                     if any(k in l.lower() for k in ["error","valid","phone","digit","must","short","11","size"]) and l.strip()]
        print("\nSHORT PHONE errors shown:", err_lines or "NONE VISIBLE")
    else:
        print("CASE B SKIPPED")

    # ── C: 200-char name ──────────────────────────────────────────────────────
    if open_and_click_reserve(pg, 2, "2027-01-15", "2027-01-16"):
        pg.fill("input[name=firstname]", "A" * 200)
        pg.fill("input[name=lastname]",  "B" * 200)
        pg.fill("input[name=email]",     "longname@mailtest.example")
        pg.fill("input[name=phone]",     "07700900011")
        pg.click("button:has-text('Reserve Now')")
        pg.wait_for_timeout(3000)
        shot(pg, "s1-32-longname-response.png")
        long_txt = pg.evaluate("document.body.innerText")
        (OUT / "s1-32-longname.txt").write_text(long_txt, encoding="utf-8")
        err_lines2 = [l.strip() for l in long_txt.splitlines()
                      if any(k in l.lower() for k in ["error","valid","name","long","max","size","18","30"]) and l.strip()]
        print("LONG NAME errors shown:", err_lines2 or "NONE VISIBLE")
    else:
        print("CASE C SKIPPED")

    # ── D: Contact form — valid message ───────────────────────────────────────
    pg.goto("https://automationintesting.online/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500)
    pg.fill("#name",    "ContactTest")
    pg.fill("#email",   "contact.qa@mailtest.example")
    pg.fill("#phone",   "07700900020")
    pg.fill("#subject", "QA Test Message Subject")
    for el in pg.query_selector_all("textarea"):
        print("textarea:", el.evaluate("e => 'id='+e.id+' name='+e.name"))
        el.fill("Synthetic QA test message — please disregard.")
        break
    shot(pg, "s1-40-contact-before-submit.png")
    pg.click("text=Submit")
    pg.wait_for_timeout(3500)
    shot(pg, "s1-40-contact-submit.png")
    contact_txt = pg.evaluate("document.body.innerText")
    (OUT / "s1-40-contact.txt").write_text(contact_txt, encoding="utf-8")
    conf_lines = [l.strip() for l in contact_txt.splitlines()
                  if any(k in l.lower() for k in ["thank","sent","success","confirm","received","error"]) and l.strip()]
    print("\nCONTACT FORM result:", conf_lines or "NO FEEDBACK VISIBLE")

    # ── E: Contact form — empty submit ────────────────────────────────────────
    pg.reload(); pg.wait_for_timeout(2500)
    pg.click("text=Submit")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-41-contact-empty.png")
    empty_contact = pg.evaluate("document.body.innerText")
    (OUT / "s1-41-contact-empty.txt").write_text(empty_contact, encoding="utf-8")
    err_contact = [l.strip() for l in empty_contact.splitlines()
                   if any(k in l.lower() for k in ["required","must","error","valid","fill","empty"]) and l.strip()]
    print("CONTACT EMPTY errors:", err_contact or "NONE VISIBLE")

    # ── F: Contact form — invalid email ───────────────────────────────────────
    pg.reload(); pg.wait_for_timeout(2500)
    pg.fill("#name",  "BadEmail")
    pg.fill("#email", "notanemail")
    pg.fill("#phone", "07700900021")
    pg.fill("#subject","Bad email test")
    for el in pg.query_selector_all("textarea"):
        el.fill("Invalid email test message."); break
    pg.click("text=Submit")
    pg.wait_for_timeout(2500)
    shot(pg, "s1-42-contact-bademail.png")
    bademail_txt = pg.evaluate("document.body.innerText")
    email_errs = [l.strip() for l in bademail_txt.splitlines()
                  if any(k in l.lower() for k in ["email","valid","error","format"]) and l.strip()]
    print("CONTACT BAD EMAIL errors:", email_errs or "NONE VISIBLE")

    b.close()

save(store, str(OUT / "s1e-network.json"))
print("\nTotal network entries:", len(store))
for e in store:
    if ("message" in e["url"] or "booking" in e["url"]) and e["method"] == "POST":
        print(f"  POST {e['url']} → {e['status']}")
