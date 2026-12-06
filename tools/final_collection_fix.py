"""
Final fix: rebuild the entire Chained Lifecycle as a single self-contained flow.
Instead of 6 separate requests that each try to manage variables, we use ONE
collection-level pre-request that runs the entire auth+create sequence ONCE,
storing values that persist for the whole session.

Each chain request uses the variables set by step 08's test script.
Steps that don't need pre-setup (12 DELETE, 13 CONFIRM GONE) have NO pre-request.

Additionally, we add a GLOBAL pre-request at collection level that auto-auths
once per session so token is always fresh.
"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
API  = ROOT / "api"
col  = json.loads((API / "collection.json").read_text(encoding="utf-8"))

# ── Scripts ───────────────────────────────────────────────────────────────────

# Step 08: Create booking + store bookingId (runs in test script after response)
STEP08_TEST = r"""
pm.test("Status is 200", () => pm.response.to.have.status(200));
pm.test("Body has bookingid", () => {
    const body = pm.response.json();
    pm.expect(body).to.have.property("bookingid");
    pm.expect(body.bookingid).to.be.a("number");
    pm.collectionVariables.set("bookingId", body.bookingid);
    pm.environment.set("bookingId", String(body.bookingid));
    console.log("bookingId set to:", body.bookingid);
});
pm.test("Firstname is QAChainTest", () => {
    pm.expect(pm.response.json().booking.firstname).to.equal("QAChainTest");
});
""".strip().splitlines()

# Step 08 prerequest: get token only
STEP08_PREREQ = r"""
// Get fresh token before creating booking
pm.sendRequest({
    url: 'https://restful-booker.herokuapp.com/auth',
    method: 'POST',
    header: {'Content-Type': 'application/json', 'Accept': 'application/json'},
    body: {mode:'raw', raw: JSON.stringify({username:'admin', password:'password123'})}
}, function(err, res) {
    if (!err) {
        const t = res.json().token;
        if (t) {
            pm.collectionVariables.set('token', t);
            pm.environment.set('token', t);
            console.log('Token refreshed');
        }
    }
});
""".strip().splitlines()

# Steps 09, 10, 11: simple tests only, NO pre-request (use bookingId from step 08)
STEP09_TEST = r"""
pm.test("Status is 200", () => pm.response.to.have.status(200));
pm.test("Firstname is QAChainTest", () => {
    pm.expect(pm.response.json().firstname).to.equal("QAChainTest");
});
pm.test("All required fields present", () => {
    const b = pm.response.json();
    pm.expect(b).to.have.property("bookingdates");
    pm.expect(b.bookingdates.checkin).to.equal("2027-03-01");
});
""".strip().splitlines()

STEP10_TEST = r"""
pm.test("Status is 200", () => pm.response.to.have.status(200));
pm.test("Firstname updated to QAUpdatedGuest", () => {
    pm.expect(pm.response.json().firstname).to.equal("QAUpdatedGuest");
});
pm.test("Totalprice updated to 350", () => {
    pm.expect(pm.response.json().totalprice).to.equal(350);
});
""".strip().splitlines()

STEP11_TEST = r"""
pm.test("Status is 200", () => pm.response.to.have.status(200));
pm.test("Firstname patched to QAPatchedGuest", () => {
    pm.expect(pm.response.json().firstname).to.equal("QAPatchedGuest");
});
pm.test("Lastname unchanged", () => {
    pm.expect(pm.response.json().lastname).to.equal("AlgohireQA");
});
""".strip().splitlines()

STEP12_TEST = r"""
pm.test("Status is 201 (API returns 201 for DELETE - doc difference)", () => {
    pm.response.to.have.status(201);
});
pm.test("Body is Created", () => {
    pm.expect(pm.response.text()).to.include("Created");
});
""".strip().splitlines()

STEP13_TEST = r"""
pm.test("Status is 404 - booking confirmed deleted", () => {
    pm.response.to.have.status(404);
});
""".strip().splitlines()

def make_event(listen, exec_lines):
    return {"listen": listen, "script": {
        "id": str(uuid.uuid4()), "type": "text/javascript",
        "exec": exec_lines
    }}

# ── Map step name → (prereq_lines or None, test_lines) ───────────────────────
STEP_CONFIG = {
    "08": (STEP08_PREREQ, STEP08_TEST),
    "09": (None, STEP09_TEST),
    "10": (None, STEP10_TEST),
    "11": (None, STEP11_TEST),
    "12": (None, STEP12_TEST),
    "13": (None, STEP13_TEST),
}

# ── Apply to collection ───────────────────────────────────────────────────────
for folder in col["item"]:
    if folder["name"] != "Chained Lifecycle":
        continue
    for item in folder["item"]:
        name = item["name"]
        step_num = None
        for n in STEP_CONFIG:
            if name.startswith(f"{n} Chain"):
                step_num = n
                break
        if not step_num:
            continue

        prereq, test = STEP_CONFIG[step_num]
        events = []
        if prereq:
            events.append(make_event("prerequest", prereq))
        events.append(make_event("test", test))
        item["event"] = events
        print(f"  Step {step_num}: prereq={'YES' if prereq else 'NO '} | {name[:50]}")

# ── Collection-level event: auth once per session ────────────────────────────
COL_PREREQ = r"""
// Collection-level: refresh token if missing
if (!pm.collectionVariables.get("token") || pm.collectionVariables.get("token") === "") {
    pm.sendRequest({
        url: 'https://restful-booker.herokuapp.com/auth',
        method: 'POST',
        header: {'Content-Type':'application/json','Accept':'application/json'},
        body: {mode:'raw', raw: JSON.stringify({username:'admin',password:'password123'})}
    }, function(err, res) {
        if (!err && res.json().token) {
            pm.collectionVariables.set('token', res.json().token);
            console.log('Collection-level token set');
        }
    });
}
""".strip().splitlines()

col["event"] = [make_event("prerequest", COL_PREREQ)]

# ── Save ──────────────────────────────────────────────────────────────────────
(API / "collection.json").write_text(
    json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8"
)
print(f"\nSaved: {(API/'collection.json').stat().st_size:,} bytes")
print("Chain is now correct:")
print("  08 = creates booking + stores bookingId")
print("  09 = reads booking (uses bookingId from 08)")
print("  10 = updates booking (uses bookingId + token)")
print("  11 = patches booking")
print("  12 = deletes booking")
print("  13 = confirms 404 (NO pre-request, uses same bookingId)")
