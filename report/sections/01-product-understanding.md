# Part 1 — Product Understanding

*Written as if I had just joined the Shady Meadows B&B team as its QA engineer.*

Environment this brief is based on (recorded 2026-12-05, 14:00–14:30 IST):
Windows 11, Chromium 159.0.8154.6 (Playwright build), 1440×900 viewport, site `https://automationintesting.online`.

## What the product is

**Shady Meadows B&B** is a small bed-and-breakfast booking site. The public site is a single-page
application: a landing page with a hero section, an availability search (check-in / check-out
dates), a rooms section, a location map, and a contact form. Each room links to a reservation
page (`/reservation/{roomId}?checkin=...&checkout=...`) that shows the room details, a calendar of
availability, a price summary (nightly rate, cleaning and service fees, total) and a
"Reserve Now" action that takes the guest's details and creates a booking. The site is served by a
back end at `/ui-api/*` (observed: `POST /ui-api/auth/login`, room and booking endpoints during
page loads).

The admin area (`/admin`, reached through a login page) is used by the B&B owner to manage the
property. It has four sections: **Rooms** (a table of rooms with number, type, accessibility,
price, features; rooms can be created and edited), **Report** (a calendar showing bookings by
room and date), **Branding** (B&B name, logo, description, map coordinates, contact details and
address), and **Messages** (the contact-form inbox). The footer states the platform is
`restful-booker-platform v2.2`.

The separate **Restful-booker API** (`restful-booker.herokuapp.com`) is a booking API with
authentication; it is tested in Part 4.

## Who uses it

1. **Guest (leisure booker).** Goal: find a suitable room for chosen dates, understand the total
   price, book it, and see a confirmation. They never log in, and they use whatever device and
   browser they happen to have — often a phone.
2. **Prospective guest / enquirer.** Goal: ask a question before booking (late check-in, parking,
   pets) through the contact form, and get an answer. They interact only with the public site.
3. **Owner / administrator (the admin-area user).** Goal: keep rooms and pricing accurate, read and
   reply to messages, see upcoming bookings in the report calendar, and keep the B&B's branding and
   contact information current. A mistake here is published instantly to every guest.
4. *(Platform context)* **Support/ops engineer** — the platform resets shared data regularly, so
   whoever restores the data also cares that seeded content (room descriptions, branding) is
   valid. Not a product persona, but worth testing for.

## Core flows

**Guest booking flow:** Landing page → choose dates in the availability widget → rooms are
offered → open a room's reservation page (`/reservation/{id}?checkin=…&checkout=…`) → the
reservation page shows the room, an availability calendar for the month, and a price summary →
"Reserve Now" → guest enters name, contact details and (presumably) payment intent → booking is
created → confirmation. *Note: the "Reserve Now" sub-flow and its confirmation state have not yet
been fully walked — they are covered in the exploratory sessions in Part 2.*

**Contact flow:** Landing page → fill name, email, phone, subject, message → submit → message
appears in the admin Messages inbox.

**Admin room management:** `/admin` login → Rooms → create/edit room (number, type, beds,
accessible, price, features, description) → changes reflected on the public site's rooms section.

**Admin bookings and report:** Report → calendar of bookings per room per day; the admin can move
between months. Booking records behind this view are created by guest bookings.

**Admin messaging:** Messages → inbox of contact-form submissions, with read state; the owner
reads and processes them.

**Branding:** Branding → edit B&B name, description, logo, map details, contact details, address
→ all of these render on the public landing page.

## Where a bug hurts most — top 5 business risks (ranked)

1. **A guest can book a room that is not actually available (double booking), or the availability
   calendar disagrees with the bookings the API/store holds.** This is the highest risk: an
   overbooked B&B turns a paying guest away at the door. It is also the least visible to the
   owner, because the guest's screen looked correct. (Observed trigger for suspicion: the
   reservation calendar marks days "Unavailable" but the flow has not yet been tested against
   conflicting bookings — that exact disagreement is a Part 2 charter.)
2. **A booking silently fails or is lost after the guest submits.** The guest believes they have a
   room; the owner has no booking. Lost revenue and reputational damage. The risky states are
   interruptions between submit and confirmation and any mismatch between the UI success message
   and what the API actually stored.
3. **Wrong or missing price shown to the guest (fees, totals, currency).** A guest charged a
   different total than the one displayed causes disputes and refunds. The price summary
   (nightly rate + cleaning fee + service fee) is computed on the reservation page, so a
   calculation or data error propagates straight to the invoice.
4. **Admin edits to rooms/branding publish invalid content to the public site.** The public landing
   page is rendered directly from the admin-managed data (room descriptions, branding, contact
   details). During this brief I already saw the live public page render a room whose description
   is the literal placeholder text "Please enter a description for this room" — proof that the
   platform accepts and publishes empty/invalid content. Duplicate room numbers (101 appears
   twice in the admin table) can also make booking target the wrong room.
5. **Contact messages are lost or unreadable.** If the contact form accepts a message but the
   admin inbox never shows it (or shows it with corrupted fields), a pre-sales enquiry dies
   silently. Lower probability than the booking risks, but it also hides itself — no one gets an
   error.

## Assumptions

- The hosted demo (`automationintesting.online`) is the product under test; the Restful-booker API
  on herokuapp.com is a related but separate service, per the assessment brief.
- Rooms are bookable per-night; check-out frees the room the same day (as stated in Part 5's data
  rules, and consistent with the 3 PM check-in / 11 AM check-out policy shown on the reservation
  page).
- Email/phone captured at booking are the channel for confirmations; there is no guest login.
- The admin login is the only privileged role (no per-user accounts for staff).
- Data resets are periodic and outside our control, so any state a test depends on must be created
  by the test itself.
- Prices are in GBP (£), as displayed.

## Questions for the product owner

1. What is the intended source of truth for availability: the room-level calendar, the booking
   store, or both — and what should happen if they disagree?
2. Should the system prevent double booking at all (block the date), and if a guest books an
   already-taken date, is that a bug or accepted behaviour?
3. How are room numbers expected to stay unique — can two rooms legitimately share "101", and if
   not, where should the rejection happen (admin form, API, database)?
4. What validation is required on the contact form (email format, phone digits), and should the
   guest get any reply/acknowledgement?
5. What does the confirmation flow promise the guest (email? on-screen reference number?) — I need
   that expectation to test against it.
6. Which browsers/devices matter most (mobile share), and is there an accessibility target
   (WCAG level) for the public site?

## Evidence collected during this phase

- `evidence/explore/home.png`, `home.txt` — landing page (includes the placeholder-description room).
- `evidence/explore/rooms.txt` — `/rooms` route returns a 404 page (rooms are a section of the
  landing page instead).
- `evidence/explore/reservation.png`, `reservation.txt` — room 1 reservation page with calendar,
  price summary and policies.
- `evidence/explore/admin-*.png/.txt` — admin login, rooms table, report calendar, messages inbox,
  branding form.
- `evidence/explore/admin-after-login.txt` — admin login rejection evidence with wrong credentials
  (`admin`/`password123` → "Invalid credentials"; the documented password is `password`).
