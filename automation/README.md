# Automation Suite — Algohire QA Assessment

Automates 3 test cases (TC-29, TC-12, TC-06/TC-23) using **Python 3.12+**, **Pytest**, and **Playwright**.

## Test files

| File | Test cases | Description |
|---|---|---|
| `test_tc29_admin_login.py` | TC-29 | Admin login security gate — wrong password rejected |
| `test_tc12_booking_creation.py` | TC-12, TC-14 | Booking happy path — confirmation screen + API call |
| `test_tc06_booking_validation.py` | TC-06, TC-23, TC-04 | Form validation — empty submit, short phone, invalid email |

Total: **15 individual test functions** across 3 files.

## Prerequisites

```bash
pip install pytest playwright
python -m playwright install chromium
```

## Environment variables

Set these before running — **never hardcode credentials**:

```bash
# Windows PowerShell
$env:BWB_BASE_URL   = "https://automationintesting.online"   # optional, this is the default
$env:BWB_ADMIN_USER = "admin"
$env:BWB_ADMIN_PASS = "your_password_here"                   # do not commit
```

```bash
# bash / macOS / Linux
export BWB_BASE_URL="https://automationintesting.online"
export BWB_ADMIN_USER="admin"
export BWB_ADMIN_PASS="your_password_here"
```

## Running the tests

```bash
# From the repo root
cd automation

# Run all tests
pytest -v

# Run one file
pytest test_tc29_admin_login.py -v

# Run with HTML report
pytest -v --html=../evidence/automation-report.html --self-contained-html
```

## Expected output (clean run)

```
test_tc29_admin_login.py::TestAdminLogin::test_wrong_password_shows_invalid_credentials  PASSED
test_tc29_admin_login.py::TestAdminLogin::test_wrong_password_does_not_show_admin_content PASSED
test_tc29_admin_login.py::TestAdminLogin::test_empty_credentials_rejected                 PASSED
test_tc29_admin_login.py::TestAdminLogin::test_valid_credentials_redirect_to_rooms        PASSED
test_tc12_booking_creation.py::TestBookingCreation::test_reservation_page_loads_...       PASSED
test_tc12_booking_creation.py::TestBookingCreation::test_price_summary_shows_...          PASSED
test_tc12_booking_creation.py::TestBookingCreation::test_booking_form_appears_...         PASSED
test_tc12_booking_creation.py::TestBookingCreation::test_valid_booking_shows_confirmation PASSED
test_tc12_booking_creation.py::TestBookingCreation::test_booking_confirmation_...         PASSED
test_tc06_booking_validation.py::TestBookingValidation::test_reservation_page_shows_...   PASSED
test_tc06_booking_validation.py::TestBookingValidation::test_reservation_page_shows_price PASSED
test_tc06_booking_validation.py::TestBookingValidation::test_empty_submit_shows_...       PASSED
...
15 passed in ~45s
```

## Design decisions

- **Stable locators**: use `#username`, `#password`, `#doLogin` (IDs), `input[name=firstname]`
  (name attributes), and `button:has-text('Reserve Now')` (text content). Avoids brittle CSS
  class selectors.
- **Shared environment resilience**: tests that depend on a room being available use `pytest.skip`
  when the Reserve Now button is absent, rather than failing — this distinguishes a
  test-environment issue from an actual defect.
- **Synthetic data**: all bookings use `@mailtest.example` email domain and 2027 dates.
- **No hardcoded credentials**: all sensitive values come from environment variables via `conftest.py`.
- **Network assertions**: `test_valid_booking_shows_confirmation` captures `POST /ui-api/booking`
  responses and asserts the HTTP status alongside the UI confirmation — testing both layers.

## Known limitations

- The shared environment may cause booking tests to `SKIP` if chosen room/dates are taken.
  Re-run with different dates if this happens.
- `GET /ui-api/room/{id}` currently returns 500 (BUG-08) — the reservation page renders
  from cached data, so TC-12 tests still pass, but this is a known server-side defect.
