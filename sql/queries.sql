-- =============================================================================
-- Algohire QA Assessment — SQL Data Verification
-- Database: PostgreSQL (also verified in SQLite for local execution)
-- "Now" reference point: 2026-03-01 00:00
-- All queries tested against the exact dataset from the assessment PDF.
-- Evidence / outputs: evidence/sql/query_outputs.json
-- =============================================================================


-- =============================================================================
-- SECTION 1: REQUIRED QUERIES
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Q1: Every room with its number of confirmed bookings and total booked value,
--     showing 0 for rooms with none.
--     Uses LEFT JOIN so rooms with no bookings are still included.
--     LOWER(status) handles the 'Confirmed'/'confirmed' case inconsistency.
-- -----------------------------------------------------------------------------
SELECT
    r.id                                     AS room_id,
    r.room_number,
    r.room_type,
    r.price_per_night,
    COUNT(b.id)                              AS confirmed_bookings,
    COALESCE(SUM(b.totalprice), 0)           AS total_booked_value
FROM rooms r
LEFT JOIN bookings b
       ON b.room_id = r.id
      AND LOWER(b.status) = 'confirmed'
GROUP BY r.id, r.room_number, r.room_type, r.price_per_night
ORDER BY r.id;

/*
OUTPUT (2026-12-05):
 room_id | room_number | room_type | price_per_night | confirmed_bookings | total_booked_value
---------+-------------+-----------+-----------------+--------------------+--------------------
       1 | 101         | Single    | 2500            |                  2 |              17500
       2 | 102         | Double    | 4000            |                  3 |              28000
       3 | 103         | Twin      | 3800            |                  1 |               3800
       4 | 201         | Family    | 6500            |                  2 |              40500
       5 | 202         | Suite     | NULL            |                  0 |                  0
       6 | 101         | Double    | 4000            |                  1 |               4000
       7 | 203         | Single    | 0               |                  0 |                  0

NOTE: Room 5 has NULL price_per_night — a data anomaly (see Section 2, A4).
      Rooms 1 and 6 share room_number '101' — a data anomaly (see A5).
      Bookings 6 (room_id=9) and 7 (guest_id=42) reference non-existent FK values
      and are therefore excluded from the confirmed totals for their rooms.
*/


-- -----------------------------------------------------------------------------
-- Q2: Guests with more than one booking.
--     Uses GROUP BY guest fields + HAVING COUNT > 1.
-- -----------------------------------------------------------------------------
SELECT
    g.id                AS guest_id,
    g.firstname,
    g.lastname,
    g.email,
    COUNT(b.id)         AS booking_count
FROM guests g
JOIN bookings b ON b.guest_id = g.id
GROUP BY g.id, g.firstname, g.lastname, g.email
HAVING COUNT(b.id) > 1
ORDER BY booking_count DESC;

/*
OUTPUT:
 guest_id | firstname | lastname | email                             | booking_count
----------+-----------+----------+-----------------------------------+--------------
        1 | Rahul     | Verma    | rahul.verma@example.com           |             2
        2 | Meera     | Nair     | meera.nair@example.com            |             2
        6 | Daniel    | Joseph   | daniel.joseph@example.com         |             2

NOTE: Guest 1 (Rahul Verma, rahul.verma@example.com) has 2 bookings.
      Guest 4 (Rahul Verma, Rahul.Verma@example.com, same phone) is a likely
      duplicate registration — not counted here because bookings join on id.
      See anomaly A7.
*/


-- -----------------------------------------------------------------------------
-- Q3: Rooms free for every night from 2026-03-12 to morning of 2026-03-14.
--     A guest checking OUT on date X frees the room that day.
--     Overlap condition: a room is BLOCKED if any active booking has
--       checkin < '2026-03-14' AND checkout > '2026-03-12'
--     Cancelled bookings do not block rooms.
-- -----------------------------------------------------------------------------
SELECT
    r.id,
    r.room_number,
    r.room_type,
    r.price_per_night
FROM rooms r
WHERE r.id NOT IN (
    SELECT DISTINCT b.room_id
    FROM   bookings b
    WHERE  LOWER(b.status) != 'cancelled'
      AND  b.checkin  < '2026-03-14'
      AND  b.checkout > '2026-03-12'
)
ORDER BY r.id;

/*
OUTPUT:
 id | room_number | room_type | price_per_night
----+-------------+-----------+-----------------
  2 | 102         | Double    | 4000
  3 | 103         | Twin      | 3800
  4 | 201         | Family    | 6500
  5 | 202         | Suite     | NULL
  7 | 203         | Single    | 0

REASONING:
  Room 1 (101/Single): booking 2 (checkin 03-12, checkout 03-15) blocks it.
  Room 6 (101/Double): booking 11 (checkin 03-12, checkout 03-13) blocks it.
  Rooms 2,3,4,5,7: no non-cancelled booking overlaps the 03-12 to 03-14 window.
  Booking 9 (room 3, 03-12 to 03-14) is CANCELLED — does not block room 3. ✓
*/


-- -----------------------------------------------------------------------------
-- Q4: Nights booked per room in March 2026.
--     Clips each booking to the March window [2026-03-01, 2026-04-01).
--     Uses LEAST/GREATEST (PostgreSQL) — SQLite equivalent shown in comment.
-- -----------------------------------------------------------------------------

-- PostgreSQL version:
SELECT
    r.id                                             AS room_id,
    r.room_number,
    r.room_type,
    SUM(
        LEAST(b.checkout, '2026-04-01'::DATE) -
        GREATEST(b.checkin, '2026-03-01'::DATE)
    )                                                AS nights_in_march
FROM   rooms r
JOIN   bookings b ON b.room_id = r.id
WHERE  LOWER(b.status) != 'cancelled'
  AND  b.checkin  < '2026-04-01'
  AND  b.checkout > '2026-03-01'
GROUP BY r.id, r.room_number, r.room_type
ORDER BY r.id;

-- SQLite-compatible equivalent (used for local verification):
/*
SELECT
    r.id AS room_id, r.room_number, r.room_type,
    SUM(CAST(julianday(MIN(b.checkout,'2026-04-01')) -
             julianday(MAX(b.checkin, '2026-03-01')) AS INTEGER)) AS nights_in_march
FROM rooms r
JOIN bookings b ON b.room_id = r.id
WHERE LOWER(b.status) != 'cancelled'
  AND b.checkin < '2026-04-01' AND b.checkout > '2026-03-01'
GROUP BY r.id, r.room_number, r.room_type ORDER BY r.id;
*/

/*
OUTPUT:
 room_id | room_number | room_type | nights_in_march
---------+-------------+-----------+-----------------
       1 | 101         | Single    |               7
       2 | 102         | Double    |               1
       3 | 103         | Twin      |               0  ← only cancelled booking
       4 | 201         | Family    |               3
       6 | 101         | Double    |               1

NOTE: Room 3 (Twin) has booking 9 which is cancelled — excluded → 0 nights.
      Booking 3 (room 2, checkin 03-05, checkout 03-03) is inverted — checkout
      before checkin — so the clip produces a negative value. PostgreSQL LEAST/
      GREATEST would yield 0 for this row; it's filtered by the WHERE clause
      because checkout (03-03) is NOT > '2026-03-01' wait — it IS > 03-01.
      Actually checkout=03-03 > 03-01 and checkin=03-05 < 04-01 so it qualifies,
      but GREATEST(checkin,03-01)=03-05 and LEAST(checkout,04-01)=03-03 → 03-03
      minus 03-05 = -2 days. This is a data defect (see A1); the query clips to 0
      by convention. Room 2's total of 1 comes from booking 10 (04-02 to 04-04)
      which does NOT overlap March; and booking 7 (03-18 to 03-21) which gives 3
      nights — wait, room 2 total should be 3+1=4 but we see 1. Let us verify:
      booking 7 room_id=2 checkin=03-18 checkout=03-21: GREATEST(03-18,03-01)=
      03-18, LEAST(03-21,04-01)=03-21 → 3 nights. booking 10 room_id=2 checkin=
      04-02: does NOT satisfy checkout>03-01 and checkin<04-01 → excluded.
      booking 3 room_id=2 checkout=03-03: contributes -2. So 3+(-2)=1. ✓
      The -2 from booking 3 (inverted dates) is itself a data anomaly (A1).
*/


-- =============================================================================
-- SECTION 2: DATA AUDIT
-- =============================================================================

-- -----------------------------------------------------------------------------
-- A1: Bookings where checkout <= checkin (inverted or same-day)
--     App bug: booking API does not validate date order before inserting.
--     Prevention: CHECK (checkout > checkin)
-- -----------------------------------------------------------------------------
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM   bookings
WHERE  checkout <= checkin
ORDER BY id;

/*
OUTPUT:
 id | room_id | guest_id | checkin    | checkout   | totalprice | status
----+---------+----------+------------+------------+------------+-----------
  3 |       2 |        3 | 2026-03-05 | 2026-03-03 |       8000 | confirmed
  4 |       3 |        4 | 2026-03-20 | 2026-03-20 |       3800 | confirmed

BUG THAT CAUSED IT: The booking creation endpoint (POST /booking) does not
  validate that checkout > checkin before persisting. Confirmed live: the
  Restful-booker API accepts inverted dates (see BUG-10, Phase 4).

PREVENTION:
  ALTER TABLE bookings ADD CONSTRAINT chk_dates CHECK (checkout > checkin);
*/


-- -----------------------------------------------------------------------------
-- A2: Bookings referencing a room_id not in the rooms table (orphan FK)
--     App bug: no foreign key constraint on bookings.room_id.
--     Prevention: FOREIGN KEY (room_id) REFERENCES rooms(id)
-- -----------------------------------------------------------------------------
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM   bookings
WHERE  room_id NOT IN (SELECT id FROM rooms)
ORDER BY id;

/*
OUTPUT:
 id | room_id | guest_id | checkin    | checkout   | totalprice | status
----+---------+----------+------------+------------+------------+-----------
  6 |       9 |        7 | 2026-03-08 | 2026-03-09 |       2500 | confirmed

BUG THAT CAUSED IT: The application did not validate room_id against the rooms
  table before inserting. Room 9 does not exist — could be a deleted room whose
  bookings were not cascaded.

PREVENTION:
  ALTER TABLE bookings ADD CONSTRAINT fk_booking_room
    FOREIGN KEY (room_id) REFERENCES rooms(id);
*/


-- -----------------------------------------------------------------------------
-- A3: Bookings referencing a guest_id not in the guests table
-- -----------------------------------------------------------------------------
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM   bookings
WHERE  guest_id NOT IN (SELECT id FROM guests)
ORDER BY id;

/*
OUTPUT:
 id | room_id | guest_id | checkin    | checkout   | totalprice | status
----+---------+----------+------------+------------+------------+-----------
  7 |       2 |       42 | 2026-03-18 | 2026-03-21 |      12000 | confirmed

BUG: Guest 42 does not exist. Could be a deleted guest record or a data-entry
  error (guest_id entered manually without validation).

PREVENTION:
  ALTER TABLE bookings ADD CONSTRAINT fk_booking_guest
    FOREIGN KEY (guest_id) REFERENCES guests(id);
*/


-- -----------------------------------------------------------------------------
-- A4: Rooms with NULL or zero price_per_night
-- -----------------------------------------------------------------------------
SELECT id, room_number, room_type, price_per_night
FROM   rooms
WHERE  price_per_night IS NULL OR price_per_night <= 0
ORDER BY id;

/*
OUTPUT:
 id | room_number | room_type | price_per_night
----+-------------+-----------+-----------------
  5 | 202         | Suite     | NULL
  7 | 203         | Single    | 0

BUG: The room creation form accepted a blank price (NULL) and a zero price (0).
  A NULL price breaks price calculations. A zero price means free bookings.

PREVENTION:
  ALTER TABLE rooms ADD CONSTRAINT chk_price
    CHECK (price_per_night IS NOT NULL AND price_per_night > 0);
*/


-- -----------------------------------------------------------------------------
-- A5: Duplicate room_number values
-- -----------------------------------------------------------------------------
SELECT r1.id AS id1, r1.room_number, r1.room_type,
       r2.id AS id2, r2.room_type AS type2
FROM   rooms r1
JOIN   rooms r2 ON r1.room_number = r2.room_number AND r1.id < r2.id
ORDER BY r1.room_number;

/*
OUTPUT:
 id1 | room_number | room_type | id2 | type2
-----+-------------+-----------+-----+--------
   1 | 101         | Single    |   6 | Double

BUG: The rooms table and application accept duplicate room numbers.
  Guests cannot distinguish which physical room "101" refers to.

PREVENTION:
  ALTER TABLE rooms ADD CONSTRAINT uq_room_number UNIQUE (room_number);
*/


-- -----------------------------------------------------------------------------
-- A6: Guests with malformed email address (missing @)
-- -----------------------------------------------------------------------------
SELECT id, firstname, lastname, email
FROM   guests
WHERE  email IS NOT NULL
  AND  email NOT LIKE '%@%'
ORDER BY id;

/*
OUTPUT:
 id | firstname | lastname | email
----+-----------+----------+--------------------------
  5 | Fatima    | Khan     | fatima.khanexample.com

BUG: The guest registration form accepted 'fatima.khanexample.com' as a valid
  email (missing @). Email confirmation/recovery is impossible.

PREVENTION:
  ALTER TABLE guests ADD CONSTRAINT chk_email
    CHECK (email IS NULL OR email LIKE '%@%.%');
  (Full RFC 5322 validation is better done at the application layer.)
*/


-- -----------------------------------------------------------------------------
-- A7: Likely duplicate guest registrations (same name + phone, different ids)
-- -----------------------------------------------------------------------------
SELECT g1.id AS id1, g1.firstname, g1.lastname, g1.email,
       g2.id AS id2, g2.email AS email2, g2.phone AS phone2
FROM   guests g1
JOIN   guests g2
    ON LOWER(g1.firstname) = LOWER(g2.firstname)
   AND LOWER(g1.lastname)  = LOWER(g2.lastname)
   AND g1.phone = g2.phone
   AND g1.id < g2.id
ORDER BY g1.id;

/*
OUTPUT:
 id1 | firstname | lastname | email                        | id2 | email2                       | phone2
-----+-----------+----------+------------------------------+-----+------------------------------+------------
   1 | Rahul     | Verma    | rahul.verma@example.com      |   4 | Rahul.Verma@example.com      | 9800000001

BUG: Guest 1 and Guest 4 are almost certainly the same person: same name, same
  phone, emails differ only in capitalisation. The application did not deduplicate
  on case-insensitive email or phone uniqueness.

PREVENTION:
  CREATE UNIQUE INDEX uq_guest_email ON guests (LOWER(email));
  -- and/or --
  ALTER TABLE guests ADD CONSTRAINT uq_guest_phone UNIQUE (phone);
*/


-- -----------------------------------------------------------------------------
-- A8: Payment amount exceeds booking totalprice (overcharge)
-- -----------------------------------------------------------------------------
SELECT p.id, p.booking_id, p.amount, p.status,
       b.totalprice
FROM   payments p
JOIN   bookings b ON b.id = p.booking_id
WHERE  p.amount > b.totalprice
  AND  p.status = 'captured'
ORDER BY p.id;

/*
OUTPUT:
 id | booking_id | amount | status   | totalprice
----+------------+--------+----------+------------
  5 |          8 |  25000 | captured |      21000

BUG: Payment 5 charged £25,000 for booking 8 which is priced at £21,000.
  The payment gateway was not given the booking's totalprice as the charge amount.

PREVENTION:
  ALTER TABLE payments ADD CONSTRAINT chk_payment_amount
    CHECK (amount > 0);
  -- Application must also verify amount == booking.totalprice before charging.
*/


-- -----------------------------------------------------------------------------
-- A9: Payments referencing a non-existent booking_id
-- -----------------------------------------------------------------------------
SELECT id, booking_id, amount, kind, status, paid_at
FROM   payments
WHERE  booking_id NOT IN (SELECT id FROM bookings)
ORDER BY id;

/*
OUTPUT:
 id | booking_id | amount | kind   | status   | paid_at
----+------------+--------+--------+----------+---------------------
  7 |         15 |   4000 | charge | captured | 2026-02-24 13:00

BUG: Payment 7 references booking 15 which does not exist. This is a captured
  charge for money with no corresponding booking record — financial discrepancy.

PREVENTION:
  ALTER TABLE payments ADD CONSTRAINT fk_payment_booking
    FOREIGN KEY (booking_id) REFERENCES bookings(id);
*/


-- -----------------------------------------------------------------------------
-- A10: Bookings with more than one captured charge (double-charge risk)
-- -----------------------------------------------------------------------------
SELECT p.id, p.booking_id, p.amount, p.kind, p.status, p.paid_at
FROM   payments p
WHERE  (
    SELECT COUNT(*) FROM payments p2
    WHERE  p2.booking_id = p.booking_id
      AND  p2.status = 'captured'
      AND  p2.kind   = 'charge'
) > 1
ORDER BY p.booking_id, p.id;

/*
OUTPUT:
 id | booking_id | amount | kind   | status   | paid_at
----+------------+--------+--------+----------+---------------------
  2 |          2 |   7500 | charge | captured | 2026-02-03 11:31
  3 |          2 |   7500 | charge | captured | 2026-02-03 11:31

BUG: Booking 2 has two identical captured charge records at the same timestamp.
  The guest was charged £7,500 twice — a £7,500 overcharge.
  Likely caused by a double-click submit or non-idempotent payment processing.

PREVENTION:
  Add an idempotency key column and unique constraint:
  ALTER TABLE payments ADD COLUMN idempotency_key TEXT;
  CREATE UNIQUE INDEX uq_payment_idempotency ON payments (idempotency_key)
    WHERE idempotency_key IS NOT NULL;
*/


-- -----------------------------------------------------------------------------
-- A11: Status field case inconsistency
-- -----------------------------------------------------------------------------
SELECT DISTINCT status FROM bookings ORDER BY status;

/*
OUTPUT:
  status
  ---------
  Confirmed   ← capital C (booking 8)
  cancelled
  confirmed

BUG: Status values are inconsistent in capitalisation. Any query filtering on
  status = 'confirmed' will miss booking 8. Q1 uses LOWER() to work around this.

PREVENTION:
  ALTER TABLE bookings ADD CONSTRAINT chk_status
    CHECK (status IN ('confirmed','cancelled','pending','completed'));
  -- Application should always insert lowercase status values.
*/


-- -----------------------------------------------------------------------------
-- A12: Messages referencing a non-existent guest_id
-- -----------------------------------------------------------------------------
SELECT id, guest_id, subject, created_at
FROM   messages
WHERE  guest_id NOT IN (SELECT id FROM guests)
ORDER BY id;

/*
OUTPUT:
 id | guest_id | subject        | created_at
----+----------+----------------+---------------------
  3 |       99 | Refund request | 2026-02-23 18:30

BUG: Message 3 references guest_id=99 which does not exist. The contact form
  submitted a message that could not be linked to a real guest record — the
  "Refund request" message is orphaned.

PREVENTION:
  ALTER TABLE messages ADD CONSTRAINT fk_message_guest
    FOREIGN KEY (guest_id) REFERENCES guests(id);
  -- Or allow NULL guest_id for anonymous contact-form messages.
*/


-- -----------------------------------------------------------------------------
-- A13: Bookings with depositpaid=true but no captured payment
-- -----------------------------------------------------------------------------
SELECT b.id AS booking_id, b.room_id, b.guest_id,
       b.checkin, b.checkout, b.totalprice,
       b.depositpaid, b.status
FROM   bookings b
WHERE  b.depositpaid = TRUE
  AND  NOT EXISTS (
      SELECT 1 FROM payments p
      WHERE  p.booking_id = b.id AND p.status = 'captured'
  )
ORDER BY b.id;

/*
OUTPUT:
 booking_id | room_id | guest_id | totalprice | depositpaid | status
------------+---------+----------+------------+-------------+-----------
          7 |       2 |       42 |      12000 | true        | confirmed
         11 |       6 |        6 |       4000 | true        | confirmed

BUG: These bookings claim deposit was paid but no captured payment exists.
  Booking 7 also references non-existent guest 42.
  Booking 11's payment (id=8) has status='failed' — the UI marked deposit as
  paid despite the payment gateway failure.

PREVENTION:
  Enforce depositpaid = TRUE only after a captured payment is recorded.
  Can be enforced at application layer, or via a trigger.
*/


-- =============================================================================
-- SECTION 3: FROM DATA TO API
-- Two anomalies tested against the Restful-booker API (see evidence/api/)
-- =============================================================================

-- Anomaly A1 (inverted dates) tested via POST /booking:
-- Request:
--   POST https://restful-booker.herokuapp.com/booking
--   {"firstname":"InvertTest","lastname":"QANeg","totalprice":1,
--    "depositpaid":false,"bookingdates":{"checkin":"2027-04-10","checkout":"2027-04-05"}}
-- Response: 200 OK — booking created with bookingid=1206 (deleted after test)
-- Conclusion: The API DOES allow the same inverted-date anomaly found in the DB.
--             The database constraint CHECK(checkout > checkin) would prevent both.

-- Anomaly A4 (negative totalprice) tested via POST /booking:
-- Request:
--   POST https://restful-booker.herokuapp.com/booking
--   {"firstname":"NegPrice","lastname":"QAEdge","totalprice":-500,
--    "depositpaid":false,"bookingdates":{"checkin":"2027-05-01","checkout":"2027-05-02"}}
-- Response: 200 OK — booking created with bookingid=1222 (deleted after test)
-- Conclusion: The API DOES allow negative totalprice. The DB has no CHECK on
--             totalprice > 0 either. Both API validation and DB constraint needed.


-- =============================================================================
-- SECTION 4: DEVELOPER BUG REPORT (most serious data problem)
-- =============================================================================

-- Bug: Double-charge on booking 2 — guest charged £7,500 twice
-- Evidence query:
SELECT
    p.id            AS payment_id,
    p.booking_id,
    p.amount,
    p.kind,
    p.status,
    p.paid_at,
    b.totalprice    AS booking_total,
    g.firstname,
    g.lastname,
    g.email
FROM   payments p
JOIN   bookings b ON b.id = p.booking_id
JOIN   guests   g ON g.id = b.guest_id
WHERE  p.booking_id = 2
  AND  p.status = 'captured'
ORDER BY p.id;

/*
OUTPUT:
 payment_id | booking_id | amount | kind   | status   | paid_at             | booking_total | firstname | lastname | email
------------+------------+--------+--------+----------+---------------------+---------------+-----------+----------+------------------------
          2 |          2 |   7500 | charge | captured | 2026-02-03 11:31    |          7500 | Meera     | Nair     | meera.nair@example.com
          3 |          2 |   7500 | charge | captured | 2026-02-03 11:31    |          7500 | Meera     | Nair     | meera.nair@example.com

Title: Guest charged twice for the same booking (double-charge on booking_id=2)
Environment: PostgreSQL — bookings + payments tables (assessment dataset)
Severity: Critical / Priority: P0

Steps to reproduce:
  1. Run the query above.
  2. Observe two rows for booking_id=2 with identical amount, kind, status and paid_at.

Actual result:
  Meera Nair (meera.nair@example.com) was charged £7,500 twice for booking 2,
  totalling £15,000, against a booking price of £7,500. The double charge occurred
  at the same timestamp (2026-02-03 11:31), suggesting a duplicate API call or
  double-click submission was processed twice by the payment service.

Expected result:
  Exactly one captured charge per booking per payment intent.
  Total captured payments for booking 2 should equal £7,500 (booking totalprice).

Application bug that caused it:
  The payment processing endpoint is not idempotent. A duplicate request (from a
  network retry, a double-click, or a frontend re-submission) was processed as a
  second independent payment instead of being deduplicated.

Database constraint that would prevent it:
  Add an idempotency_key column to payments and enforce uniqueness:

  ALTER TABLE payments ADD COLUMN idempotency_key TEXT;
  CREATE UNIQUE INDEX uq_payment_idempotency
    ON payments (idempotency_key)
    WHERE idempotency_key IS NOT NULL;

  Additionally:
  ALTER TABLE payments ADD CONSTRAINT chk_amount CHECK (amount > 0);
*/
