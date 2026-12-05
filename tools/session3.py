"""Session 3: DevTools API observation — compare UI display vs API response bodies.
Heuristic: consistency oracle (UI vs API), state-based thinking, boundary values."""
import pathlib, sys, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session3"
OUT.mkdir(parents=True, exist_ok=True)
store = []

def shot(pg, name): pg.screenshot(path=str(OUT / name), full_page=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})

    # Capture ALL api responses with full bodies for comparison
    full_store = []
    def on_resp(r):
        url = r.url
        if any(x in url for x in ["/ui-api/", "room", "booking", "message", "auth"]):
            entry = {
                "method": r.request.method,
                "url": url,
                "status": r.status,
                "req_headers": {k: v for k, v in r.request.headers.items()
                                if k.lower() not in ("authorization","cookie","token")},
                "resp_body": None
            }
            try: entry["resp_body"] = r.text()[:8000]
            except: pass
            # redact tokens
            rb = str(entry["resp_body"] or "")
            if '"token"' in rb:
                entry["resp_body"] = "[REDACTED: token in body]"
            full_store.append(entry)
    pg.on("response", on_resp)

    # 1. Homepage — what does the UI-API return for rooms?
    pg.goto("https://automationintesting.online/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s3-01-homepage.png")
    rooms_on_screen = pg.evaluate("""
        () => Array.from(document.querySelectorAll('[class*="room"], [class*="Room"]'))
              .map(e => e.innerText.substring(0,100))
    """)
    print("Rooms visible on screen:", rooms_on_screen[:5])

    # 2. Reservation page — capture what API returns vs what UI shows
    pg.goto("https://automationintesting.online/reservation/1?checkin=2027-01-05&checkout=2027-01-07",
            wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s3-02-reservation.png")
    ui_price = pg.evaluate("""
        () => {
            const lines = document.body.innerText.split('\\n').filter(l => l.includes('£') || l.includes('per night'));
            return lines;
        }
    """)
    print("UI price lines:", ui_price)

    # 3. Try booking room that SHOULD be unavailable — what does API return?
    pg.goto("https://automationintesting.online/reservation/1?checkin=2026-12-05&checkout=2026-12-06",
            wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    reserve_btn = pg.query_selector("button:has-text('Reserve Now')")
    print("Reserve Now button on past dates:", "FOUND" if reserve_btn else "NOT FOUND")
    shot(pg, "s3-03-past-dates-reservation.png")
    if reserve_btn:
        reserve_btn.click(); pg.wait_for_timeout(2000)
        # fill with synthetic data
        if pg.query_selector("input[name=firstname]"):
            pg.fill("input[name=firstname]", "PastDate")
            pg.fill("input[name=lastname]",  "QATest")
            pg.fill("input[name=email]",     "pastdate@mailtest.example")
            pg.fill("input[name=phone]",     "07700900030")
            pg.click("button:has-text('Reserve Now')"); pg.wait_for_timeout(3000)
            shot(pg, "s3-04-past-date-booking-result.png")
            past_result = pg.evaluate("document.body.innerText")
            print("Past date booking result:", [l.strip() for l in past_result.splitlines()
                  if any(k in l for k in ["error","Error","confirm","Confirm","past","invalid"]) and l.strip()][:5])

    # 4. API-UI comparison: what fields does API return that UI doesn't show?
    pg.goto("https://automationintesting.online/reservation/2?checkin=2027-01-05&checkout=2027-01-07",
            wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    shot(pg, "s3-05-room2-reservation.png")

    # 5. Availability: does the calendar match what the API says is booked?
    pg.goto("https://automationintesting.online/reservation/1?checkin=2027-02-01&checkout=2027-02-28",
            wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(3000)
    unavail_days = pg.eval_on_selector_all(
        "[class*='unavailable'], [class*='Unavailable'], [class*='blocked'], [class*='booked']",
        "els => els.map(e => e.innerText.trim())"
    )
    print("Unavailable days on calendar (Feb 2027):", unavail_days)
    shot(pg, "s3-06-feb-availability.png")

    b.close()

# Save full API log
(OUT / "s3-api-log.json").write_text(json.dumps(full_store, indent=1), encoding="utf-8")
print("\nTotal API entries captured:", len(full_store))
print("\n--- API calls by endpoint ---")
for e in full_store:
    print(f"  {e['method']:6} {e['url'][:90]} → {e['status']}")
