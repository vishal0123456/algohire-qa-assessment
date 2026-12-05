# Part 2 — Exploratory Testing

**Environment:** Windows 11 · Chromium 159.0.8154.6 (Playwright headless) · 1440×900 ·
`https://automationintesting.online` · 2026-12-05 IST

---

## Session 1 — Guest Booking Flow

**Charter:** Explore the guest journey from checking availability through completing a
booking and submitting a contact message. Focus on input validation, edge-case date
handling, and what the confirmation state communicates to the user.

**Heuristic:** SFDIPOT — primarily **Function** (does the booking work?), **Data**
(boundary values on inputs, date ordering), and **Interfaces** (what does the UI
communicate vs what the API actually does?).

**Duration:** ~50 minutes (automated Playwright capture of 5 scripts).

### What I tried and saw

| Step | Input / Action | Observed |
|---|---|---|
| Availability widget — valid future dates | Check-In 15/12/2026, Check-Out 17/12/2026 | Rooms listed correctly: `/reservation/1`, `/reservation/2`, `/reservation/3` offered |
| Availability widget — **inverted dates** | Check-In 17/12/2026, Check-Out 15/12/2026 | ⚠ No error shown; rooms still listed — UI accepts logically impossible range |
| Availability widget — **past dates** | 15/12/2025 – 17/12/2025 | Rooms listed with no warning that dates are in the past |
| Availability widget — **same-day** | 20/12/2026 – 20/12/2026 | Rooms listed, no error (zero-night stay offered) |
| Availability widget — **empty** | No dates entered, click Check Availability | Rooms listed with no error |
| Reservation page load | `/reservation/1?checkin=2026-12-15&checkout=2026-12-17` | Loads correctly: room details, calendar, price summary (£100×2 + £25 cleaning + £15 service = £240) |
| Calendar — unavailable days | Days 12–13 and 15, 19, 26 marked Unavailable | Calendar shows existing bookings correctly |
| Reserve Now button | Click before filling form | Form slides in (firstname, lastname, email, phone); no date fields — dates come from URL |
| **Valid booking** | TestGuest QASynth, synthetic email, synthetic phone | ✅ `POST /ui-api/booking → 201` · "Booking Confirmed" screen shown · bookingid=6 returned |
| **Empty submit** | All 4 fields blank, click Reserve Now | ✅ Validation errors shown: "must not be empty", "size must be between 11 and 21" (phone), "size must be between 3 and 18/30" (names) |
| **Invalid email** | "not-an-email" in email field | ✅ "must be a well-formed email address" error shown |
| **Short phone (3 digits)** | "123" in phone field | ⚠ `POST /ui-api/booking → 400` — API rejected it, but **the UI showed "size must be between 11 and 21"** only after a second session retry (evidence: `s1-31-shortphone.txt`). First attempt (session1d) showed no error message at all — inconsistent rendering of server-side validation |
| **200-char name** | 200×"A" / 200×"B" | ⚠ `POST /ui-api/booking → 400` — API rejected · UI showed "size must be between 3 and 18" / "size must be between 3 and 30" — but only the validation text, no field-level highlighting |
| **Contact form — valid** | Synthetic name/email/phone/subject/message | ✅ `POST /ui-api/message → 200` · "Thanks for getting in touch ContactTest!" shown |
| **Contact form — empty** | All fields blank | ✅ Errors shown: message length 20–2000, phone 11–21, subject 5–100 — but **name and email fields show no error** (only 3 of 5 fields validated on empty submit) |
| **Contact form — bad email** | "notanemail" | ✅ "must be a well-formed email address" shown |

### What surprised me

1. **Inverted-date availability search shows rooms with no error.** The form accepts
   checkout before checkin and returns room options — a guest could click through to book.
   The API does validate the booking itself (400 on bad dates), but nothing stops the guest
   from reaching the booking form with invalid dates in the URL.

2. **Room image returns 404.** The API response for `GET /ui-api/room` returns
   `"image":"https://www.mwtestconsultancy.co.uk/img/room1.jpg"` for every room, and that
   URL returns HTTP 404. The rooms section on the landing page has no visible image — the
   broken image is silently suppressed by the browser but it is a real content defect.

3. **Confirmation screen lacks a booking reference number.** After a successful booking the
   screen says "Booking Confirmed · Your booking has been confirmed for the following
   dates" — but no booking ID, reference code, or email confirmation is mentioned. The
   guest has no way to refer to their booking after leaving the page.

4. **`/reservation/11?...` fails to load** ("This page couldn't load") even though room 11
   is linked directly from the live homepage. This was reproduced twice across separate
   Playwright sessions.

### Questions raised

- Is the availability widget's client-side date validation intentionally absent, or was it
  supposed to block inverted/past/same-day dates?
- Should the confirmation screen display a booking reference the guest can use?
- What is the intended image source for rooms — is the broken mwtestconsultancy.co.uk URL
  a placeholder that was never updated?

### Bugs raised

| ID | Summary | Severity |
|---|---|---|
| BUG-01 | Availability widget accepts inverted dates (checkout < checkin) with no error | Medium |
| BUG-02 | Confirmation screen shows no booking reference number | Medium |
| BUG-03 | Room image URL returns HTTP 404 for all rooms | Medium |
| BUG-04 | Contact form empty submit does not validate name and email fields | Low |

### Covered / skipped

- **Covered:** date boundary conditions on the availability widget; full booking happy path;
  5 validation edge cases on the booking form; 3 edge cases on the contact form; confirmation
  state; API calls vs UI state.
- **Consciously skipped:** payment flow (no payment step visible in this environment);
  booking cancellation from the guest side; mobile viewport; accessibility.

---

## Session 2 — Admin Area

**Charter:** Walk the entire admin area as the property owner. Test room creation
(including validation), inspect the messages inbox, check the report calendar, and verify
that branding changes persist. Watch for state management issues and anything the admin
can do that damages the public site.

**Heuristic:** SFDIPOT — **Structure** (what pages exist and how are they reached?),
**Operations** (create/edit/delete), **Data** (what values are accepted without
validation?), **Interfaces** (does logout properly protect the admin area?).

**Duration:** ~50 minutes (automated Playwright capture).

### What I tried and saw

| Step | Action | Observed |
|---|---|---|
| Login | admin / [password from env] | ✅ `POST /ui-api/auth/login → 200`, redirects to `/admin/rooms` |
| Rooms list | View current rooms | Shared environment contains rooms: 101 (Single, £100), 102 (Double, £150), 103 (Suite, £225), 105 (Single, £99), 101 again (Double, £150 — duplicate room number), 100 (Single, £100), "we" (Single, £12), and more. No uniqueness enforced |
| Create room | roomName=999, type=Single, accessible=false, price=120, features: WiFi+TV, click Create | ✅ `POST /ui-api/room → 201`, room 999 appears in list |
| Create room — empty room number | Clear roomName, click Create | ⚠ "Failed to create room" message appears — but no specific field-level guidance |
| Create room — price £0 / very high | Not tested in this session — noted for test cases |
| Messages | Navigate to `/admin/message` | 5 messages visible (name + subject only). No "mark read" button visible in list. No click handler found on rows with current selectors — message detail view not reached programmatically |
| Report calendar | December 2026 bookings shown: "Alexis Automation – Room 101", "Ana Gomez Perez Dominguez Lopezito – Room 101", "Bug Pantalla – Room 101", "ttt ttt – Room 103", "NOOKALA MOUNIKA" (name from shared environment) | Calendar displays booked dates. Next-month navigation works |
| Branding | Form shows current values: name, logo URL, description, lat/lng, contact details, address | Form is editable — tested read only, did not submit change (would affect shared environment) |
| Logout | Click Logout | Redirected to `/admin` login page |
| Unauthenticated access | Navigate to `/admin/rooms` after logout | ✅ Login page shown — protected correctly. However, the page title still says "Restful Booker Platform Demo" and the page shows Logout button alongside Login form |

### What surprised me

1. **Duplicate room numbers accepted with no uniqueness check.** The rooms table shows
   room "101" appearing twice (once Single, once Double) and "105" twice. The create-room
   form has no validation preventing a duplicate number. A guest booking room "101" through
   the API would not know which physical room they were assigned.

2. **Room named "we" with price £12 on the live shared environment.** This confirms the
   admin form accepts any free-text room number with no format validation and any integer
   price (including suspiciously low values). Both are likely pollution from other testers,
   but the platform does not stop them.

3. **"Failed to create room" is the only error message for an empty room number.** No
   specific field callout, no highlighting of which field is wrong. For a form with 6+
   fields, this is poor UX and breaks accessibility (WCAG 1.3.1 — error identification).

4. **Room image URL is hardcoded and broken.** The API response returns
   `https://www.mwtestconsultancy.co.uk/img/room1.jpg` for all rooms. This URL returns
   HTTP 404. The room image is therefore always broken — not a user-upload issue, it is a
   hardcoded dead URL in the backend.

5. **Logout button is displayed on the login page.** After logout and reload of
   `/admin/rooms`, the page shows both "Logout" (top right) and the Login form. Clicking
   Logout from the logged-out state does not cause an error but is confusing.

### Questions raised

- Is room-number uniqueness a business rule? If so, where should it be enforced?
- Should an admin be able to delete a room that has future bookings?
- What is the intended image-upload mechanism for room photos?

### Bugs raised

| ID | Summary | Severity |
|---|---|---|
| BUG-05 | Admin form accepts duplicate room numbers with no validation | Medium |
| BUG-06 | Room creation error message is generic ("Failed to create room") — no field indication | Low |
| BUG-07 | Logout button displayed on login page (post-logout state confusion) | Low |

### Covered / skipped

- **Covered:** login; room creation happy path; room number validation; messages list;
  report calendar; branding field values; logout; unauthenticated access attempt.
- **Consciously skipped:** editing an existing room; deleting a room; replying to messages;
  submitting a branding change; room image upload; pagination if any.

---

## Session 3 — Browser DevTools API Observation

**Charter:** Use the browser's network layer to watch every API call the site makes, then
compare what the API returns with what the UI renders. Look for fields the API exposes
that the UI does not show, 500 errors hidden behind a normal-looking UI, and any
discrepancy between the API's data and the screen content.

**Heuristic:** Consistency oracle (what the UI shows should match what the API returned),
State-based thinking (what state is the server in vs what state does the UI claim?).

**Duration:** ~50 minutes (automated Playwright with full response body capture).

### What I tried and saw

**A. Homepage room list (`GET /ui-api/room → 200`)**

API returned a `rooms` array. Each room has: `roomid`, `roomName`, `type`, `accessible`,
`roomPrice`, `description`, `features` (array), `image`. The UI shows room name, type,
price, features and description. It does **not** show `roomid` or `accessible` flag on the
public card. The `image` field is set to `https://www.mwtestconsultancy.co.uk/img/room1.jpg`
for every room — the same hardcoded URL regardless of room ID. All descriptions for rooms
created by shared-environment testers contain the placeholder text "Please enter a
description for this room".

**B. Reservation page (`GET /ui-api/room/1 → 500`)**

When the reservation page `/reservation/1` loads, it calls `GET /ui-api/room/1`. The
server returns:
```json
{"timestamp":"2026-12-05T09:30:40.098Z","status":500,"error":"Internal Server Error","path":"/room/1"}
```
Yet the UI renders a seemingly complete page with room name, price, features and calendar.
**The UI is rendering cached or fallback data while the backend is in a 500 error state.**
This was reproduced consistently across rooms 1 and 2 on multiple page loads.

**C. Comparison: `GET /ui-api/room` (list) works, `GET /ui-api/room/{id}` (detail) fails**

| Endpoint | Status | UI renders correctly? |
|---|---|---|
| `GET /ui-api/room` | 200 | ✅ Yes — room list on homepage |
| `GET /ui-api/room/1` | **500** | ⚠ Yes (from cache/fallback) — reservation page loads |
| `GET /ui-api/room/2` | **500** | ⚠ Yes (from cache/fallback) — reservation page loads |

This is the most significant integration finding: the room detail API is broken server-side,
but the reservation page does not surface this error to the user. If the backend is cold or
restarted, the reservation pages may render stale room data.

**D. Room image request (`GET https://www.mwtestconsultancy.co.uk/img/room1.jpg → 404`)**

Confirmed: the image URL is a dead link. The request is made in the browser and returns 404.
No alt text or fallback image is shown on the room cards — a broken image icon appears.

**E. Branding API (`GET /ui-api/branding → 200`)**

Branding API is called on every page load and returns the full branding object correctly.
The UI renders: B&B name, description, contact details, address. The API also returns
`latitude`, `longitude` and `directions` — these are used to position the map but are not
separately displayed as text. The `logoUrl` field (`/images/rbp-logo.jpg`) is never
visibly rendered on the public site (the site shows the B&B name as plain text, not the
logo image).

### What surprised me

1. **`GET /ui-api/room/{id}` returns HTTP 500 consistently, yet the reservation page renders
   normally.** This means the page is not dependent on a fresh API call for the room detail —
   it either uses data embedded at build time or prefetched. If the room is updated or deleted
   in admin, the reservation page may show stale data.

2. **The branding API is called 5 times in a single session** (once per page navigation in
   the same tab). This is redundant and could be a performance concern, though it has no
   functional impact.

3. **Logo URL is set in the branding API response but never rendered** on the public site.
   The admin branding form has a `logoUrl` field, suggesting it was intended to display a
   logo — but the UI does not render it. Admin effort to upload a logo has no visible effect.

### Questions raised

- Is the 500 on `GET /ui-api/room/{id}` a known issue, or was the endpoint recently broken?
- What is the actual data source for the reservation page if the room-detail API is 500?

### Bugs raised

| ID | Summary | Severity |
|---|---|---|
| BUG-08 | `GET /ui-api/room/{id}` returns HTTP 500 (Internal Server Error) on every request | High |
| BUG-09 | Logo URL set in branding API and admin form but never rendered on public site | Low |

---

## Summary of All Bugs from Exploratory Sessions

| ID | Area | Summary | Severity | Priority |
|---|---|---|---|---|
| BUG-01 | UI/UX | Availability widget accepts inverted dates (checkout before checkin) | Medium | P2 |
| BUG-02 | UX | Booking confirmation screen shows no booking reference or ID | Medium | P2 |
| BUG-03 | UI/Integration | Room image URL (`mwtestconsultancy.co.uk/img/room1.jpg`) returns HTTP 404 | Medium | P2 |
| BUG-04 | UX | Contact form empty submit does not show errors for name and email fields | Low | P3 |
| BUG-05 | Admin/Data | Admin accepts duplicate room numbers without validation | Medium | P2 |
| BUG-06 | Admin/UX | Room creation error message is generic ("Failed to create room") | Low | P3 |
| BUG-07 | Admin/UX | Logout button shown on login page post-logout | Low | P3 |
| BUG-08 | API/Integration | `GET /ui-api/room/{id}` returns HTTP 500 consistently | High | P1 |
| BUG-09 | Admin/UI | Branding logo URL field has no effect on public site | Low | P3 |

Evidence files: `evidence/session1/`, `evidence/session2/`, `evidence/session3/`
