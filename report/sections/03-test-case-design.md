# Part 3 — Test Case Design

Full spreadsheet: `test-cases/test-cases.xlsx` and `test-cases/test-cases.csv`

## Layer distribution (35 test cases)

| Layer | Count | Required |
|---|---|---|
| UI | 5 | 5 |
| UX | 5 | 5 |
| Functional | 12 | 12 |
| Negative / Edge | 7 | 7 |
| Integration | 3 | 3 |
| Non-functional | 3 | 3 |
| **Total** | **35** | **35** |

## Priority distribution

| Priority | Count | Cases |
|---|---|---|
| P0 | 2 | TC-12 (booking creation), TC-29 (wrong-password blocks admin) |
| P1 | 10 | TC-04, TC-06, TC-08, TC-11, TC-13, TC-14, TC-15, TC-16, TC-17, TC-20 |
| P2 | 17 | TC-02, TC-03, TC-05, TC-07, TC-09, TC-18, TC-19, TC-21, TC-22, TC-24–28, TC-31–32, TC-33–34 |
| P3 | 6 | TC-10, TC-30, TC-35 and 3 others |

## 8 Automation candidates

| ID | Title | Reason |
|---|---|---|
| TC-04 | Reservation page renders room details, calendar and price summary | Core guest entry point; completely deterministic (room+dates in URL); regression-critical |
| TC-06 | Booking form shows field-level validation errors inline on empty submit | All 4 field errors in one test; runs in <5 s; catches regressions to validation logic |
| TC-08 | Contact form success message after valid submission | Happy-path UX gate; synthetic data, deterministic outcome |
| TC-12 | Successful booking creates confirmed record (API POST 201) | P0 — the most critical functional test; directly exercises the booking transaction |
| TC-14 | Price summary calculates correctly (nightly × nights + fees = total) | Deterministic arithmetic; a regression here directly harms guest trust |
| TC-20 | Admin logout invalidates session | Security gate; fast; must pass on every build |
| TC-23 | Phone with 3 digits (below min 11) shows validation error | Exact boundary value; automated boundary tests catch off-by-one regressions |
| TC-29 | Admin login with wrong password shows 'Invalid credentials' | P0 security gate; login protection must be verified on every deploy |

Selection criteria applied: deterministic outcome (no shared-state dependency), fast execution (<10 s each), direct coverage of a business-critical path or security boundary, and stable locators available from exploration.

## Design rationale

**Boundaries chosen from API validation messages observed in testing:**
- Phone: 11–21 chars (TC-23 tests min-1=3; TC-24 tests max+1=22)
- Firstname: 3–18 chars (TC-25 tests max overflow=200)
- Lastname: 3–30 chars (covered in TC-25)
- Contact message: 20–2000 chars (TC-28 tests min-1=2)
- Contact subject: 5–100 chars (covered in TC-28 scenario)

**Bug-documenting tests** (marked explicitly in Expected Result):
TC-07 (BUG-02 — no booking reference), TC-09 (BUG-01 — inverted dates), TC-10 (BUG-06 — generic error), TC-19 (BUG-01 variant — past dates), TC-27 (zero-night stay).
These are written against the *correct* expected behaviour, not the current broken one, so they will fail until fixed — which is the point.

**Integration tests (TC-30 to TC-32)** are marked manual because they create shared-environment state (a new room, a new booking) that is difficult to roll back, and the shared environment's other testers could interfere with the data between steps.
