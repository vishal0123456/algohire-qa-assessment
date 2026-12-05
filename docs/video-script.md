# Walkthrough Video Script — ≤ 3 Minutes

**What to show (per the assessment):**
1. Run the chained API flow live and explain its assertions
2. Reproduce the most important bug

Record your screen with microphone. Keep it conversational. Under 3 minutes.

---

## PART 1 — Chained API Flow (~90 seconds)

**Setup before recording:**
- Open Postman and import `api/collection.json`
- Set environment variable `adminPass` to `password123`
- Have the Runner or the collection open

---

**[Screen: Postman collection open, folder "Chained Lifecycle" visible]**

> "I'll run the 7-step booking lifecycle I built for Part 4.
> The idea is that every step uses the output of the previous one —
> the token from step 1 is used in steps 3, 4, 5, and 6,
> and the booking ID from step 2 is used in every step after that.
> Nothing is hardcoded."

**[Click on request 02 — POST /auth]**

> "Step 1 is auth. I'm posting to /auth with the credentials from
> environment variables — not hardcoded in the collection.
> The test script reads the token from the response body
> and stores it in a collection variable called token."

**[Send request 02, show response: 200, token in body]**

> "200, token returned. The test passes — token is now stored."

**[Click on request 08 — POST /booking create]**

> "Step 2 creates a booking with synthetic data — QAChainTest, AlgohireQA,
> check-in 2027-03-01, check-out 03.
> The assertion checks the response is 200, the body has a bookingid,
> and all the fields I sent are echoed back correctly.
> The bookingid is stored as a variable for the next steps."

**[Send request 08, show response: 200, bookingid in body]**

> "200, bookingid stored. I'll skip to the interesting ones."

**[Click request 10 — PUT full update]**

> "Step 4 is a full update. Notice the Cookie header — it's
> token equals the variable, not a hardcoded value.
> The assertions check firstname changed to QAUpdatedGuest,
> totalprice changed to 350, and checkout moved to the 5th."

**[Send, show 200 response with updated fields]**

**[Click request 12 — DELETE]**

> "Step 6 is delete. This is worth calling out — the API returns
> 201 Created on a successful delete. That's a documentation difference.
> The test asserts 201 and body equals 'Created'."

**[Send, show 201 response]**

**[Click request 13 — GET confirm gone]**

> "Step 7 confirms deletion. We expect 404.
> If the booking still existed this would fail. We get 404 — it's gone."

**[Send, show 404]**

> "All 7 steps passed. The chain proves create, read, update,
> partial update, delete, and confirm — end to end, in one run."

---

## PART 2 — Most Important Bug: BUG-08 (~60 seconds)

**[Screen: browser open to automationintesting.online/reservation/1?checkin=2027-01-05&checkout=2027-01-07]**

> "The most important bug I found is BUG-08 — the room detail API
> endpoint returns a 500 error on every call, but the page looks fine.
> I'll show you."

**[Open DevTools, go to Network tab, reload the page]**

> "Watch the network tab while the page loads.
> The page renders — room name, features, calendar, price summary.
> Everything looks normal to the guest."

**[Filter network by '/ui-api/room/1']**

> "But look at this request — GET /ui-api/room/1 — the response is 500.
> Internal Server Error. Here's the body:"

**[Click on the request, show Response tab]**

> "timestamp, status 500, error Internal Server Error, path /room/1.
> The page is working because it falls back to cached data from
> the room list endpoint — which does work.
> But the detail endpoint is broken for every room ID I tested.
>
> Why does this matter? If the cache is ever invalidated,
> every reservation page breaks silently. Admin updates to rooms
> may never reach the reservation page. And this error is completely
> invisible — no alert, no monitoring, nothing — unless you check the network tab.
>
> I reproduced this across rooms 1 and 2, across four separate requests
> over 30 minutes. It's a persistent defect, not a transient one."

---

## Closing (~10 seconds)

> "All findings have evidence in the repository —
> screenshots, API responses, and SQL query outputs.
> Nothing is fabricated. Thank you."

---

## Tips for recording

- Use Chrome or Edge (not Playwright headless) for the live recording
- For Postman: use the desktop app, not the web version
- Keep mouse movements deliberate — hover over key parts before clicking
- If a request times out, say so and move on — that's fine
- Total target: 2 min 30 sec to 3 min 00 sec
