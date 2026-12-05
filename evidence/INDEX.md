# Evidence Index

Each file is named to match a bug ID or test session. All screenshots are PNG; all API captures are JSON.

## Session 1 — Guest Booking Flow

| File | Description | Bug IDs |
|---|---|---|
| `session1/s1-01-landing.png` | Home page landing screenshot | — |
| `session1/s1-02-valid-dates-result.png` | Availability widget — valid dates, rooms listed | BUG-01 (baseline) |
| `session1/s1-03-inverted-dates.png` | Availability widget — checkout before checkin, no error shown | **BUG-01** |
| `session1/s1-04-past-dates.png` | Availability widget — past dates, no error | BUG-01 variant |
| `session1/s1-05-same-day.png` | Availability widget — same check-in/out, no error | BUG-01 variant |
| `session1/s1-06-empty-dates.png` | Availability widget — empty dates, no error | — |
| `session1/s1-10-reservation-load.png` | Reservation page loaded for room 1 | — |
| `session1/s1-10-reservation.txt` | Full text of reservation page | — |
| `session1/s1-20-valid-booking-filled.png` | Booking form filled with valid synthetic data | — |
| `session1/s1-21-valid-booking-result.png` | Booking confirmation screen — no reference shown | **BUG-02** |
| `session1/s1-21-booking-result.txt` | Confirmation page text — bookingid present in API, not shown in UI | **BUG-02** |
| `session1/s1-22-empty-submit.png` | Booking form — empty submit, errors shown for 4 fields | TC-06 evidence |
| `session1/s1-23-bad-email.png` | Booking form — bad email validation error | — |
| `session1/s1-24-short-phone.png` | Booking form — 3-digit phone, response state | **BUG (TC-23)** |
| `session1/s1-25-long-name.png` | Booking form — 200-char name, response state | — |
| `session1/s1-30-confirmation.png` | Full confirmation screen for second valid booking | **BUG-02** |
| `session1/s1-30-confirmation.txt` | Confirmation text | **BUG-02** |
| `session1/s1-31-shortphone-response.png` | Short phone validation error shown | TC-23 |
| `session1/s1-31-shortphone.txt` | Short phone response text | TC-23 |
| `session1/s1-32-longname-response.png` | Long name validation error shown | TC-25 |
| `session1/s1-40-contact-before-submit.png` | Contact form filled before submit | — |
| `session1/s1-40-contact-submit.png` | Contact form success message | TC-08 |
| `session1/s1-40-contact.txt` | "Thanks for getting in touch" text | TC-08 |
| `session1/s1-41-contact-empty.png` | Contact form empty submit — 3 errors, name+email missing | **BUG-04** |
| `session1/s1-41-contact-empty.txt` | Contact form empty error text | **BUG-04** |
| `session1/s1-42-contact-bademail.png` | Contact form bad email — error shown | — |
| `session1/s1b-network.json` | Network log — availability widget API calls | — |
| `session1/s1d-network.json` | Network log — booking form submissions | BUG-01, TC-12 |
| `session1/s1e-network.json` | Network log — contact form submissions | BUG-04 |

## Session 2 — Admin Area

| File | Description | Bug IDs |
|---|---|---|
| `session2/s2-01-rooms-list.png` | Admin rooms list — duplicate room numbers visible | **BUG-05** |
| `session2/s2-02-create-room-form.png` | Room creation form | — |
| `session2/s2-03-after-create-room.png` | After creating room 999 | — |
| `session2/s2-03-rooms-after-create.txt` | "Failed to create room" text | **BUG-06** |
| `session2/s2-04-no-roomnum.png` | Empty room number validation — generic error | **BUG-06** |
| `session2/s2-10-messages-list.png` | Admin messages inbox | — |
| `session2/s2-11-message-open.png` | Message detail opened | — |
| `session2/s2-20-report.png` | Admin report calendar December 2026 | — |
| `session2/s2-30-branding.png` | Admin branding form with logoUrl field | **BUG-09** |
| `session2/s2-30-branding.txt` | Branding field values | **BUG-09** |
| `session2/s2-40-after-logout.png` | Post-logout page — Logout + Login both visible | **BUG-07** |
| `session2/s2-41-unauth-access.png` | Direct /admin/rooms after logout — login page shown (correct) | TC-20 |

## Session 3 — DevTools API Observation

| File | Description | Bug IDs |
|---|---|---|
| `session3/s3-01-homepage.png` | Homepage with rooms loaded via API | **BUG-03** |
| `session3/s3-02-reservation.png` | Reservation page — appears normal despite 500 | **BUG-08** |
| `session3/s3-05-room2-reservation.png` | Room 2 reservation page | **BUG-08** |
| `session3/s3-api-log.json` | Full API log with response bodies | **BUG-03, BUG-08** |

Key entries from `s3-api-log.json`:
- `GET /ui-api/room → 200` with `"image":"https://www.mwtestconsultancy.co.uk/img/room1.jpg"` (broken URL) → **BUG-03**
- `GET https://www.mwtestconsultancy.co.uk/img/room1.jpg → 404` → **BUG-03**
- `GET /ui-api/room/1 → 500 {"error":"Internal Server Error"}` → **BUG-08**
- `GET /ui-api/room/2 → 500 {"error":"Internal Server Error"}` → **BUG-08**

## API Testing

| File | Description | Bug IDs |
|---|---|---|
| `api/api-chain-evidence.json` | All 18 live API requests+responses, tokens redacted | BUG-10, BUG-11, BUG-12, BUG-13, BUG-14 |

Key entries:
- Label "N6. Inverted dates" → `POST /booking → 200` with checkout before checkin → **BUG-10**
- Label "N7. Negative totalprice" → `POST /booking → 200` with totalprice=-500 → **BUG-11**
- Label "N1. Wrong password auth" → `POST /auth → 200` `{"reason":"Bad credentials"}` → **BUG-12**
- Label "6. Delete booking" → `DELETE /booking → 201` (not 204) → BUG-13 (doc mismatch)

## SQL Verification

| File | Description | Bug IDs |
|---|---|---|
| `sql/query_outputs.json` | All 18 query results as JSON | BUG-13, all anomalies |

Key entries:
- `A10`: two payments for booking_id=2, both captured at same timestamp → **BUG-13**
- `A8`: payment amount 25000 > totalprice 21000 → financial overcharge
- `A1`: bookings 3,4 with checkout ≤ checkin → **BUG-10** data manifestation
- `A9`: payment referencing booking_id=15 (non-existent) → orphaned charge
