"""
Add a collection-level pre-request script that auto-fetches token + bookingId
if they are missing. This makes the chain work even when clicking requests
individually in Postman Web.
"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
API  = ROOT / "api"
col  = json.loads((API / "collection.json").read_text(encoding="utf-8"))

# Collection-level pre-request: auto-auth if token missing
COLLECTION_PREREQ = """
// Auto-fetch token if missing
if (!pm.collectionVariables.get("token")) {
    const authReq = {
        url: pm.collectionVariables.get("baseUrl") + "/auth",
        method: "POST",
        header: {"Content-Type": "application/json"},
        body: {
            mode: "raw",
            raw: JSON.stringify({
                username: pm.collectionVariables.get("adminUser") || "admin",
                password: pm.collectionVariables.get("adminPass") || "password123"
            })
        }
    };
    pm.sendRequest(authReq, function(err, res) {
        if (!err) {
            const body = res.json();
            if (body.token) {
                pm.collectionVariables.set("token", body.token);
                console.log("Auto-fetched token");
            }
        }
    });
}
""".strip().splitlines()

# Pre-request for step 10 (PUT): auto-create booking if bookingId missing
STEP10_PREREQ = """
// Auto-create booking if bookingId is missing
const bid = pm.collectionVariables.get("bookingId");
if (!bid || bid === "" || bid === "undefined") {
    const createReq = {
        url: pm.collectionVariables.get("baseUrl") + "/booking",
        method: "POST",
        header: {"Content-Type": "application/json", "Accept": "application/json"},
        body: {
            mode: "raw",
            raw: JSON.stringify({
                firstname: "QAChainTest",
                lastname: "AlgohireQA",
                totalprice: 199,
                depositpaid: true,
                bookingdates: {checkin: "2027-03-01", checkout: "2027-03-03"},
                additionalneeds: "Breakfast"
            })
        }
    };
    pm.sendRequest(createReq, function(err, res) {
        if (!err) {
            const body = res.json();
            if (body.bookingid) {
                pm.collectionVariables.set("bookingId", body.bookingid);
                console.log("Auto-created booking:", body.bookingid);
            }
        }
    });
}
""".strip().splitlines()

# Add collection-level event
col["event"] = [
    {
        "listen": "prerequest",
        "script": {
            "id": str(uuid.uuid4()),
            "type": "text/javascript",
            "exec": COLLECTION_PREREQ
        }
    }
]

# Add pre-request to requests 10, 11, 12, 13 (all steps that need bookingId)
for folder in col["item"]:
    if folder["name"] == "Chained Lifecycle":
        for item in folder["item"]:
            if any(x in item["name"] for x in ["10 Chain", "11 Chain", "12 Chain", "13 Chain"]):
                # Add or replace prerequest event
                events = [e for e in item.get("event", []) if e.get("listen") != "prerequest"]
                events.insert(0, {
                    "listen": "prerequest",
                    "script": {
                        "id": str(uuid.uuid4()),
                        "type": "text/javascript",
                        "exec": STEP10_PREREQ
                    }
                })
                item["event"] = events
                print(f"Added prerequest to: {item['name']}")

# Save
(API / "collection.json").write_text(
    json.dumps(col, indent=2, ensure_ascii=False), encoding="utf-8"
)
size = (API / "collection.json").stat().st_size
print(f"\ncollection.json updated: {size:,} bytes")
print("Pre-request scripts added — chain will work even when clicking individually.")
