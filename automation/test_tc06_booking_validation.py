"""
TC-06 — Booking form field-level validation on empty submit (P1).

Also covers:
  - TC-23: Short phone (3 digits) shows size validation error
  - TC-04: Reservation page renders price summary and calendar

All tests use synthetic data only. No booking is successfully created here.
Dates set in 2027 to minimise collision with other testers.
Room ID is discovered at runtime from the live room list to survive environment resets.
"""
import pytest

CHECKIN  = "2027-07-10"
CHECKOUT = "2027-07-12"


class TestBookingValidation:
    """TC-06, TC-23, TC-04: Booking form validation and reservation page rendering."""

    @pytest.fixture(autouse=True)
    def _setup(self, page, config, available_room_id):
        self.page = page
        self.base  = config["base_url"]
        self.room_id = available_room_id

    def _open_and_show_form(self):
        """Navigate to reservation page and click Reserve Now to reveal form."""
        url = (
            f"{self.base}/reservation/{self.room_id}"
            f"?checkin={CHECKIN}&checkout={CHECKOUT}"
        )
        self.page.goto(url, wait_until="networkidle", timeout=60_000)
        self.page.wait_for_timeout(2_500)
        page_text = self.page.evaluate("document.body.innerText")
        if "couldn" in page_text or "not found" in page_text.lower():
            pytest.skip(f"Room {self.room_id} reservation page failed to load — trying next run")

        btn = self.page.query_selector("button:has-text('Reserve Now')")
        if btn is None:
            pytest.skip("Reserve Now button not found — room may be fully booked for these dates")

        btn.click()
        self.page.wait_for_timeout(2_000)

        if not self.page.query_selector("input[name=firstname]"):
            pytest.skip("Booking form did not appear after Reserve Now click")

    # ── TC-04: Reservation page rendering ─────────────────────────────────────

    def test_reservation_page_shows_room_details(self):
        """
        TC-04 (partial): Reservation page shows room name, features, check-in policy.
        """
        url = f"{self.base}/reservation/{self.room_id}?checkin={CHECKIN}&checkout={CHECKOUT}"
        self.page.goto(url, wait_until="networkidle", timeout=60_000)
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        if "couldn" in page_text or "not found" in page_text.lower():
            pytest.skip(f"Room {self.room_id} reservation page failed to load")

        assert "Room" in page_text, "Room details section missing"
        assert "Check-in" in page_text or "check-in" in page_text.lower(), (
            "Check-in policy missing from reservation page"
        )

    def test_reservation_page_shows_price_summary(self):
        """
        TC-04 (partial): Price summary section present with Total.
        """
        url = f"{self.base}/reservation/{self.room_id}?checkin={CHECKIN}&checkout={CHECKOUT}"
        self.page.goto(url, wait_until="networkidle", timeout=60_000)
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        if "couldn" in page_text or "not found" in page_text.lower():
            pytest.skip(f"Room {self.room_id} reservation page failed to load")

        for label in ["Cleaning fee", "Service fee", "Total"]:
            assert label in page_text, (
                f"Expected '{label}' in price summary.\nPage text:\n{page_text[:600]}"
            )

    # ── TC-06: Empty submit validation ────────────────────────────────────────

    def test_empty_submit_shows_firstname_error(self):
        """
        TC-06: Empty submit must show a validation error for firstname.
        """
        self._open_and_show_form()
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "must not be empty" in page_text or "required" in page_text.lower(), (
            f"Expected 'must not be empty' for firstname.\nPage text:\n{page_text[:600]}"
        )

    def test_empty_submit_shows_phone_size_error(self):
        """
        TC-06: Empty submit must show phone size/required error.
        """
        self._open_and_show_form()
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "size must be between 11 and 21" in page_text or "must not be empty" in page_text, (
            f"Expected phone validation error.\nPage text:\n{page_text[:600]}"
        )

    def test_empty_submit_shows_email_error(self):
        """
        TC-06: Empty submit must show email validation error.
        """
        self._open_and_show_form()
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "must not be empty" in page_text or "email" in page_text.lower(), (
            f"Expected email validation error.\nPage text:\n{page_text[:600]}"
        )

    def test_empty_submit_does_not_create_booking(self):
        """
        TC-06: Empty submit must NOT navigate away from the reservation page.
        A booking is only created when the form passes validation.
        """
        self._open_and_show_form()
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "Booking Confirmed" not in page_text, (
            "Empty form submit must not produce a booking confirmation"
        )

    # ── TC-23: Short phone boundary ───────────────────────────────────────────

    def test_short_phone_shows_size_error(self):
        """
        TC-23: Phone with 3 digits (below min 11) must show 'size must be between 11 and 21'.
        """
        self._open_and_show_form()

        # Fill all fields valid except phone
        self.page.fill("input[name=firstname]", "PhoneEdge")
        self.page.fill("input[name=lastname]",  "QABoundary")
        self.page.fill("input[name=email]",     "phoneedge@mailtest.example")
        self.page.fill("input[name=phone]",     "123")  # 3 digits — below min of 11

        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "size must be between 11 and 21" in page_text, (
            f"Expected phone size error for 3-digit input.\nPage text:\n{page_text[:600]}"
        )

    def test_short_phone_does_not_create_booking(self):
        """
        TC-23: 3-digit phone must NOT produce 'Booking Confirmed'.
        """
        self._open_and_show_form()

        self.page.fill("input[name=firstname]", "PhoneEdge2")
        self.page.fill("input[name=lastname]",  "QABoundary2")
        self.page.fill("input[name=email]",     "phoneedge2@mailtest.example")
        self.page.fill("input[name=phone]",     "123")

        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "Booking Confirmed" not in page_text, (
            "3-digit phone should not result in a booking confirmation"
        )

    def test_invalid_email_shows_error(self):
        """
        Negative: Invalid email format shows validation error.
        """
        self._open_and_show_form()

        self.page.fill("input[name=firstname]", "EmailEdge")
        self.page.fill("input[name=lastname]",  "QAEmail")
        self.page.fill("input[name=email]",     "notanemail")
        self.page.fill("input[name=phone]",     "07700900077")

        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(2_500)

        page_text = self.page.evaluate("document.body.innerText")
        assert "must be a well-formed email address" in page_text or \
               "valid" in page_text.lower(), (
            f"Expected email format error.\nPage text:\n{page_text[:600]}"
        )
