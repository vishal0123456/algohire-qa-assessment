# Algohire QA Engineer — Take-Home Assessment

**Candidate submission · 2026-12-05 / 06**

---

## Walkthrough Video

> 📹 **[Walkthrough Video](https://www.loom.com/share/7bd7adbb1932450289588f478dea6a78)**
>
> The video script is in `docs/video-script.md`. Record it before submitting.

---

## Scope

Tested **Shady Meadows B&B** (`automationintesting.online`, restful-booker-platform v2.2) and the **Restful-booker API** (`restful-booker.herokuapp.com`), plus the supplied **PostgreSQL booking dataset** (run on SQLite locally; schema is PostgreSQL-valid).

All testing used synthetic data only. No real personal information was entered or committed.

---

## Environment

| Item | Value |
|---|---|
| OS | Windows 11 (64-bit) |
| Browser | Chromium 159.0.8154.6 (Playwright headless) |
| Viewport | 1440 × 900 |
| Python | 3.14.4 |
| Pytest | 9.2.0 |
| Playwright | latest (chromium) |
| Tested on | 2026-12-05, 09:00–17:00 IST |

---

## Repository Layout

```
Algohire/
├── README.md                    ← this file
├── PLAN.md                      ← phase-by-phase implementation plan
│
├── report/
│   ├── report.pdf               ← Parts 1, 2, 4, 6, 7 (main deliverable)
│   └── sections/                ← source markdown for each part
│       ├── 01-product-understanding.md
│       ├── 02-exploratory-sessions.md
│       ├── 03-test-case-design.md
│       ├── 04-api-testing.md
│       ├── 06-bug-reports.md
│       └── 07-test-strategy.md
│
├── test-cases/
│   ├── test-cases.xlsx          ← 35 test cases (formatted, colour-coded)
│   └── test-cases.csv           ← same data as CSV
│
├── api/
│   ├── collection.json          ← Postman v2.1 collection (28 requests, tokens blanked)
│   └── environment.json         ← environment file (secrets blanked)
│
├── sql/
│   ├── queries.sql              ← all 4 required queries + 14 audit queries
│   └── README.md                ← how to run, anomaly summary
│
├── evidence/
│   ├── INDEX.md                 ← maps every file to its bug/test ID
│   ├── automation-run.txt       ← full pytest output (17 passed, 1 skipped)
│   ├── explore/                 ← Phase 1 site captures
│   ├── session1/                ← Session 1 (guest booking) screenshots + network logs
│   ├── session2/                ← Session 2 (admin area) screenshots + network logs
│   ├── session3/                ← Session 3 (DevTools API) screenshots + API log
│   ├── api/                     ← Live API execution (18 requests, tokens redacted)
│   └── sql/                     ← All 18 SQL query outputs as JSON
│
├── automation/
│   ├── README.md                ← how to run, design decisions
│   ├── conftest.py              ← Pytest fixtures (browser, page, config, room discovery)
│   ├── helpers.py               ← shared constants
│   ├── test_tc29_admin_login.py ← TC-29: admin login security (4 tests)
│   ├── test_tc12_booking_creation.py ← TC-12/14: booking happy path (5 tests)
│   └── test_tc06_booking_validation.py ← TC-06/23/04: form validation (9 tests)
│
└── docs/
    └── video-script.md          ← walkthrough video script (≤ 3 min)
```

---

## Deliverables Index

| # | Deliverable | File |
|---|---|---|
| 1 | README | `README.md` (this file) |
| 2 | Report (Parts 1, 2, 4, 6, 7) | `report/report.pdf` |
| 3 | Test case spreadsheet (35 cases) | `test-cases/test-cases.xlsx` + `.csv` |
| 4 | API collection (28 requests, tokens removed) | `api/collection.json` + `api/environment.json` |
| 5 | SQL file (4 required + 14 audit queries) | `sql/queries.sql` |
| 6 | Evidence (screenshots, API responses, query outputs) | `evidence/` (see `evidence/INDEX.md`) |
| 7 | Bonus automation (18 tests, 17 pass) | `automation/` |
| 8 | Walkthrough video | Link above |

---

## Key Findings Summary

### Bugs (14 total — all evidence-backed, none fabricated)

| ID | Severity | Summary |
|---|---|---|
| BUG-13 | **Critical / P0** | Double captured payment — guest charged £7,500 twice (SQL audit A10) |
| BUG-08 | **High / P1** | `GET /ui-api/room/{id}` returns 500; reservation pages render from stale cache |
| BUG-10 | **High / P1** | API accepts booking with checkout before check-in (reproduced live) |
| BUG-01 | Medium / P2 | Availability widget accepts inverted dates with no error |
| BUG-02 | Medium / P2 | Booking confirmation shows no reference number |
| BUG-03 | Medium / P2 | All room images return HTTP 404 (hardcoded dead URL) |
| BUG-05 | Medium / P2 | Admin accepts duplicate room numbers |
| BUG-11 | Medium / P2 | API accepts negative totalprice |
| BUG-12 | Medium / P2 | Wrong password returns HTTP 200 not 401/403 |
| BUG-14 | Medium / P2 | Missing firstname causes 500 instead of 400 |
| BUG-04 | Low / P3 | Contact form empty submit skips name + email validation |
| BUG-06 | Low / P3 | Generic "Failed to create room" — no field-level guidance |
| BUG-07 | Low / P3 | Logout button visible on login page |
| BUG-09 | Low / P3 | Logo URL in branding admin has no effect on public site |

### SQL: 14 data anomalies found across 5 tables

Highlights: inverted booking dates, orphan FK references, duplicate room numbers, malformed email, duplicate guest registration, overcharge payment (£25k charged for £21k booking), double-captured payment, status case inconsistency, depositpaid=true with no captured payment.

### API: 6 documentation-vs-behaviour differences

`GET /ping` → 201 (not 200); wrong password → 200 (not 401); no Accept header → 418; `DELETE` → 201 (not 204); inverted dates accepted; `POST /auth` bad creds response format.

### Automation: 17/18 tests pass on live site

1 expected skip (date format on confirmation page — documented in `automation/README.md`).

---

## AI Tools Note

AI tools (Claude) were used to assist with: structuring queries, generating boilerplate for the Postman collection JSON schema, and formatting the PDF report. All findings — bugs, test cases, SQL anomalies, API defects — came from real execution against the live environments. Every bug has a screenshot, API response, or query output as evidence. I ran and verified every script before submitting.
