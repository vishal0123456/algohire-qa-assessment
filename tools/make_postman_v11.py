"""
Postman v11 (the new desktop app) uses a workspace-file format.
This script writes collection.json in a format Postman v11 accepts
without any upgrade prompt.
Key difference: Postman v11 wants the schema URL to be exactly
  https://schema.getpostman.com/json/collection/v2.1.0/collection.json
AND requires no extra top-level keys it doesn't recognise.
"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
API  = ROOT / "api"

col  = json.loads((API / "collection.json").read_text(encoding="utf-8"))

# ── Rebuild every request with strict v2.1 structure ─────────────────────────
def make_url(raw: str) -> dict:
    path_part = raw.replace("{{baseUrl}}/","").replace("{{baseUrl}}","")
    segs = [s for s in path_part.split("/") if s]
    return {
        "raw":  raw,
        "host": ["{{baseUrl}}"],
        "path": segs or [""]
    }

def make_request(item: dict) -> dict:
    req = item.get("request", {})

    # headers
    hdrs = []
    for h in (req.get("header") or []):
        if isinstance(h, dict) and h.get("key"):
            hdrs.append({"key": h["key"], "value": h.get("value",""), "type":"text"})

    # url
    raw_url = ""
    if isinstance(req.get("url"), dict):
        raw_url = req["url"].get("raw","")
    elif isinstance(req.get("url"), str):
        raw_url = req["url"]

    # body
    body_obj = None
    if req.get("body") and req["body"].get("raw"):
        body_obj = {
            "mode": "raw",
            "raw":  req["body"]["raw"],
            "options": {"raw": {"language": "json"}}
        }

    # test events
    exec_lines = []
    for ev in (item.get("event") or []):
        if ev.get("listen") == "test":
            lines = ev.get("script",{}).get("exec",[])
            exec_lines = lines if isinstance(lines, list) else lines.splitlines()

    r = {
        "name": item.get("name",""),
        "request": {
            "method":  req.get("method","GET"),
            "header":  hdrs,
            "url":     make_url(raw_url),
        },
        "response": [],
        "event": [{
            "listen": "test",
            "script": {
                "id":   str(uuid.uuid4()),
                "type": "text/javascript",
                "exec": exec_lines or ["// no assertions"]
            }
        }],
        "_postman_id": str(uuid.uuid4())
    }
    if body_obj:
        r["request"]["body"] = body_obj
    if req.get("description"):
        r["request"]["description"] = req["description"]
    return r

def make_folder(folder: dict) -> dict:
    return {
        "name":         folder.get("name",""),
        "item":         [make_request(r) for r in folder.get("item",[])],
        "_postman_id":  str(uuid.uuid4()),
        "description":  ""
    }

# ── Build final collection ────────────────────────────────────────────────────
final = {
    "info": {
        "_postman_id": str(uuid.uuid4()),
        "name":   "Algohire QA \u2014 Restful-Booker API Tests",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        "description": (
            "QA assessment collection. 28 requests covering auth, full CRUD "
            "chained lifecycle (7 steps), negative/edge cases, permissions "
            "and website-vs-API comparison. Run request 02 first to get token."
        )
    },
    "item": [make_folder(f) for f in col["item"]],
    "variable": [
        {"id": str(uuid.uuid4()), "key": "baseUrl",
         "value": "https://restful-booker.herokuapp.com", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "adminUser",
         "value": "admin", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "adminPass",
         "value": "", "type": "string",
         "description": "Set in environment Current Value — do not commit"},
        {"id": str(uuid.uuid4()), "key": "token",
         "value": "", "type": "string",
         "description": "Auto-populated by request 02"},
        {"id": str(uuid.uuid4()), "key": "bookingId",
         "value": "", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "longNameBookingId",
         "value": "", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "specialCharBookingId",
         "value": "", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "invertedDatesBookingId2",
         "value": "", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "negPriceBookingId",
         "value": "", "type": "string"},
        {"id": str(uuid.uuid4()), "key": "invertedDateBookingId",
         "value": "", "type": "string"},
    ]
}

out = API / "collection.json"
out.write_text(json.dumps(final, indent=2, ensure_ascii=False), encoding="utf-8")

# Verify
raw = out.read_text(encoding="utf-8")
total = sum(len(f["item"]) for f in final["item"])
assert "v2.1.0" in raw
assert "v2.0.0" not in raw
assert total == 28
print(f"collection.json rebuilt: {total} requests, schema v2.1.0, {out.stat().st_size:,} bytes")
print("No legacy fields. Ready for Postman v11.")
