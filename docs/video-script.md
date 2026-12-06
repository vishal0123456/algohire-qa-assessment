# Walkthrough Video Script — Full Word-for-Word Guide

**Target duration:** 2 min 30 sec – 3 min 00 sec
**Two parts:** (1) Chained API flow in Postman, (2) BUG-08 in browser DevTools

---

## SETUP BEFORE RECORDING

1. Open Postman desktop app
2. Import `api/collection.json`
3. Import `api/environment.json`
4. Set `adminPass` = `password123` in environment Current Value (not Initial Value)
5. Open Chrome at: `https://automationintesting.online/reservation/1?checkin=2027-01-05&checkout=2027-01-07`
6. Press Win+G to prepare screen recorder

---

## PART 1 — CHAINED API FLOW (~90 seconds)

**[Show Postman, collection visible in sidebar]**

INTRO:
"Hi, I'm submitting my QA engineer assessment for Algohire.
I'll run my chained API flow and then reproduce my most important bug."

---

**[Click: 02 Auth - POST /auth valid credentials]**

"Step one is authentication. Credentials come from environment variables — not hardcoded.
The test script reads the token and stores it automatically."

**[Click Send → show 200 + token in body]**

"200 OK. Token stored."

---

**[Click: 08 Chain Step 1 - POST /booking create]**

"Step two creates a booking with synthetic test data.
The bookingid from this response is stored and used in every step after."

**[Click Send → show 200 + bookingid in body]**

"200. Booking created. bookingid stored."

---

**[Click: 09 Chain Step 2 - GET /booking/{bookingId} read back]**

"Step three reads it back — every field is asserted against what we sent."

**[Click Send → show 200 + firstname: QAChainTest]**

"200. All fields match."

---

**[Click: 10 Chain Step 3 - PUT /booking/{bookingId} full update]**

"Step four — full update. The Cookie header uses the token variable from step one.
Without it this returns 403."

**[Click Send → show 200 + updated fields]**

"200. Fields updated, all assertions green."

---

**[Click: 12 Chain Step 5 - DELETE /booking/{bookingId}]**

"Step six — delete. Worth noting: the API returns 201 Created on a successful delete.
That's one of six documentation differences I found. Standard REST would be 204."

**[Click Send → show 201 + body says "Created"]**

"201. Unusual but the test asserts exactly that."

---

**[Click: 13 Chain Step 6 - GET /booking/{bookingId} confirm deleted (expect 404)]**

"Final step — confirm it's gone. Expecting 404."

**[Click Send → show 404]**

"404. Booking deleted. Seven steps, all passed, booking ID never hardcoded once."

---

## PART 2 — BUG-08 (~60 seconds)

**[Switch to Chrome — reservation page already open]**

"Now BUG-08 — my most important finding — completely invisible to the guest."

"This reservation page looks perfect. Room details, calendar, price summary."

**[Press F12 → Network tab]**

"I'll open DevTools and check what the server actually returned."

**[Press Ctrl+R to reload, then type 'room/1' in the filter box]**

"Filtering for the room detail API call."

**[Click the /ui-api/room/1 request → Response tab]**

"Here it is. GET /ui-api/room/1."

"The server returned HTTP 500 — Internal Server Error."

"Status 500. But the page looks completely normal. No error shown to the guest."

"Why? The page falls back to cached data from the room list endpoint.
So it renders — but from stale data. Admin updates to rooms never reach this page."

"I reproduced this across rooms 1 and 2, four requests over 30 minutes. Persistent defect."

---

## OUTRO

"All findings have evidence in the repository — screenshots, API responses, SQL query outputs.
Nothing is fabricated. Thanks."

**[Stop recording]**
