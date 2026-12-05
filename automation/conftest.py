"""
Pytest configuration for Algohire QA automation suite.
Credentials and base URLs are read from environment variables only —
never hardcoded.
"""
import os
import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page


# ── Configuration ─────────────────────────────────────────────────────────────
BASE_URL   = os.environ.get("BWB_BASE_URL",   "https://automationintesting.online")
ADMIN_USER = os.environ.get("BWB_ADMIN_USER", "")
ADMIN_PASS = os.environ.get("BWB_ADMIN_PASS", "")

VIEWPORT = {"width": 1440, "height": 900}


# ── Browser fixture (session-scoped — start once per test run) ────────────────
@pytest.fixture(scope="session")
def browser_instance():
    with sync_playwright() as pw:
        b: Browser = pw.chromium.launch(headless=True)
        yield b
        b.close()


# ── Page fixture (function-scoped — fresh page per test) ──────────────────────
@pytest.fixture
def page(browser_instance):
    ctx: BrowserContext = browser_instance.new_context(viewport=VIEWPORT)
    pg: Page = ctx.new_page()
    yield pg
    pg.close()
    ctx.close()


# ── Expose config to tests ─────────────────────────────────────────────────────
@pytest.fixture
def config():
    return {
        "base_url":   BASE_URL,
        "admin_user": ADMIN_USER,
        "admin_pass": ADMIN_PASS,
    }


# ── Room discovery fixture (session-scoped) ───────────────────────────────────
@pytest.fixture(scope="session")
def available_room_id(browser_instance):
    """
    Discover a working room ID by loading the home page and reading
    the first /reservation/{id} link. Falls back to room ID 1.
    """
    ctx = browser_instance.new_context(viewport=VIEWPORT)
    pg  = ctx.new_page()
    room_id = None
    try:
        pg.goto(BASE_URL, wait_until="networkidle", timeout=45_000)
        pg.wait_for_timeout(2_000)
        links = pg.eval_on_selector_all(
            "a[href*='/reservation/']",
            "els => els.map(e => e.getAttribute('href'))"
        )
        for link in (links or []):
            if link and "/reservation/" in link:
                try:
                    room_id = int(link.split("/reservation/")[1].split("?")[0])
                    break
                except (ValueError, IndexError):
                    continue
    except Exception:
        pass
    finally:
        pg.close()
        ctx.close()
    return room_id if room_id else 1
