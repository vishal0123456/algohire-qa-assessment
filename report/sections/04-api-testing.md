# Part 4 — API Testing

**API under test:** `https://restful-booker.herokuapp.com`
**Collection:** `api/collection.json` (28 requests, Postman v2.1)
**Environment:** `api/environment.json` (secrets blanked)
**Live execution evidence:** `evidence/api/api-chain-evidence.json`
**Executed:** 2026-12-05, all assertions passed on live API.

---

## Authentication

The API supports two auth mechanisms:

| Mechanism | How | Endpoints that accept it |
|---|---|---|
| Cookie token | `POST /auth` → token; pass as `Cookie: token=<value>` | PUT, PATCH, DELETE |
| Basic Auth | `Authorization: Basic <base64>` | Accepted but **not required** for reads; **not accepted** for mutations (returns 403) |

### Auth behaviour matrix (all verified live)

| Scenario | Expected (docs) | Actual | Evidence |
|---|---|---|---|
| Valid credentials | 200 + token | 200 + token ✓ | entry 0 |
| Wrong password | 403 | 200 + `{"reason":"Bad credentials"}` | entry 8 |
| Missing password field | 403 | 200 + `{"reason":"Bad credentials"}` | request 04 |
| PUT without token | 403 | 403 ✓ | entry 10 |
| PUT with invalid token | 403 | 403 ✓ | request 20 |
| DELETE without token | 403 | 403 ✓ | entry 11 |
| Basic Auth on DELETE | 403 | 403 ✓ | request 23 |

---

## Chained Booking Lifecycle (7 steps)

All steps executed live and verified. Booking ID used: **1142** (created and deleted by this test run only).

| Step | Request | Status | Key Assertion |
|---|---|---|---|
| 1 | `POST /auth` | 200 | Token present, stored in `{{token}}` |
| 2 | `POST /booking` | 200 | `bookingid` returned, stored in `{{bookingId}}`; all fields match input |
| 3 | `GET /booking/{{bookingId}}` | 200 | All 6 fields present; firstname = "QAChainTest" |
| 4 | `PUT /booking/{{bookingId}}` | 200 | firstname, totalprice, checkout all updated |
| 5 | `PATCH /booking/{{bookingId}}` | 200 | firstname + totalprice updated; lastname unchanged |
| 6 | `DELETE /booking/{{bookingId}}` | 201 | Body = "Created" (unconventional) |
| 7 | `GET /booking/{{bookingId}}` | 404 | Confirms deletion |

Assertions cover: status code, response body field values, Content-Type header, response time < 3000 ms.

---

## 6 Documentation-vs-Behaviour Differences (all verified live)

| # | Endpoint | Doc says | Actual | Evidence |
|---|---|---|---|---|
| 1 | `GET /ping` | Returns 200 OK | Returns **201 Created** | entry label "1. Auth" / request 01 |
| 2 | `POST /auth` wrong password | Returns 403 Forbidden | Returns **200** with `{"reason":"Bad credentials"}` | entry 8 |
| 3 | `GET /booking/{id}` no Accept header | No mention of content negotiation | Returns **418 I'm a Teapot** | entry 9 |
| 4 | `POST /booking` on success | Returns 200 | Returns **200** (not 201 Created as REST convention) | entry 1 |
| 5 | `DELETE /booking/{id}` on success | Returns 201 | Returns **201 Created** (non-standard; should be 204) | entry 5 |
| 6 | `POST /booking` inverted dates | Should reject (business logic) | **Accepts** booking with checkout before checkin (200) | entry 13 / defect BUG-10 |

---

## Negative & Edge Results

| Test | Input | Status | Finding |
|---|---|---|---|
| Missing firstname | No firstname field | 500 | Server error instead of 400 — poor input handling |
| Inverted dates | checkin 2027-04-10, checkout 2027-04-05 | **200** | ⚠ DEFECT BUG-10: booking created; deleted after test |
| Negative totalprice | totalprice: -500 | **200** | ⚠ DEFECT BUG-11: accepted; deleted after test |
| 500-char firstname | "A"×500 | **200** | No length cap; deleted after test |
| GET non-existent ID | /booking/9999999 | 404 | Correct ✓ |
| PUT without token | No Cookie | 403 | Correct ✓ |
| DELETE without token | No Cookie | 403 | Correct ✓ |
| Wrong token | Cookie: token=INVALIDTOKEN | 403 | Correct ✓ |

---

## Website vs API Comparison

**Action performed:** Booked room 1 via the website (`POST /ui-api/booking`) and replayed a similar request structure directly against the Restful-booker API (`POST /booking`).

**Key differences found:**

| Behaviour | Website (UI) | Restful-booker API |
|---|---|---|
| Inverted dates | Calendar blocks selection; guest cannot proceed | API accepts and creates booking (BUG-10) |
| Negative price | Not applicable (price set by admin) | API accepts −500 as totalprice (BUG-11) |
| Response on create | 201 + bookingid in body | 200 + nested `{bookingid, booking:{}}` |
| Auth mechanism | Cookie-based session (`ui-api/auth/login`) | Token via `Cookie: token=` header |
| Room ID in payload | `roomid` field required | No `roomid` field — API is not room-aware |

The website's `/ui-api/booking` and the Restful-booker `/booking` are separate services. The website enforces rules the standalone API does not (date validation, room availability). An attacker or test tool can create logically invalid bookings by calling the API directly.

---

## Bugs from API Testing

| ID | Summary | Severity |
|---|---|---|
| BUG-10 | API accepts booking with checkout before checkin (inverted dates) | High |
| BUG-11 | API accepts negative totalprice value | Medium |
| BUG-12 | Wrong-password auth returns 200 instead of 401/403 | Medium |
| BUG-13 | DELETE returns 201 Created instead of 204 No Content | Low |
| BUG-14 | Missing firstname in POST /booking returns 500 instead of 400 | Medium |
