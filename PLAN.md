# Implementation Plan — Algohire QA Engineer Take-home Assessment

Source of truth: `requirements/assessment.md` (extracted from the official PDF).

## Environment to be recorded (per PDF rules)
- Browser + version, OS, device, date/time for every reported finding.
- Website: automationintesting.online (Parts 1, 2, 3, 6, 7) — fallback: run restful-booker-platform locally.
- API: restful-booker.herokuapp.com (docs at /apidoc/index.html) (Parts 4, 6).
- SQL: dbfiddle.uk, PostgreSQL (Parts 5, 6) — also verified locally where possible.

## Phases

### Phase 1 — Product understanding (Part 1)
- Browse the website as guest and admin, map personas (guest, owner/admin, third type TBD from exploration).
- Write product brief, core flow descriptions, top-5 ranked business risks, assumptions, PO questions.
- Output: `report/sections/01-product-understanding.md` (folded into report.pdf later).

### Phase 2 — Exploratory testing (Part 2)
- Session 1 (50 min): guest booking flow (browse → book → contact).
- Session 2 (50 min): admin area (rooms, bookings, messages, branding).
- Session 3 (50 min): DevTools API observation — compare UI display vs API responses.
- Each session: charter, notes, bugs raised, coverage/skips, heuristic named (SFDIPOT, tours, boundaries, state-based).
- Output: `report/sections/02-exploratory-sessions.md` + evidence screenshots in `evidence/`.

### Phase 3 — Test case design (Part 3)
- 35 test cases, layer split exactly: UI 5, UX 5, Functional 12, Negative/edge 7, Integration 3, Non-functional 3.
- Columns: ID, area, title, preconditions, steps, test data, expected result, priority (P0–P3), type (positive/negative/edge), layer, automate-first flag + reason.
- Output: `test-cases/test-cases.csv` (and .xlsx).

### Phase 4 — API testing (Part 4)
- Postman v2.1 collection, ≥20 requests: CRUD, auth, negative, permissions, edge.
- Chained flow of ≥6 requests using token + bookingid variables: token → create → read → update → partial update → delete → confirm gone. Assertions on status, body, headers, response time.
- Auth behaviour investigation (missing/wrong credentials, wrong endpoints).
- ≥3 doc-vs-behaviour differences with evidence.
- Website-vs-API comparison (replay browser request in Postman).
- Export with tokens removed; environment file with blank secrets.
- Output: `api/collection.json`, `api/environment.json`, notes in report.

### Phase 5 — SQL data verification (Part 5)
- Reproduce the dataset exactly; run on PostgreSQL (dbfiddle + local).
- Implement 4 required queries (rooms + confirmed bookings count/value with 0s; guests with >1 booking via GROUP BY/HAVING; rooms free 2026-03-12 to 14; nights booked per room in March 2026).
- Data audit: anomalies (orphan bookings/payments/messages, checkout ≤ checkin, invalid emails, duplicate guest, NULL/0 price, duplicate room numbers, payment amount > totalprice, status case inconsistency).
- For each: query, output, plausible application bug, preventive constraint.
- 2 problems tested against the real API (request/response as evidence).
- Worst data problem as a developer bug report.
- Output: `sql/queries.sql` + `sql/README.md` with outputs.

### Phase 6 — Bug reports (Part 6)
- ≥8 verified issues: ≥2 API, ≥1 data, ≥2 non-obvious (state changes, admin↔public site, UI vs API disagreement).
- Full format: title, environment, steps, actual vs expected + expectation source, severity/priority with reason, evidence.
- Output: `report/sections/06-bug-reports.md` + `evidence/` files named to match bug IDs.

### Phase 7 — Test strategy (Part 7)
- Test pyramid (unit / API / UI-e2e / manual-exploratory split with reasons).
- Smoke suite, regression suite, release checklist.
- Test data + flaky-test handling in shared, resetting environment.
- 3 quality measures to track first.
- 5 prioritised improvements (problem, change, effort vs value).
- Output: `report/sections/07-test-strategy.md`.

### Phase 8 — Bonus automation
- 3 test cases automated with Python + Pytest + Playwright against the website.
- Credentials from environment variables; stable locators; meaningful assertions.
- Output: `automation/` with README.

### Phase 9 — Documentation & submission
- Assemble `report/report.pdf` (Parts 1, 2, 4 findings, 6, 7).
- Root `README.md`: index, scope, environment, video link, ≤5-line AI-tools note.
- Evidence index.
- Walkthrough video script (≤3 min: run chained flow live, reproduce top bug).
- Final cross-check: no tokens/passwords/real PII; links verified in private window.

## Standing rules
- Synthetic data only; low request volume; only touch records we create.
- Never fabricate results — anything not executed is marked "Not Run".
- Check in with the user at the end of every phase.
