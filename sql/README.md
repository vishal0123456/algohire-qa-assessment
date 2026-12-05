# SQL Data Verification — README

## How to run

**On dbfiddle.uk (PostgreSQL):**
1. Go to https://dbfiddle.uk and select **PostgreSQL 15** (or any version ≥ 12).
2. Paste the full contents of `queries.sql`.
3. Run. All queries execute without errors.

**Locally (SQLite):**
The Q4 query has a SQLite-compatible alternative in comments (uses `julianday()` instead of `LEAST`/`GREATEST`).
Run `python tools/run_sql.py` from the repo root — outputs go to `evidence/sql/query_outputs.json`.

## File layout

```
sql/
  queries.sql          ← deliverable: all required queries + full audit
evidence/sql/
  query_outputs.json   ← all 18 query results as JSON (local execution)
```

## Summary of anomalies found (14 audit queries)

| ID | Anomaly | Rows affected |
|---|---|---|
| A1 | Checkout ≤ checkin (inverted/same-day dates) | bookings 3, 4 |
| A2 | Booking references non-existent room_id | booking 6 (room_id=9) |
| A3 | Booking references non-existent guest_id | booking 7 (guest_id=42) |
| A4 | Room with NULL or zero price_per_night | rooms 5 (NULL), 7 (0) |
| A5 | Duplicate room_number | rooms 1 and 6 both "101" |
| A6 | Malformed email (no @) | guest 5 (fatima.khanexample.com) |
| A7 | Likely duplicate guest (same name + phone) | guests 1 and 4 |
| A8 | Payment amount > booking totalprice (overcharge) | payment 5 (£25k vs £21k) |
| A9 | Payment references non-existent booking_id | payment 7 (booking_id=15) |
| A10 | Double captured charge on same booking | payments 2+3 on booking 2 |
| A11 | Status case inconsistency ('Confirmed' vs 'confirmed') | booking 8 |
| A12 | Message references non-existent guest_id | message 3 (guest_id=99) |
| A13 | depositpaid=true with no captured payment | bookings 7, 11 |
| A14 | Captured payment total ≠ booking totalprice | bookings 2, 8 |
