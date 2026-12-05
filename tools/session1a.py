"""Session 1a: guest availability + reservation form discovery. Synthetic data only."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from nethelper import make_logger, save
from playwright.sync_api import sync_playwright

OUT = EV_DIR = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "session1"
OUT.mkdir(parents=True, exist_ok=True)
store = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("response", make_logger(store))

    # 1. Landing page availability widget — valid future dates
    pg.goto("https://automationintesting.online/", wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2000)
    # inspect the booking form
    for el in pg.query_selector_all("#booking input, #booking button, form input, form button"):
        print(el.evaluate("e => e.tagName+'|id='+(e.id||'-')+'|name='+(e.name||'-')+'|type='+(e.type||'-')+'|ph='+(e.placeholder||'-')"))
    pg.screenshot(path=str(OUT / "s1-01-landing.png"))
    b.close()

save(store, str(OUT / "s1a-network.json"))
print("network entries:", len(store))
