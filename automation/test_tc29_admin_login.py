"""
TC-29 — Admin login with wrong password shows 'Invalid credentials'
         and stays on the login page (security gate, P0).

Covers:
  - Wrong password is rejected (no redirect to admin area)
  - 'Invalid credentials' message displayed to the user
  - Valid credentials succeed (positive baseline)
  - Empty credentials rejected

Heuristic: boundary + negative (auth state)
"""
import pytest


WRONG_PASS = "WRONGPASSWORD_QA_TEST"


class TestAdminLogin:
    """TC-29: Admin login security gate."""

    # ── Helper ────────────────────────────────────────────────────────────────
    @staticmethod
    def _go_to_login(page, base_url: str):
        page.goto(f"{base_url}/admin", wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(1_500)

    @staticmethod
    def _fill_and_submit(page, username: str, password: str):
        page.fill("#username", username)
        page.fill("#password", password)
        page.click("#doLogin")
        page.wait_for_timeout(3_000)

    # ── Tests ─────────────────────────────────────────────────────────────────

    def test_wrong_password_shows_invalid_credentials(self, page, config):
        """
        GIVEN the admin login page
        WHEN  wrong password is submitted
        THEN  'Invalid credentials' message appears and URL stays on /admin
        """
        self._go_to_login(page, config["base_url"])
        self._fill_and_submit(page, config["admin_user"], WRONG_PASS)

        # Assert: still on /admin (no redirect)
        assert "/admin" in page.url, (
            f"Expected to stay on /admin after wrong password, but URL is: {page.url}"
        )

        # Assert: error message visible
        page_text = page.evaluate("document.body.innerText")
        assert "Invalid credentials" in page_text, (
            f"Expected 'Invalid credentials' message, but page text was:\n{page_text[:500]}"
        )

        # Assert: NOT on the rooms management page
        assert page.url.rstrip("/") == f"{config['base_url']}/admin", (
            "Wrong password must NOT redirect to admin/rooms"
        )

    def test_wrong_password_does_not_show_admin_content(self, page, config):
        """
        GIVEN  the admin login page
        WHEN   wrong password is submitted
        THEN   admin-only elements (Rooms, Report, Branding nav links) are NOT visible
        """
        self._go_to_login(page, config["base_url"])
        self._fill_and_submit(page, config["admin_user"], WRONG_PASS)

        page_text = page.evaluate("document.body.innerText")

        # These nav items only appear after successful login
        for protected in ["Rooms\nReport\nBranding", "Room #", "Create"]:
            assert protected not in page_text, (
                f"Admin content '{protected}' should not be visible after wrong password"
            )

    def test_empty_credentials_rejected(self, page, config):
        """
        GIVEN the admin login page
        WHEN  both fields are empty and Login is clicked
        THEN  the user stays on /admin — no redirect
        """
        self._go_to_login(page, config["base_url"])
        self._fill_and_submit(page, "", "")

        assert "/admin" in page.url, (
            f"Empty credentials should not redirect away from /admin, got: {page.url}"
        )
        # Admin-only content must not appear
        assert "Room #" not in page.evaluate("document.body.innerText")

    @pytest.mark.skipif(
        not __import__("os").environ.get("BWB_ADMIN_PASS"),
        reason="BWB_ADMIN_PASS not set — skipping positive login test"
    )
    def test_valid_credentials_redirect_to_rooms(self, page, config):
        """
        GIVEN the admin login page
        WHEN  valid credentials are submitted
        THEN  user is redirected to /admin/rooms
        """
        self._go_to_login(page, config["base_url"])
        self._fill_and_submit(page, config["admin_user"], config["admin_pass"])

        assert "admin/rooms" in page.url, (
            f"Valid credentials should redirect to /admin/rooms, got: {page.url}"
        )
        page_text = page.evaluate("document.body.innerText")
        assert "Room #" in page_text or "Rooms" in page_text, (
            "Admin rooms content should be visible after valid login"
        )
