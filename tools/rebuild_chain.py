"""
Rebuild the Chained Lifecycle folder so every single request is self-contained.
Each request has a pre-request script that:
  1. Fetches a fresh token (synchronous via pm.sendRequest)
  2. Creates a fresh booking if bookingId is missing
This works on Postman Web free plan where test scripts do NOT auto-set variables.
"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
API  = ROOT / "api"
col  = json.loads((API / "collection.json").read_text(encoding="utf-8"))

# ── Pre-request script that runs before EVERY chained request ─────────────────
# It always fetches a fresh token AND fresh bookingId synchronously.
# Using nested callbacks (the only way in Postman sandbox).
SELF_CONTAINED_PREREQ = r"""
// Self-contained: fetch token then booking before every request
pm.sendRequest({
    url: 'https://restful-booker.herokuapp.com/auth',
    method: 'POST',
    header: {'Content-Type': 'application/json', 'Accept': 'application/json'},
    body: {mode: 'raw', raw: JSON.stringify({username: 'admin', password: 'password123'})}
}, function(err, res) {
    if (!err && res.json().token) {
        pm.collectionVariables.set('token', res.json().token);
        pm.environment.set('token', res.json().token);
    }
});
pm.sendRequest({
    url: 'https://restful-booker.herokuapp.com/booking',
    method: 'POST',
    header: {'Content-Type': 'application/json', 'Accept': 'application/json'},
    body: {mode: 'raw', raw: JSON.stringify({
        firstname: 'QAChainTest', lastname: 'AlgohireQA',
        totalprice: 199, depositpaid: true,
        bookingdates: {checkin: '2027-03-01', checkout: '2027-03-03'},
        additionalneeds: 'Breakfast'
    })}
}, function(err, res) {
    if (!err && res.json().bookingid) {
        pm.collectionVariables.set('bookingId', res.json().bookingid);
        pm.environment.set('bookingId', res.json().bookingid);
    }
});
""".strip().splitlines()

# ── Build self-contained requests for the chain ───────────────────────────────
def make_prereq():
    return {
        "listen": "prerequest",
        "script": {"id": str(uuid.uuid4()), "type": "text/javascript",
                   "exec": SELF_CONTAINED_PREREQ}
    }

# ── Rebuild each chain item ───────────────────────────────────────────────────
for folder in col["item"]:
    if folder["name"] != "Chained Lifecycle":
        continue
    for item in folder["item"]:
        # Remove old prerequest events, keep test events
        test_events = [e for e in item.get("event", []) if e.get("listen") == "test"]
        # Add fresh prerequest to ALL chain steps (08-13)
        item["event"] = [make_prereq()] + test_events
        print(f"  Fixed: {item['name']}")

# ── Also set collection variables with known-good defaults ───────────────────
# So the first run has something to work with
for v in col.get("variable", []):
    if v["key"] == "adminPass":
        v["value"] = ""   # keep blank - pulled from env
    if v["key"] == "token":
        v["value"] = ""
    if v["key"] == "bookingId":
        v["value"] = ""

# ── Save ──────────────────────────────────────────────────────────────────────
(API / "collection.json").write_text(
    json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8"
)
size = (API / "collection.json").stat().st_size
print(f"\nSaved: {size:,} bytes")
print("Every chain request now fetches its own token and bookingId before running.")
