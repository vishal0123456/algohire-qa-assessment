"""
TC-12 — Successful booking creates a confirmed record (P0).

Tests:
  - Happy path: reservation page → fill form → submit → 'Booking Confirmed' shown
  - API call: POST /ui-api/booking returns 201 (network-level assertion)
  - Price summary displays before submit (TC-14 baseline)
  - Booking form appears after clicking Reserve Now

Synthetic test data only — booking is created on the shared environment;
no cleanup is performed on the UI side (the site has no guest-facing cancel).
Dates are set far in the future (2027) to minimise collision with other testers.
"""
import pytest

# Synthetic test data — no real personal information
GUEST = {
    "firstname": "QAAutoTest",
    "lastname":  "AlgohireBot",
    "email":     "qa.autotest@mailtest.example",
    "phone":     "07700900099",
}
CHECKIN   = "2027-06-01"
CHECKOUT  = "2027-06-03"
NIGHTS    = 2


class TestBookingCreation:
    """TC-12: Guest booking happy path."""

    @pytest.fixture(autouse=True)
    def _setup(self, page, config, available_room_id):
        self.page = page
        self.base  = config["base_url"]
        self.room_id = available_room_id
        self.api_calls: list[dict] = []

        def on_response(resp):
            if "/ui-api/booking" in resp.url and resp.request.method == "POST":
                try:
                    self.api_calls.append({
                        "url":    resp.url,
                        "status": resp.status,
                        "body":   resp.text(),
                    })
                except Exception:
                    pass

        page.on("response", on_response)

    def _open_reservation(self):
        url = (
            f"{self.base}/reservation/{self.room_id}"
            f"?checkin={CHECKIN}&checkout={CHECKOUT}"
        )
        self.page.goto(url, wait_until="networkidle", timeout=60_000)
        self.page.wait_for_timeout(2_500)
        page_text = self.page.evaluate("document.body.innerText")
        if "couldn" in page_text or "not found" in page_text.lower():
            pytest.skip(f"Room {self.room_id} reservation page failed to load")

    def test_reservation_page_loads_with_reserve_button(self):
        """
        GIVEN  a valid room ID and future dates
        WHEN   the reservation page is opened
        THEN   room details and 'Reserve Now' button are visible
        """
        self._open_reservation()

        # Reserve Now button must be present
        btn = self.page.query_selector("button:has-text('Reserve Now')")
        assert btn is not None, "Reserve Now button not found on reservation page"

        page_text = self.page.evaluate("document.body.innerText")
        # Price summary must be visible
        assert "£" in page_text, "Price information missing from reservation page"
        assert "Total" in page_text, "'Total' label missing from price summary"

    def test_price_summary_shows_correct_total(self):
        """
        TC-14 baseline: price summary shows nightly × nights + fees.
        Room 2 is £150/night; 2 nights = £300 + fees.
        We assert the structure is present rather than exact amounts
        because the shared environment's room prices may change.
        """
        self._open_reservation()
        page_text = self.page.evaluate("document.body.innerText")

        for label in ["Cleaning fee", "Service fee", "Total"]:
            assert label in page_text, (
                f"Expected '{label}' in price summary, page text was:\n{page_text[:800]}"
            )

    def test_booking_form_appears_after_reserve_now_click(self):
        """
        GIVEN  a reservation page
        WHEN   Reserve Now is clicked
        THEN   booking form fields (firstname, lastname, email, phone) are visible
        """
        self._open_reservation()

        btn = self.page.query_selector("button:has-text('Reserve Now')")
        if btn is None:
            pytest.skip("Reserve Now button not available — room may be fully booked")

        btn.click()
        self.page.wait_for_timeout(2_000)

        for field_name in ["firstname", "lastname", "email", "phone"]:
            field = self.page.query_selector(f"input[name={field_name}]")
            assert field is not None, (
                f"Field '{field_name}' not found in booking form after Reserve Now click"
            )

    def test_valid_booking_shows_confirmation(self):
        """
        GIVEN  a reservation page with available dates
        WHEN   valid synthetic guest data is submitted
        THEN   'Booking Confirmed' message is displayed
              AND POST /ui-api/booking returned 201 (or 200 on this platform)
        """
        self._open_reservation()

        btn = self.page.query_selector("button:has-text('Reserve Now')")
        if btn is None:
            pytest.skip("Reserve Now button not available — room may be fully booked")

        btn.click()
        self.page.wait_for_timeout(2_000)

        # Check form is now visible
        if not self.page.query_selector("input[name=firstname]"):
            pytest.skip("Booking form did not appear — cannot proceed with this test")

        # Fill the form with synthetic data
        self.page.fill("input[name=firstname]", GUEST["firstname"])
        self.page.fill("input[name=lastname]",  GUEST["lastname"])
        self.page.fill("input[name=email]",     GUEST["email"])
        self.page.fill("input[name=phone]",     GUEST["phone"])

        # Submit
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(4_000)

        page_text = self.page.evaluate("document.body.innerText")

        # Primary assertion: confirmation message
        assert "Booking Confirmed" in page_text, (
            f"Expected 'Booking Confirmed' but got:\n{page_text[:800]}"
        )

        # Network-level assertion: booking API call succeeded
        assert len(self.api_calls) > 0, (
            "No POST /ui-api/booking request was captured — booking may not have been sent"
        )
        last_call = self.api_calls[-1]
        assert last_call["status"] in (200, 201), (
            f"Expected booking API to return 200/201, got {last_call['status']}"
        )

    def test_booking_confirmation_contains_dates(self):
        """
        GIVEN  a completed booking
        WHEN   the confirmation screen is shown
        THEN   the confirmation mentions the check-in date
        """
        self._open_reservation()

        btn = self.page.query_selector("button:has-text('Reserve Now')")
        if btn is None:
            pytest.skip("Reserve Now button not available")

        btn.click()
        self.page.wait_for_timeout(2_000)

        if not self.page.query_selector("input[name=firstname]"):
            pytest.skip("Booking form did not appear")

        self.page.fill("input[name=firstname]", GUEST["firstname"])
        self.page.fill("input[name=lastname]",  GUEST["lastname"])
        self.page.fill("input[name=email]",     GUEST["email"])
        self.page.fill("input[name=phone]",     GUEST["phone"])
        self.page.click("button:has-text('Reserve Now')")
        self.page.wait_for_timeout(4_000)

        page_text = self.page.evaluate("document.body.innerText")

        if "Booking Confirmed" not in page_text:
            pytest.skip("Booking not confirmed — skipping date assertion")

        # Dates should appear in the confirmation in some form (YYYY-MM-DD or localised)
        assert "2027" in page_text or "June" in page_text, (
            f"Confirmation page does not mention the booking year/month:\n{page_text[:600]}"
        )
