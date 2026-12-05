"""Session 1b: availability widget behaviour + reach booking form. Synthetic data only."""
import pathlib, sys, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session1"
store = []

def shot(pg, name):
    pg.screenshot(path=str(OUT / name), full_page=False)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))

    pg.goto("https://automationintesting.online/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500)

    # availability widget inputs (first form on page: two text inputs + button)
    inputs = pg.query_selector_all("form input[type=text], input[type=text]")
    print("text inputs found:", len(inputs))

    # A: valid future dates
    in1, in2 = inputs[0], inputs[1]
    in1.fill("2026-12-15")
    in2.fill("2026-12-17")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-02-valid-dates-result.png")
    print("A url:", pg.url)
    links = pg.eval_on_selector_all("a", "els => els.map(e=>e.getAttribute('href'))")
    res_links = [l for l in links if l and l.startswith("/reservation")]
    print("reservation links:", res_links)

    # B: checkout BEFORE checkin
    in1.fill("2026-12-17"); in2.fill("2026-12-15")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-03-inverted-dates.png")
    body = pg.evaluate("document.body.innerText")
    print("B result snippet:", [l for l in body.splitlines() if "room" in l.lower() or "invalid" in l.lower() or "error" in l.lower()][:8])

    # C: past dates
    in1.fill("2025-12-15"); in2.fill("2025-12-17")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-04-past-dates.png")

    # D: same day in/out
    in1.fill("2026-12-20"); in2.fill("2026-12-20")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-05-same-day.png")

    # E: empty dates, straight click
    in1.fill(""); in2.fill("")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    shot(pg, "s1-06-empty-dates.png")

    # F: valid again, open a reservation link
    in1.fill("2026-12-15"); in2.fill("2026-12-17")
    pg.click("text=Check Availability")
    pg.wait_for_timeout(3000)
    res_links = [l for l in pg.eval_on_selector_all("a", "els=>els.map(e=>e.getAttribute('href'))") if l and l.startswith("/reservation")]
    if res_links:
        pg.goto("https://automationintesting.online" + res_links[0], wait_until="networkidle", timeout=60000)
        pg.wait_for_timeout(3000)
        shot(pg, "s1-07-reservation-page.png")
        print("F opened:", pg.url)
        # find Reserve Now / Book This Room
        for el in pg.query_selector_all("button, a"):
            t = el.inner_text().strip()
            if t and ("Reserve" in t or "Book" in t):
                print("action element:", t, el.get_attribute("href"))
    (OUT / "s1-05-landing-final.txt").write_text(pg.evaluate("document.body.innerText"), encoding="utf-8")
    b.close()

save(store, str(OUT / "s1b-network.json"))
print("network entries:", len(store))
