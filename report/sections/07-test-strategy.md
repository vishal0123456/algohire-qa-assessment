# Part 7 — Test Strategy and Improvements

---

## 1. Test Pyramid

```
                    ┌─────────────────────────────┐
                    │   Manual Exploratory (10%)   │
                    │  Session-based, risk-driven  │
                    └────────────┬────────────────-┘
                 ┌───────────────┴──────────────────────┐
                 │       UI End-to-End (15%)             │
                 │  Playwright · P0/P1 paths only        │
                 └───────────────┬──────────────────────┘
          ┌────────────────────┬─┴──────────────────────────┐
          │      API Tests (35%)                             │
          │  Postman/Newman · all endpoints · full CRUD      │
          └────────────────────┬─────────────────────────────┘
   ┌─────────────────────────-─┴─────────────────────────────────────┐
   │                     Unit Tests (40%)                             │
   │  Pure functions: price calc, date validation, status transitions │
   └──────────────────────────────────────────────────────────────────┘
```

### Layer breakdown and reasoning

**Unit tests (40%)**
Target the smallest testable units in isolation: price calculation (nightly × nights + fees), date range validation (checkout > checkin), status transition rules (confirmed → cancelled), input sanitisation (email format, phone length). These are fast (milliseconds), deterministic, and catch the category of bugs found most in this assessment — BUG-10 (inverted dates), BUG-11 (negative price), BUG-14 (missing field crash) — all preventable at the unit layer with a single validation function and a parameterised test suite.

**API tests (35%)**
Cover every endpoint, method, auth combination, and significant edge case. Run via Postman + Newman in CI. This layer already found 5 of the 14 bugs in this assessment. Characteristics: no browser dependency, stable and fast (< 2 min for full suite), environment-independent. The chained lifecycle (Phase 4, requests 08–14) is the core regression suite for the booking flow. Priority: run on every commit.

**UI end-to-end (15%)**
Playwright tests targeting only P0/P1 paths: booking creation happy path (TC-12), admin login security (TC-29), validation error display (TC-06), contact form success (TC-08), price calculation display (TC-14), admin logout (TC-20). These are the 8 automation candidates from Phase 3. Kept small because UI tests are the most brittle (selector changes, shared environment state, timing); they add the most value at the boundary between the UI and the API — confirming the two agree. Run on every PR, not every commit.

**Manual exploratory (10%)**
Session-based, risk-driven, 45–60 minutes per session. Used to find non-obvious issues the other layers cannot: state machine edge cases (what happens when a booking is modified mid-session?), accessibility (requires real assistive technology), new feature orientation, and cross-session scenarios. This assessment's most valuable bugs (BUG-08, BUG-13) came from exploratory testing of the kind that no automated test would have been scripted to find in advance.

---

## 2. Smoke Suite

**Purpose:** Confirm the environment is up and the core transaction works. Run before every test cycle. Should complete in < 3 minutes.

| ID | Check | Layer | Pass criterion |
|---|---|---|---|
| S1 | `GET /ping` returns 201 | API | Status 201, response time < 3 s |
| S2 | Home page loads with rooms section | UI | Rooms section visible, no JS errors |
| S3 | `GET /ui-api/room` returns at least one room | API | Status 200, array length > 0 |
| S4 | `POST /auth` with valid credentials returns token | API | Status 200, token in body |
| S5 | `POST /booking` creates a booking (then deletes it) | API | Status 200, bookingid returned, DELETE 201 |
| S6 | Reservation page loads for a known room | UI | Page renders, Reserve Now button present |
| S7 | Admin login succeeds | UI | Redirect to /admin/rooms |
| S8 | Contact form submits successfully | UI | Success message displayed |

---

## 3. Regression Suite

**Purpose:** Confirm nothing that worked before has broken. Run on every pull request. Target < 15 minutes.

| Tier | Tests | Focus |
|---|---|---|
| Tier 1 — Core booking | TC-12, TC-14, TC-23, TC-29 (automation candidates) | Booking creation, price calc, phone validation, login security |
| Tier 2 — API CRUD | Postman chain requests 08–14 (7 steps) + negative cases N1–N5 | Full lifecycle, auth, edge cases |
| Tier 3 — Integration | TC-31 (booking appears in admin report), TC-32 (message in inbox) | UI ↔ API agreement |
| Tier 4 — Bug regression | One targeted test per fixed bug | Confirm each BUG-xx stays fixed |

Bug-regression tests added for: BUG-01 (inverted dates rejected), BUG-10 (API rejects inverted dates), BUG-11 (API rejects negative price), BUG-12 (wrong password returns 401 not 200), BUG-13 (no duplicate payment).

---

## 4. Release Checklist

Before any production deployment of restful-booker-platform:

**Functional**
- [ ] Smoke suite passes (all 8 checks green)
- [ ] Regression suite passes (Tier 1–3 all green)
- [ ] Manual exploratory session on any changed flow (minimum 30 minutes)
- [ ] Admin CRUD: create a room, verify it appears on public site, delete it
- [ ] Guest booking: complete a full booking end-to-end, verify in admin report
- [ ] Payment: confirm deposit-paid booking has exactly one captured payment

**Data integrity**
- [ ] No bookings with checkout ≤ checkin (`SELECT COUNT(*) FROM bookings WHERE checkout <= checkin` = 0)
- [ ] No duplicate captured charges (`SELECT booking_id, COUNT(*) FROM payments WHERE status='captured' GROUP BY booking_id HAVING COUNT(*) > 1` returns 0 rows)
- [ ] No orphan FK references in bookings, payments, messages

**API**
- [ ] `GET /ui-api/room/{id}` returns 200 (not 500) for all existing room IDs
- [ ] `POST /booking` with inverted dates returns 400
- [ ] `POST /auth` with wrong password returns 401 (not 200)
- [ ] All tokens removed from committed files (`git grep -i "token"` returns nothing sensitive)

**Security and access**
- [ ] Admin area inaccessible without valid session (direct URL returns login page)
- [ ] No credentials, tokens or real PII in repository (`git log --all -p | grep -E "password|token"`)
- [ ] HTTPS enforced on all endpoints

**Accessibility**
- [ ] axe-core scan on home page and reservation page returns zero critical (level A) violations
- [ ] Form error messages are programmatically associated with their inputs

**Non-functional**
- [ ] Home page Time-to-Interactive < 3 s on a standard connection
- [ ] Reservation page loads within 3 s

**Sign-off**
- [ ] QA engineer sign-off
- [ ] Product owner has reviewed changelog

---

## 5. Test Data and Flaky-Test Strategy

This environment has two properties that require specific handling: it **resets without warning**, and it is **shared with other testers**.

**Test data strategy**

- Every test creates its own data at the start and cleans it up at the end (create → assert → delete). No test assumes pre-existing data.
- Synthetic data only: names like `QATestGuest`, `AlgohireQA`, emails in `@mailtest.example` domain. Never real personal information.
- Use future dates far enough out (2027+) that they are unlikely to conflict with another tester's bookings in the shared environment.
- For SQL tests: run against an isolated local database copy (the SQLite shim used in this assessment) rather than the shared environment. This guarantees reproducibility.
- After each API test run, clean up every record created: the cleanup folder in the Postman collection (requests 25–28) handles this automatically.

**Flaky-test strategy**

| Cause | Mitigation |
|---|---|
| Shared environment pollution (another tester's data appears/disappears) | Tests own their data via dynamic creation; never filter by hardcoded IDs |
| Environment reset mid-run | Smoke suite as a gate: if S4 (auth) or S5 (create booking) fails, abort the full run and re-run from scratch |
| Timing: SPA not fully rendered | Use `wait_for_load_state("networkidle")` + explicit element-visible assertion before interacting (already in the Playwright scripts) |
| Rate limiting / transient 5xx | Retry strategy: 2 retries with 2 s back-off on 5xx responses in Newman; mark as flaky if it fails 3 runs in a row without other explanation |
| Selector drift (admin form field IDs change) | Use `data-testid` attributes where available; fall back to ID (`#username`) over brittle CSS paths; document locator choices in automation README |

---

## 6. Quality Measures to Track First

**Measure 1 — Booking transaction success rate (% of `POST /booking` requests that return 200)**

Why first: This is the core revenue event. A drop here — even from 99% to 97% — means lost bookings. It is easy to instrument (HTTP status codes from the API gateway log), it is real-time, and it covers both the API layer (BUG-14: 500 on missing field) and the data layer (BUG-10: inverted dates silently accepted).

Target: 100% of syntactically valid requests return 200; 100% of syntactically invalid requests return 400 (not 500).

**Measure 2 — P0/P1 test pass rate across the regression suite**

Why: Tracks whether fixed bugs stay fixed and whether new features break existing ones. A single P0 failure (login broken, booking broken) should block the release. Measured as a percentage of P0+P1 test cases green on each PR.

Target: 100% green on P0, ≥ 98% green on P1 to merge.

**Measure 3 — Mean time to detect data anomalies (MTTD for the SQL audit queries)**

Why: This assessment found 14 data anomalies, including a P0 double-charge (BUG-13) that would not have been visible to anyone not running the audit query. Scheduling the audit queries (A1, A8, A9, A10, A13) as a nightly cron job and alerting on any new rows converts a manual forensic exercise into a continuous monitor. MTTD measures how long a new anomaly exists before it is caught.

Target: MTTD < 24 hours for financial anomalies (A8, A10), < 72 hours for data integrity anomalies (A1, A2, A3, A9).

---

## 7. Five Prioritised Improvements

### Improvement 1 — Add server-side date validation to the booking API (Effort: Low / Value: High)

**Problem:** `POST /booking` accepts checkout ≤ checkin (BUG-10). This creates logically impossible booking records that corrupt availability calculations (Q4 in SQL), and was reproduced in both the API and the database dataset.

**Change:** Add a single validation step in the booking creation handler: `if checkout <= checkin: return 400 {"error": "checkout must be after checkin"}`. Mirror this in the database: `ALTER TABLE bookings ADD CONSTRAINT chk_dates CHECK (checkout > checkin)`.

**Effort vs value:** 1–2 hours of development + test; prevents a class of data corruption that takes hours of SQL forensics to detect. The highest ratio of any fix on this list.

---

### Improvement 2 — Make the payment endpoint idempotent to prevent double-charges (Effort: Medium / Value: Critical)

**Problem:** Booking 2 in the dataset was charged twice for £7,500 each — a £7,500 overcharge (BUG-13). The root cause is a non-idempotent payment processing endpoint that processes duplicate requests independently.

**Change:** (a) Generate a unique `idempotency_key` per payment intent in the client. (b) Pass the key to the payment processor as the idempotency key. (c) Add `idempotency_key TEXT UNIQUE` to the `payments` table. (d) Return the existing payment record for a duplicate key instead of creating a new charge. Add the nightly audit query A10 as a monitor alert.

**Effort vs value:** 2–3 days (key generation, storage, deduplication logic, migration). Value is preventing financial overcharges and their resulting refund costs, support burden, and regulatory risk.

---

### Improvement 3 — Fix `GET /ui-api/room/{id}` returning HTTP 500 (Effort: Low–Medium / Value: High)

**Problem:** The room detail endpoint returns 500 on every call (BUG-08). The reservation page appears functional only because it falls back to cached list data — a hidden failure that makes the system fragile.

**Change:** Investigate and fix the server-side exception in the room-detail handler. Add a health check that calls `GET /ui-api/room/{id}` for each known room and alerts on 5xx. Add this endpoint to the smoke suite (check S3 currently only tests the list endpoint).

**Effort vs value:** Debugging effort is unknown (depends on root cause), but the fix itself is likely small. The risk of leaving it unfixed is high: if the list endpoint's cache is invalidated, every reservation page breaks silently.

---

### Improvement 4 — Enforce unique room numbers and foreign key constraints at the database level (Effort: Low / Value: Medium)

**Problem:** The database accepts duplicate room numbers (BUG-05, SQL A5), orphan booking references (A2, A3), and orphan message references (A12). None of these are prevented by any constraint — they are caught only by manual audit queries.

**Change:** Apply four constraints in a single migration:
```sql
ALTER TABLE rooms     ADD CONSTRAINT uq_room_number UNIQUE (room_number);
ALTER TABLE bookings  ADD CONSTRAINT fk_room    FOREIGN KEY (room_id)   REFERENCES rooms(id);
ALTER TABLE bookings  ADD CONSTRAINT fk_guest   FOREIGN KEY (guest_id)  REFERENCES guests(id);
ALTER TABLE messages  ADD CONSTRAINT fk_msg_guest FOREIGN KEY (guest_id) REFERENCES guests(id);
ALTER TABLE payments  ADD CONSTRAINT fk_payment FOREIGN KEY (booking_id) REFERENCES bookings(id);
```
Run after cleaning the existing bad data.

**Effort vs value:** Half a day to write and test the migration + data cleanup script. Prevents entire categories of orphan-data bugs permanently.

---

### Improvement 5 — Surface booking reference number on the confirmation screen (Effort: Low / Value: Medium)

**Problem:** Guests receive no booking reference after completing a reservation (BUG-02). The API already returns `bookingid` in the response — the front end simply does not render it.

**Change:** Display the booking ID on the confirmation screen: "Your booking reference is #6. Please save this for your records." Optionally send a confirmation email. This is a one-line front-end change to read `bookingid` from the existing API response.

**Effort vs value:** < 1 hour to render the existing field. High value: eliminates guest uncertainty, reduces support enquiries, enables guests to reference their bookings in contact-form messages.
