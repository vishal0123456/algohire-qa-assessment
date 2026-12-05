"""
Execute the 7-step chained lifecycle + all negative/edge tests live.
Saves evidence to evidence/api/ as JSON.
Credentials from environment variables only.
"""
import json, os, pathlib, urllib.request, urllib.error, time, re

OUT = pathlib.Path(__file__).resolve().parents[1] / "evidence" / "api"
OUT.mkdir(parents=True, exist_ok=True)

ADMIN_USER = os.environ.get("BWB_API_USER", "admin")
ADMIN_PASS = os.environ.get("BWB_API_PASS", "")
assert ADMIN_PASS, "Set BWB_API_PASS env var"

BASE = "https://restful-booker.herokuapp.com"
results = []

def api(method, path, body=None, headers=None, label=""):
    url = BASE + path
    h = {"Accept": "application/json", "Content-Type": "application/json"}
    if headers:
        h.update(headers)
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    t0 = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=25)
        elapsed = int((time.time() - t0) * 1000)
        resp_body = r.read().decode()
        entry = {"label": label, "method": method, "url": url, "status": r.status,
                 "elapsed_ms": elapsed, "response": resp_body[:2000]}
        results.append(entry)
        print(f"  ✓ {r.status} {method} {path} [{elapsed}ms]")
        return r.status, resp_body
    except urllib.error.HTTPError as e:
        elapsed = int((time.time() - t0) * 1000)
        resp_body = e.read().decode()
        entry = {"label": label, "method": method, "url": url, "status": e.code,
                 "elapsed_ms": elapsed, "response": resp_body[:2000]}
        results.append(entry)
        print(f"  ✗ {e.code} {method} {path} [{elapsed}ms]")
        return e.code, resp_body

print("=" * 60)
print("CHAIN: 7-step booking lifecycle")
print("=" * 60)

# Step 1: Auth
s, b = api("POST", "/auth", {"username": ADMIN_USER, "password": ADMIN_PASS}, label="1. Auth")
assert s == 200, f"Auth failed: {s} {b}"
token = json.loads(b)["token"]
print(f"  Token obtained (redacted)")

# Step 2: Create
s, b = api("POST", "/booking", {
    "firstname": "QAChainTest", "lastname": "AlgohireQA",
    "totalprice": 199, "depositpaid": True,
    "bookingdates": {"checkin": "2027-03-01", "checkout": "2027-03-03"},
    "additionalneeds": "Breakfast"
}, label="2. Create booking")
assert s == 200, f"Create failed: {s}"
booking_id = json.loads(b)["bookingid"]
print(f"  Booking ID: {booking_id}")

# Step 3: Read back
s, b = api("GET", f"/booking/{booking_id}", label="3. Read booking")
assert s == 200
read_data = json.loads(b)
assert read_data["firstname"] == "QAChainTest", "Firstname mismatch"
assert read_data["bookingdates"]["checkin"] == "2027-03-01"

# Step 4: Full update
s, b = api("PUT", f"/booking/{booking_id}", {
    "firstname": "QAUpdatedGuest", "lastname": "AlgohireQA",
    "totalprice": 350, "depositpaid": False,
    "bookingdates": {"checkin": "2027-03-01", "checkout": "2027-03-05"},
    "additionalneeds": "Late checkout"
}, headers={"Cookie": f"token={token}"}, label="4. Full update (PUT)")
assert s == 200
assert json.loads(b)["firstname"] == "QAUpdatedGuest"

# Step 5: Partial update
s, b = api("PATCH", f"/booking/{booking_id}",
    {"firstname": "QAPatchedGuest", "totalprice": 400},
    headers={"Cookie": f"token={token}"}, label="5. Partial update (PATCH)")
assert s == 200
assert json.loads(b)["firstname"] == "QAPatchedGuest"
assert json.loads(b)["totalprice"] == 400
assert json.loads(b)["lastname"] == "AlgohireQA"  # unchanged

# Step 6: Delete
s, b = api("DELETE", f"/booking/{booking_id}",
    headers={"Cookie": f"token={token}"}, label="6. Delete booking")
assert s == 201, f"Delete expected 201, got {s}"

# Step 7: Confirm gone
s, b = api("GET", f"/booking/{booking_id}", label="7. Confirm deleted (expect 404)")
assert s == 404, f"Expected 404 after delete, got {s}"

print("\nAll chain assertions PASSED ✓")

print("\n" + "=" * 60)
print("NEGATIVE & EDGE TESTS")
print("=" * 60)

# N1: Wrong password
s, b = api("POST", "/auth", {"username": "admin", "password": "WRONG"}, label="N1. Wrong password auth")
assert s == 200
assert json.loads(b).get("reason") == "Bad credentials"
print("  N1 assertion: reason='Bad credentials' ✓")

# N2: No Accept header → 418
req_no_accept = urllib.request.Request(f"{BASE}/booking/1", method="GET")
t0 = time.time()
try:
    urllib.request.urlopen(req_no_accept, timeout=20)
except urllib.error.HTTPError as e:
    elapsed = int((time.time()-t0)*1000)
    results.append({"label": "N2. No Accept header", "method": "GET",
                    "url": f"{BASE}/booking/1", "status": e.code,
                    "elapsed_ms": elapsed, "response": e.read().decode()[:200]})
    print(f"  ✓ {e.code} GET /booking/1 no Accept [{elapsed}ms]")
    assert e.code == 418, f"Expected 418, got {e.code}"
    print("  N2 assertion: 418 I'm a Teapot ✓")

# N3: PUT without token → 403
s, b = api("PUT", f"/booking/1", {
    "firstname":"NoToken","lastname":"QA","totalprice":1,"depositpaid":False,
    "bookingdates":{"checkin":"2027-06-01","checkout":"2027-06-02"},"additionalneeds":""
}, label="N3. PUT without token")
assert s == 403
print("  N3 assertion: 403 without token ✓")

# N4: DELETE without token → 403
s, b = api("DELETE", "/booking/1", label="N4. DELETE without token")
assert s == 403
print("  N4 assertion: 403 without token ✓")

# N5: GET non-existent ID
s, b = api("GET", "/booking/9999999", label="N5. GET non-existent ID")
assert s == 404
print("  N5 assertion: 404 non-existent ✓")

# N6: inverted dates — docs say should reject; test what actually happens
s6, b6 = api("POST", "/booking", {
    "firstname": "InvertTest", "lastname": "QANeg",
    "totalprice": 1, "depositpaid": False,
    "bookingdates": {"checkin": "2027-04-10", "checkout": "2027-04-05"}
}, label="N6. Inverted dates (checkout before checkin)")
if s6 == 200:
    inv_id = json.loads(b6)["bookingid"]
    print(f"  DEFECT: inverted dates accepted (bookingid={inv_id}) — cleaning up")
    api("DELETE", f"/booking/{inv_id}", headers={"Cookie": f"token={token}"}, label="N6-cleanup")
else:
    print(f"  API rejected inverted dates: {s6}")

# N7: negative totalprice
s7, b7 = api("POST", "/booking", {
    "firstname": "NegPrice", "lastname": "QAEdge",
    "totalprice": -500, "depositpaid": False,
    "bookingdates": {"checkin": "2027-05-01", "checkout": "2027-05-02"}
}, label="N7. Negative totalprice")
if s7 == 200:
    neg_id = json.loads(b7)["bookingid"]
    print(f"  DEFECT: negative price accepted (bookingid={neg_id}) — cleaning up")
    api("DELETE", f"/booking/{neg_id}", headers={"Cookie": f"token={token}"}, label="N7-cleanup")
else:
    print(f"  API rejected negative price: {s7}")

# N8: 500-char firstname
s8, b8 = api("POST", "/booking", {
    "firstname": "A"*500, "lastname": "LongQA",
    "totalprice": 1, "depositpaid": False,
    "bookingdates": {"checkin": "2027-08-01", "checkout": "2027-08-02"}
}, label="N8. 500-char firstname")
if s8 == 200:
    long_id = json.loads(b8)["bookingid"]
    print(f"  API accepted 500-char firstname (bookingid={long_id}) — cleaning up")
    api("DELETE", f"/booking/{long_id}", headers={"Cookie": f"token={token}"}, label="N8-cleanup")

# Redact tokens from evidence before saving
raw = json.dumps(results)
# replace any actual token values (alphanumeric 10+ chars in token fields)
raw = re.sub(r'("token"\s*:\s*")[^"]{5,}(")', r'\1[REDACTED]\2', raw)
# also remove from Cookie headers
raw = re.sub(r'token=[a-f0-9]{5,}', 'token=[REDACTED]', raw)
(OUT / "api-chain-evidence.json").write_text(raw, encoding="utf-8")
print(f"\nEvidence saved: evidence/api/api-chain-evidence.json ({len(results)} entries)")
