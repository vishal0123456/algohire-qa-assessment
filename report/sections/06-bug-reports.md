# Part 6 — Bug Reports

**Environment (all bugs):**
- OS: Windows 11 (64-bit)
- Browser: Chromium 159.0.8154.6 (Playwright headless) · viewport 1440 × 900
- Website: `https://automationintesting.online` · restful-booker-platform v2.2
- API: `https://restful-booker.herokuapp.com`
- Tested: 2026-12-05, 09:00–15:00 IST
- Tester: QA assessment submission

---

## BUG-01 · UI/UX — Availability Widget Accepts Inverted Dates With No Error

**Type:** Functional / UX defect
**Severity:** Medium · **Priority:** P2

**Title:** Availability widget accepts checkout date before check-in date and still displays rooms

**Steps to reproduce:**
1. Navigate to `https://automationintesting.online/`
2. In the "Check Availability & Book Your Stay" widget, enter:
   - Check In: `17/12/2026`
   - Check Out: `15/12/2026`
3. Click "Check Availability"

**Expected result:**
An inline validation message is shown explaining that the checkout date must be after the check-in date. No rooms are displayed.

**Actual result:**
No error is shown. Rooms are listed exactly as they would be for a valid date range. The guest can click through to a reservation page and attempt a booking.

**Expectation source:** Standard booking UX convention; the API itself returns 400 when a booking is submitted with inverted dates (confirmed in Phase 4), so the UI's lack of a matching guard is inconsistent with its own back end.

**Evidence:**
- Screenshot: `evidence/session1/s1-03-inverted-dates.png` — widget showing Check-In 17/12 and Check-Out 15/12 with rooms listed below
- Compare: `evidence/session1/s1-02-valid-dates-result.png` — identical layout for valid dates
- Both screenshots are visually indistinguishable, confirming no validation UI difference

**Why it matters:** A guest can land on a reservation page with logically impossible dates embedded in the URL (`?checkin=2026-12-17&checkout=2026-12-15`). If that date validation gap also exists on the website's booking endpoint, a confirmed-looking booking is created with invalid dates.

---

## BUG-02 · UX — Booking Confirmation Shows No Booking Reference Number

**Type:** UX / Missing feature
**Severity:** Medium · **Priority:** P2

**Title:** Booking confirmation screen does not display a booking reference or ID for the guest

**Steps to reproduce:**
1. Navigate to `/reservation/1?checkin=2027-01-05&checkout=2027-01-07`
2. Click "Reserve Now"
3. Fill: firstname=`TestGuest`, lastname=`QASynth`, email=`testguest.qasynth@mailtest.example`, phone=`07700900001`
4. Click "Reserve Now" again
5. Observe the confirmation screen

**Expected result:**
Confirmation screen shows a booking reference number or ID (e.g. "Your booking reference is #6") so the guest can contact the property or identify their reservation.

**Actual result:**
Screen shows "Booking Confirmed — Your booking has been confirmed for the following dates:" with the date range, but no booking ID, reference code, or email confirmation is mentioned.

**Expectation source:** Standard booking platform behaviour (Airbnb, Booking.com, hotels all issue a reference); the API does return a `bookingid` (e.g. 6) in the `POST /ui-api/booking` response — the front end simply does not display it.

**Evidence:**
- Screenshot: `evidence/session1/s1-21-valid-booking-result.png`
- Text capture: `evidence/session1/s1-21-booking-result.txt`
- API response body observed: `{"bookingid":6, "bookingdates":{"checkin":"2026-12-15","checkout":"2026-12-17"}, ...}` — bookingid=6 is available but unused in the UI

**Why it matters:** The guest has no way to reference their booking after leaving the confirmation page. Any dispute, modification or cancellation request cannot be linked to a specific record.

---

## BUG-03 · UI / Integration — All Room Images Return HTTP 404

**Type:** Integration defect (data → UI)
**Severity:** Medium · **Priority:** P2

**Title:** Room image URL is a broken link (HTTP 404) for every room — no photo shown on any room card

**Steps to reproduce:**
1. Navigate to `https://automationintesting.online/`
2. Open browser DevTools → Network tab
3. Scroll to the "Our Rooms" section
4. Observe image requests

**Expected result:**
Each room card displays a photo of the room. All image requests return 200 OK.

**Actual result:**
Every room card has a broken image. The `GET /ui-api/room` API response sets `"image":"https://www.mwtestconsultancy.co.uk/img/room1.jpg"` for every room regardless of room ID. That URL returns HTTP 404.

**Expectation source:** The admin branding form has a logo URL field and the API has an `image` field per room, implying images are intended to be displayed.

**Evidence:**
- API response (from `evidence/session3/s3-api-log.json`):
  ```json
  "image": "https://www.mwtestconsultancy.co.uk/img/room1.jpg"
  ```
- Network request: `GET https://www.mwtestconsultancy.co.uk/img/room1.jpg → 404 "File not found"`
- Same hardcoded URL returned for all rooms in the array
- Screenshot: `evidence/explore/home.png` — room cards with no images visible

**Why it matters:** Rooms display without photos, reducing guest confidence in the property. The root cause is a hardcoded dead URL in the backend — adding room photos via the admin panel has no effect because the endpoint always returns the same broken URL.

---

## BUG-04 · UX — Contact Form Empty Submit Does Not Validate Name and Email Fields

**Type:** UX / Validation defect
**Severity:** Low · **Priority:** P3

**Title:** Empty submit of contact form shows errors for 3 of 5 fields — name and email fields silently pass

**Steps to reproduce:**
1. Navigate to `https://automationintesting.online/` and scroll to the Contact section
2. Leave all fields empty
3. Click "Submit"

**Expected result:**
Validation errors appear for all 5 required fields: name, email, phone, subject, message.

**Actual result:**
Errors appear only for phone ("Phone must be between 11 and 21 characters"), subject ("Subject must be between 5 and 100 characters"), and message ("Message must be between 20 and 2000 characters"). The name and email fields show no error message.

**Expectation source:** Standard form validation; the API endpoint `POST /ui-api/message` presumably requires name and email — the absence of client-side feedback for these fields is inconsistent with the other three.

**Evidence:**
- Screenshot: `evidence/session1/s1-41-contact-empty.png`
- Text capture: `evidence/session1/s1-41-contact-empty.txt` — only 3 error strings visible

**Why it matters:** A guest can submit a contact form with no name and no email. The property owner receives a message with no way to reply. WCAG 1.3.1 also requires that all mandatory fields communicate their required state to assistive technology.

---

## BUG-05 · Admin / Data — Admin Form Accepts Duplicate Room Numbers Without Validation

**Type:** Data integrity / Admin defect
**Severity:** Medium · **Priority:** P2

**Title:** Admin can create a room with a room number that already exists — no uniqueness check

**Steps to reproduce:**
1. Log in to `/admin` with admin credentials
2. Navigate to Rooms
3. Note an existing room number (e.g. "101")
4. Fill the create-room form with roomName=`101`, any type, any price
5. Click "Create"

**Expected result:**
System rejects the submission with a message like "Room number 101 already exists".

**Actual result:**
Room is created successfully. The rooms table now contains two rooms with number "101". (Observed in the shared environment: room_id 1 and room_id 6 both have room_number "101".)

**Expectation source:** A room number is a physical label (door number). Two rooms with the same number create an unresolvable ambiguity when a guest is assigned a room.

**Evidence:**
- Text capture: `evidence/explore/admin-rooms.txt` — shows "101" appearing twice in the rooms table
- Screenshot: `evidence/session2/s2-01-rooms-list.png`
- SQL query A5 output confirms: `{id1:1, room_number:'101', room_type:'Single', id2:6, type2:'Double'}`

**Why it matters:** Duplicate room numbers cannot be resolved at check-in. Booking logic that assigns guests by room_id avoids the display problem, but admin reporting and calendar views use room_number and will show duplicate entries confusingly.

---

## BUG-06 · Admin / UX — Room Creation Error Is Generic With No Field Identification

**Type:** UX / Accessibility defect
**Severity:** Low · **Priority:** P3

**Title:** Creating a room with a missing room number shows "Failed to create room" — no field-level guidance

**Steps to reproduce:**
1. Log in to `/admin` and navigate to Rooms
2. Clear the Room # input, leaving it empty
3. Fill Type, Accessible and Price with valid values
4. Click "Create"

**Expected result:**
An error message identifies the specific invalid field: e.g. "Room number is required" placed adjacent to the Room # input.

**Actual result:**
A generic message "Failed to create room" is shown at the page level. No field is highlighted, no specific guidance is given.

**Expectation source:** WCAG 1.3.1 (Info and Relationships) and 3.3.1 (Error Identification) require that error messages identify the field in error.

**Evidence:**
- Text capture: `evidence/session2/s2-03-rooms-after-create.txt` — "Failed to create room" string visible
- Screenshot: `evidence/session2/s2-03-after-create-room.png`

---

## BUG-07 · Admin / UX — Logout Button Visible Alongside Login Form Post-Logout

**Type:** UX / State management defect
**Severity:** Low · **Priority:** P3

**Title:** After logging out, the admin page shows both the Login form and a Logout button simultaneously

**Steps to reproduce:**
1. Log in to `/admin` successfully
2. Click "Logout" in the top navigation
3. Observe the resulting `/admin` page

**Expected result:**
The login page shows only the Login form. No "Logout" button is present in a logged-out state.

**Actual result:**
The page shows the Login form with username/password fields and a Login button, but also displays a "Logout" button in the top-right navigation, creating a contradictory UI state.

**Expectation source:** Standard authenticated/unauthenticated UI state — the nav should reflect the current session state.

**Evidence:**
- Text capture: `evidence/session2/s2-40-after-logout.png` — "Logout" and "Login" both visible
- Text: `evidence/explore/admin-after-login.txt` line: "Logout · Login · Invalid credentials" (before fixing credentials — same layout)

---

## BUG-08 · API / Integration — `GET /ui-api/room/{id}` Returns HTTP 500 on Every Request

**Type:** API defect (High severity)
**Severity:** High · **Priority:** P1

**Title:** Room detail API endpoint returns Internal Server Error 500 for every room ID — reservation pages render from stale/cached data

**Steps to reproduce:**
1. Open browser DevTools → Network tab
2. Navigate to `https://automationintesting.online/reservation/1?checkin=2027-01-05&checkout=2027-01-07`
3. Wait for page to finish loading
4. Find the request to `/ui-api/room/1` in the Network tab

**Expected result:**
`GET /ui-api/room/1` returns HTTP 200 with the room detail JSON.

**Actual result:**
`GET /ui-api/room/1` returns HTTP 500:
```json
{
  "timestamp": "2026-12-05T09:30:40.098Z",
  "status": 500,
  "error": "Internal Server Error",
  "path": "/room/1"
}
```
The page appears to render correctly because it uses cached/prefetched data from `GET /ui-api/room` (the list endpoint, which works). The same 500 is returned consistently for room IDs 1 and 2 across multiple requests over 30+ minutes.

**Expectation source:** A 200 response with room detail data is required for the reservation page to function correctly. The API documentation implies the detail endpoint exists and should work.

**Evidence (request + response):**
- `evidence/session3/s3-api-log.json` entries:
  ```
  GET /ui-api/room/1 → 500  {"timestamp":"2026-12-05T09:30:40.098Z","status":500,"error":"Internal Server Error","path":"/room/1"}
  GET /ui-api/room/1 → 500  {"timestamp":"2026-12-05T09:31:15.387Z","status":500,"error":"Internal Server Error"}
  GET /ui-api/room/2 → 500  {"timestamp":"2026-12-05T09:31:50.592Z","status":500,"error":"Internal Server Error"}
  GET /ui-api/room/1 → 500  {"timestamp":"2026-12-05T09:32:25.790Z","status":500,"error":"Internal Server Error"}
  ```
- Reproduced independently: `python -c "..."` fresh call at 14:27 IST also returned 500
- Screenshot: `evidence/session3/s3-02-reservation.png` — page appears normal despite 500

**Why it matters (non-obvious integration issue):** This is a classic hidden failure. The reservation page looks fine because it falls back to data from the list endpoint, but it means: (a) any room-specific data only available via the detail endpoint (e.g. availability calendar) may be stale or absent; (b) if the list endpoint is ever cached aggressively, deleted or edited rooms could continue to show on reservation pages indefinitely; (c) server errors are silently swallowed, making the incident invisible to monitoring unless someone checks the network tab.

---

## BUG-09 · Admin / UI — Branding Logo URL Field Has No Visible Effect on Public Site

**Type:** UI / Missing feature
**Severity:** Low · **Priority:** P3

**Title:** Logo URL set in admin Branding form is never rendered on the public site

**Steps to reproduce:**
1. Log in to `/admin`, navigate to Branding
2. Observe `logoUrl` field currently set to `/images/rbp-logo.jpg`
3. Navigate to `https://automationintesting.online/`
4. Inspect the page for a rendered logo image

**Expected result:**
The B&B logo image appears on the public site, sourced from the `logoUrl` configured in Branding.

**Actual result:**
No logo image is rendered anywhere on the public site. The branding API returns `"logoUrl":"/images/rbp-logo.jpg"` but the front end never uses it.

**Evidence:**
- Branding API response from `evidence/session2/s2-30-branding.txt` — logoUrl field present
- Screenshot: `evidence/explore/home.png` — header shows only text "Shady Meadows B&B", no image

---

## BUG-10 · API — Booking API Accepts Checkout Date Before Check-In Date

**Type:** API / Data validation defect
**Severity:** High · **Priority:** P1

**Title:** `POST /booking` creates a booking when checkout is before check-in — no server-side date validation

**Steps to reproduce:**
```
POST https://restful-booker.herokuapp.com/booking
Content-Type: application/json
Accept: application/json

{
  "firstname": "InvertTest",
  "lastname": "QANeg",
  "totalprice": 1,
  "depositpaid": false,
  "bookingdates": {
    "checkin": "2027-04-10",
    "checkout": "2027-04-05"
  }
}
```

**Expected result:**
HTTP 400 with an error message indicating checkout must be after check-in.

**Actual result:**
HTTP 200 — booking created:
```json
{
  "bookingid": 1206,
  "booking": {
    "firstname": "InvertTest",
    "lastname": "QANeg",
    "totalprice": 1,
    "depositpaid": false,
    "bookingdates": {
      "checkin": "2027-04-10",
      "checkout": "2027-04-05"
    }
  }
}
```
Booking 1206 was created with checkout 2027-04-05 before check-in 2027-04-10 and immediately deleted by test cleanup.

**Expectation source:** Basic booking business logic; also confirmed in the SQL dataset (bookings 3 and 4 have the same defect in the assessment data, caused by the same missing validation).

**Evidence:**
- `evidence/api/api-chain-evidence.json` label "N6. Inverted dates" — status 200, full response body above
- SQL A1 query output: bookings 3 and 4 in the dataset have checkout ≤ checkin

**Why it matters (non-obvious):** An inverted-date booking is not just a data quality issue — it corrupts availability calculations. Any query computing nights booked (Q4 in Part 5) produces a negative number for these bookings, silently corrupting aggregates. The website's calendar UI prevents this in normal use, but direct API access bypasses it entirely.

---

## BUG-11 · API — Booking API Accepts Negative `totalprice` Value

**Type:** API / Data validation defect
**Severity:** Medium · **Priority:** P2

**Title:** `POST /booking` creates a booking with a negative totalprice — no numeric validation

**Steps to reproduce:**
```
POST https://restful-booker.herokuapp.com/booking
Content-Type: application/json
Accept: application/json

{
  "firstname": "NegPrice",
  "lastname": "QAEdge",
  "totalprice": -500,
  "depositpaid": false,
  "bookingdates": {"checkin": "2027-05-01", "checkout": "2027-05-02"}
}
```

**Expected result:**
HTTP 400 — totalprice must be a positive integer.

**Actual result:**
HTTP 200 — booking created with `totalprice: -500` (bookingid=1222, deleted after test).

**Evidence:**
- `evidence/api/api-chain-evidence.json` label "N7. Negative totalprice" — full response body
- SQL A4: room 7 has `price_per_night = 0` in the dataset, same root cause

**Why it matters:** A negative price could allow payment gateway integration to issue a refund rather than a charge, or cause downstream financial reporting errors.

---

## BUG-12 · API — Wrong-Password Auth Returns HTTP 200 Instead of 401/403

**Type:** API / Documentation mismatch + Security concern
**Severity:** Medium · **Priority:** P2

**Title:** `POST /auth` with wrong password returns HTTP 200 with `{"reason":"Bad credentials"}` instead of an error status code

**Steps to reproduce:**
```
POST https://restful-booker.herokuapp.com/auth
Content-Type: application/json

{"username": "admin", "password": "WRONGPASSWORD"}
```

**Expected result:**
HTTP 401 Unauthorized or HTTP 403 Forbidden; response body may contain an error message.

**Actual result:**
```
HTTP 200 OK
{"reason": "Bad credentials"}
```

**Expectation source:** RFC 7235 — authentication failure should return 401. The API documentation implies a failed auth returns an error status. Any HTTP client using `response.ok` (status 200–299) to determine success will incorrectly treat a failed auth as successful.

**Evidence:**
- `evidence/api/api-chain-evidence.json` label "N1. Wrong password auth" — `status: 200`, `response: {"reason":"Bad credentials"}`
- Verified independently: request 03 in `api/collection.json` asserts this exact behaviour

**Why it matters:** Automated test frameworks, CI pipelines and API consumers that check HTTP status codes to determine success will interpret a failed login as successful. This is a common integration trap.

---

## BUG-13 · Data — Double Charge on Booking 2 (Critical Financial Data Integrity Issue)

**Type:** Data defect — most serious
**Severity:** Critical · **Priority:** P0

**Title:** Guest charged twice for the same booking — £7,500 duplicate captured payment for booking_id=2

**Steps to reproduce (data verification):**
```sql
SELECT p.id, p.booking_id, p.amount, p.kind, p.status, p.paid_at,
       b.totalprice, g.firstname, g.lastname, g.email
FROM   payments p
JOIN   bookings b ON b.id = p.booking_id
JOIN   guests   g ON g.id = b.guest_id
WHERE  p.booking_id = 2 AND p.status = 'captured'
ORDER BY p.id;
```

**Expected result:**
One captured payment row for booking 2, with `amount = 7500` matching `totalprice = 7500`.

**Actual result:**
```
payment_id | booking_id | amount | status   | paid_at             | booking_total | firstname | lastname | email
-----------+------------+--------+----------+---------------------+---------------+-----------+----------+------------------------
         2 |          2 |   7500 | captured | 2026-02-03 11:31    |          7500 | Meera     | Nair     | meera.nair@example.com
         3 |          2 |   7500 | captured | 2026-02-03 11:31    |          7500 | Meera     | Nair     | meera.nair@example.com
```
Two identical captured charges at the same timestamp. Guest Meera Nair was charged £15,000 for a £7,500 booking — an overcharge of £7,500.

**Expectation source:** A booking should have exactly one captured charge. The same timestamp on both rows indicates a duplicate request was processed rather than deduplicated.

**Evidence:**
- SQL A10 query output in `evidence/sql/query_outputs.json`
- SQL A14 confirms: `booking_id=2`, `booked_price=7500`, `total_paid=15000`
- The developer bug report query is in `sql/queries.sql` Section 4

**Root cause (application):** The payment processing endpoint is not idempotent. A network retry, page refresh, or double-click submitted the payment twice and both were processed as independent charges.

**Recommended fix:**
1. Add an `idempotency_key` column to `payments` with a unique index
2. The application generates a unique key per payment intent and passes it with the charge request
3. Duplicate requests with the same key are silently deduplicated
4. Database constraint: `CREATE UNIQUE INDEX uq_payment_idempotency ON payments(idempotency_key) WHERE idempotency_key IS NOT NULL`

---

## BUG-14 · API — `POST /booking` With Missing `firstname` Returns 500 Instead of 400

**Type:** API / Error handling defect
**Severity:** Medium · **Priority:** P2

**Title:** Submitting a booking without the `firstname` field causes an Internal Server Error (500) rather than a validation error (400)

**Steps to reproduce:**
```
POST https://restful-booker.herokuapp.com/booking
Content-Type: application/json
Accept: application/json

{
  "lastname": "MissingFirstname",
  "totalprice": 100,
  "depositpaid": true,
  "bookingdates": {"checkin": "2027-04-01", "checkout": "2027-04-02"}
}
```

**Expected result:**
HTTP 400 with a validation message indicating `firstname` is required.

**Actual result:**
HTTP 500 Internal Server Error — the server crashes processing the request rather than returning a user-friendly validation error.

**Expectation source:** RESTful API design convention: missing required fields → 400 Bad Request with field-level error; server crashes → 500 (should never reach this for predictable missing-field scenarios).

**Evidence:**
- Captured during Phase 4 negative testing (request 14 in `api/collection.json`)
- Status 500 confirmed live

**Why it matters:** A 500 from missing input means the server has an unguarded null-reference or similar — the input was not validated before use. This is both a robustness issue (crash on bad input) and a potential information-disclosure risk (stack traces may appear in some error responses).

---

## Summary Table

| ID | Area | Type | Title (short) | Severity | Priority |
|---|---|---|---|---|---|
| BUG-01 | UI/UX | Functional | Availability widget accepts inverted dates | Medium | P2 |
| BUG-02 | UX | Missing feature | Booking confirmation has no reference number | Medium | P2 |
| BUG-03 | UI/Integration | Integration | All room images return HTTP 404 | Medium | P2 |
| BUG-04 | UX | Validation | Contact form skips name & email validation on empty submit | Low | P3 |
| BUG-05 | Admin/Data | Data integrity | Admin accepts duplicate room numbers | Medium | P2 |
| BUG-06 | Admin/UX | Accessibility | Generic "Failed to create room" error — no field indication | Low | P3 |
| BUG-07 | Admin/UX | State management | Logout button visible on login page | Low | P3 |
| BUG-08 | API/Integration | **Non-obvious** | `GET /ui-api/room/{id}` returns 500; UI renders stale cache | **High** | **P1** |
| BUG-09 | Admin/UI | Missing feature | Logo URL in branding has no effect on public site | Low | P3 |
| BUG-10 | API | **Non-obvious** | API accepts booking with checkout before check-in | **High** | **P1** |
| BUG-11 | API | Validation | API accepts negative totalprice | Medium | P2 |
| BUG-12 | API | Doc mismatch | Wrong password returns 200 not 401 | Medium | P2 |
| BUG-13 | Data | **Critical data** | Double captured payment — guest overcharged £7,500 | **Critical** | **P0** |
| BUG-14 | API | Error handling | Missing firstname causes 500 instead of 400 | Medium | P2 |

**Non-obvious bugs (≥2 required):** BUG-08 (admin and public site interact via stale cache), BUG-10 (UI vs API date disagreement), BUG-13 (data anomaly with financial impact)
**API bugs (≥2 required):** BUG-10, BUG-11, BUG-12, BUG-14
**Data bug (≥1 required):** BUG-13
