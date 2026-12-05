"""
Build the assessment database in SQLite (fully compatible with the assessment's
PostgreSQL DDL for these query types), run all required queries, audit every
anomaly, and save:
  - evidence/sql/query_outputs.json  (all results)
  - sql/queries.sql                  (final deliverable, PostgreSQL-valid)
"""
import sqlite3, json, pathlib, textwrap

EVIDENCE = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "sql"
EVIDENCE.mkdir(parents=True, exist_ok=True)
SQL_DIR  = pathlib.Path(__file__).resolve().parents[1] / "sql"
SQL_DIR.mkdir(exist_ok=True)

con = sqlite3.connect(":memory:")
con.row_factory = sqlite3.Row
cur = con.cursor()

# ── Schema ────────────────────────────────────────────────────────────────────
cur.executescript("""
CREATE TABLE rooms (
    id INT PRIMARY KEY, room_number TEXT, room_type TEXT,
    beds INT, price_per_night INT, accessible BOOLEAN
);
CREATE TABLE guests (
    id INT PRIMARY KEY, firstname TEXT, lastname TEXT,
    email TEXT, phone TEXT, created_at DATE
);
CREATE TABLE bookings (
    id INT PRIMARY KEY, room_id INT, guest_id INT,
    checkin DATE, checkout DATE, totalprice INT,
    depositpaid BOOLEAN, status TEXT, created_at TIMESTAMP
);
CREATE TABLE payments (
    id INT PRIMARY KEY, booking_id INT, amount INT,
    kind TEXT, status TEXT, paid_at TIMESTAMP
);
CREATE TABLE messages (
    id INT PRIMARY KEY, guest_id INT, subject TEXT,
    created_at TIMESTAMP, is_read BOOLEAN
);
""")

# ── Data (verbatim from assessment PDF) ───────────────────────────────────────
cur.executescript("""
INSERT INTO rooms VALUES
(1,'101','Single',1,2500,0),(2,'102','Double',2,4000,1),(3,'103','Twin',2,3800,0),
(4,'201','Family',4,6500,1),(5,'202','Suite',2,NULL,0),(6,'101','Double',2,4000,0),
(7,'203','Single',1,0,0);

INSERT INTO guests VALUES
(1,'Rahul','Verma','rahul.verma@example.com','9800000001','2026-01-04'),
(2,'Meera','Nair','meera.nair@example.com','9800000002','2026-01-09'),
(3,'Arjun','Mehta','arjun.mehta@example.com',NULL,'2026-01-15'),
(4,'Rahul','Verma','Rahul.Verma@example.com','9800000001','2026-01-20'),
(5,'Fatima','Khan','fatima.khanexample.com','9800000005','2026-02-01'),
(6,'Daniel','Joseph','daniel.joseph@example.com','9800000006','2026-02-11'),
(7,'Priya','Iyer','priya.iyer@example.com','9800000007','2026-02-14'),
(8,'Sameer','Ali','sameer.ali@example.com','9800000008','2026-02-25');

INSERT INTO bookings VALUES
(1,1,1,'2026-03-10','2026-03-14',10000,1,'confirmed','2026-02-01 10:00'),
(2,1,2,'2026-03-12','2026-03-15',7500,1,'confirmed','2026-02-03 11:30'),
(3,2,3,'2026-03-05','2026-03-03',8000,0,'confirmed','2026-02-04 09:15'),
(4,3,4,'2026-03-20','2026-03-20',3800,0,'confirmed','2026-02-06 16:00'),
(5,4,6,'2026-02-10','2026-02-13',19500,1,'confirmed','2026-02-20 12:00'),
(6,9,7,'2026-03-08','2026-03-09',2500,1,'confirmed','2026-02-15 08:45'),
(7,2,42,'2026-03-18','2026-03-21',12000,1,'confirmed','2026-02-16 14:20'),
(8,4,2,'2026-03-25','2026-03-28',21000,1,'Confirmed','2026-02-18 19:05'),
(9,3,8,'2026-03-12','2026-03-14',7600,1,'cancelled','2026-02-22 07:40'),
(10,2,1,'2026-04-02','2026-04-04',8000,0,'confirmed','2026-02-26 21:10'),
(11,6,6,'2026-03-12','2026-03-13',4000,1,'confirmed','2026-02-27 10:00');

INSERT INTO payments VALUES
(1,1,10000,'charge','captured','2026-02-01 10:02'),
(2,2,7500,'charge','captured','2026-02-03 11:31'),
(3,2,7500,'charge','captured','2026-02-03 11:31'),
(4,5,19500,'charge','captured','2026-02-20 12:01'),
(5,8,25000,'charge','captured','2026-02-18 19:06'),
(6,9,7600,'charge','captured','2026-02-22 07:41'),
(7,15,4000,'charge','captured','2026-02-24 13:00'),
(8,11,4000,'charge','failed','2026-02-27 10:01'),
(9,6,2500,'charge','captured','2026-02-15 08:40');

INSERT INTO messages VALUES
(1,2,'Late check-in','2026-02-03 12:00',1),
(2,1,'Parking','2026-02-02 09:00',0),
(3,99,'Refund request','2026-02-23 18:30',0),
(4,8,'Cancellation','2026-02-22 07:45',1);
""")
con.commit()

results = {}

def run(label, sql, description=""):
    rows = cur.execute(sql).fetchall()
    data = [dict(r) for r in rows]
    results[label] = {"description": description, "sql": sql.strip(), "rows": data}
    print(f"\n{'='*60}")
    print(f"[{label}] {description}")
    print(f"Rows: {len(data)}")
    for r in data:
        print(" ", dict(r))
    return data

# ════════════════════════════════════════════════════════════════════════
# REQUIRED QUERY 1
# Every room with confirmed-booking count and total booked value, 0 for none
# ════════════════════════════════════════════════════════════════════════
run("Q1", """
SELECT
    r.id                                    AS room_id,
    r.room_number,
    r.room_type,
    r.price_per_night,
    COUNT(b.id)                             AS confirmed_bookings,
    COALESCE(SUM(b.totalprice), 0)          AS total_booked_value
FROM rooms r
LEFT JOIN bookings b
       ON b.room_id = r.id
      AND LOWER(b.status) = 'confirmed'
GROUP BY r.id, r.room_number, r.room_type, r.price_per_night
ORDER BY r.id;
""", "Every room with confirmed-booking count and total booked value (0 for none)")

# ════════════════════════════════════════════════════════════════════════
# REQUIRED QUERY 2
# Guests with more than one booking (GROUP BY + HAVING)
# ════════════════════════════════════════════════════════════════════════
run("Q2", """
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
""", "Guests with more than one booking (GROUP BY / HAVING)")

# ════════════════════════════════════════════════════════════════════════
# REQUIRED QUERY 3
# Rooms free for EVERY night 2026-03-12 to morning of 2026-03-14
# A guest checking OUT on day X frees the room that day.
# So overlap condition: checkin < '2026-03-14' AND checkout > '2026-03-12'
# i.e. blocked if any booking overlaps the window; free = NOT blocked
# ════════════════════════════════════════════════════════════════════════
run("Q3", """
SELECT
    r.id,
    r.room_number,
    r.room_type,
    r.price_per_night
FROM rooms r
WHERE r.id NOT IN (
    SELECT DISTINCT b.room_id
    FROM bookings b
    WHERE LOWER(b.status) != 'cancelled'
      AND b.checkin  < '2026-03-14'
      AND b.checkout > '2026-03-12'
)
ORDER BY r.id;
""", "Rooms free every night 2026-03-12 to 2026-03-14 (checkout frees room same day)")

# ════════════════════════════════════════════════════════════════════════
# REQUIRED QUERY 4
# Nights booked per room in March 2026
# ════════════════════════════════════════════════════════════════════════
run("Q4", """
SELECT
    r.id                                        AS room_id,
    r.room_number,
    r.room_type,
    SUM(
        CAST(
            julianday(
                MIN(b.checkout, '2026-04-01')
            ) - julianday(
                MAX(b.checkin,  '2026-03-01')
            )
        AS INTEGER)
    )                                           AS nights_in_march
FROM rooms r
JOIN bookings b ON b.room_id = r.id
WHERE LOWER(b.status) != 'cancelled'
  AND b.checkin  < '2026-04-01'
  AND b.checkout > '2026-03-01'
GROUP BY r.id, r.room_number, r.room_type
ORDER BY r.id;
""", "Nights booked per room in March 2026 (clipped to March window)")

# ════════════════════════════════════════════════════════════════════════
# DATA AUDIT — find every anomaly
# ════════════════════════════════════════════════════════════════════════

run("A1", """
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM bookings
WHERE checkout <= checkin
ORDER BY id;
""", "ANOMALY: bookings where checkout <= checkin (invalid date range)")

run("A2", """
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM bookings
WHERE room_id NOT IN (SELECT id FROM rooms)
ORDER BY id;
""", "ANOMALY: bookings referencing a room_id that does not exist in rooms table")

run("A3", """
SELECT id, room_id, guest_id, checkin, checkout, totalprice, status
FROM bookings
WHERE guest_id NOT IN (SELECT id FROM guests)
ORDER BY id;
""", "ANOMALY: bookings referencing a guest_id that does not exist in guests table")

run("A4", """
SELECT id, room_number, room_type, price_per_night
FROM rooms
WHERE price_per_night IS NULL OR price_per_night <= 0
ORDER BY id;
""", "ANOMALY: rooms with NULL or zero/negative price_per_night")

run("A5", """
SELECT r1.id AS id1, r1.room_number, r1.room_type,
       r2.id AS id2, r2.room_type AS type2
FROM rooms r1
JOIN rooms r2 ON r1.room_number = r2.room_number AND r1.id < r2.id
ORDER BY r1.room_number;
""", "ANOMALY: duplicate room_number values in rooms table")

run("A6", """
SELECT id, firstname, lastname, email
FROM guests
WHERE email IS NOT NULL
  AND email NOT LIKE '%@%'
ORDER BY id;
""", "ANOMALY: guests with malformed email (no @ symbol)")

run("A7", """
SELECT g1.id AS id1, g1.firstname, g1.lastname, g1.email,
       g2.id AS id2, g2.email AS email2, g2.phone AS phone2
FROM guests g1
JOIN guests g2
  ON LOWER(g1.firstname) = LOWER(g2.firstname)
 AND LOWER(g1.lastname)  = LOWER(g2.lastname)
 AND g1.phone = g2.phone
 AND g1.id < g2.id
ORDER BY g1.id;
""", "ANOMALY: likely duplicate guests (same name + phone, different id/email case)")

run("A8", """
SELECT p.id, p.booking_id, p.amount, p.status,
       b.totalprice
FROM payments p
JOIN bookings b ON b.id = p.booking_id
WHERE p.amount > b.totalprice
  AND p.status = 'captured'
ORDER BY p.id;
""", "ANOMALY: payment amount exceeds booking totalprice (overcharge)")

run("A9", """
SELECT id, booking_id, amount, kind, status, paid_at
FROM payments
WHERE booking_id NOT IN (SELECT id FROM bookings)
ORDER BY id;
""", "ANOMALY: payments referencing a booking_id that does not exist")

run("A10", """
SELECT id, booking_id, amount, kind, status, paid_at
FROM payments p
WHERE (SELECT COUNT(*) FROM payments p2 WHERE p2.booking_id = p.booking_id
       AND p2.status = 'captured' AND p2.kind = 'charge') > 1
ORDER BY booking_id, id;
""", "ANOMALY: bookings with more than one captured charge payment (double-charge)")

run("A11", """
SELECT DISTINCT status FROM bookings ORDER BY status;
""", "ANOMALY: status values — check for case inconsistency")

run("A12", """
SELECT id, guest_id, subject, created_at
FROM messages
WHERE guest_id NOT IN (SELECT id FROM guests)
ORDER BY id;
""", "ANOMALY: messages referencing a guest_id that does not exist in guests table")

run("A13", """
SELECT b.id AS booking_id, b.room_id, b.guest_id,
       b.checkin, b.checkout, b.totalprice,
       b.depositpaid, b.status
FROM bookings b
WHERE b.depositpaid = 1
  AND NOT EXISTS (
      SELECT 1 FROM payments p
      WHERE p.booking_id = b.id AND p.status = 'captured'
  )
ORDER BY b.id;
""", "ANOMALY: bookings with depositpaid=true but no captured payment record")

run("A14", """
SELECT b.id AS booking_id, b.checkin, b.checkout,
       b.totalprice AS booked_price,
       SUM(p.amount) AS total_paid
FROM bookings b
JOIN payments p ON p.booking_id = b.id AND p.status = 'captured'
GROUP BY b.id, b.checkin, b.checkout, b.totalprice
HAVING SUM(p.amount) != b.totalprice
ORDER BY b.id;
""", "ANOMALY: captured payment total does not match booking totalprice")

con.close()

# ── Save evidence ─────────────────────────────────────────────────────────────
(EVIDENCE / "query_outputs.json").write_text(
    json.dumps(results, indent=2, default=str), encoding="utf-8"
)
print(f"\n\nAll query results saved to evidence/sql/query_outputs.json")
print(f"Total queries run: {len(results)}")
