import pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "explore"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto("https://automationintesting.online/admin", wait_until="networkidle", timeout=60000)
    html = pg.content()
    (OUT / "admin-login.html").write_text(html, encoding="utf-8")
    # list all inputs and buttons
    for el in pg.query_selector_all("input, button"):
        print(el.evaluate("e => e.tagName + ' | name=' + (e.name||'-') + ' | id=' + (e.id||'-') + ' | type=' + (e.type||'-') + ' | text=' + (e.innerText||e.placeholder||'-')"))
    b.close()
