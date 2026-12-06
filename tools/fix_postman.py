"""
Convert collection.json to Postman v2.1 format that works in Postman v11.
Fix environment.json to remove unrecognized fields.
Both files are written to api/ and also to a postman/ subfolder for convenience.
"""
import json, pathlib, uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
API  = ROOT / "api"

# ── Read existing collection ──────────────────────────────────────────────────
col = json.loads((API / "collection.json").read_text(encoding="utf-8"))

# ── Rebuild every request item cleanly ───────────────────────────────────────
def clean_url(raw_url: str) -> dict:
    """Convert a raw URL string with {{vars}} into Postman v2.1 url object."""
    # strip baseUrl prefix
    path_part = raw_url.replace("{{baseUrl}}/", "").replace("{{baseUrl}}", "")
    segments  = [s for s in path_part.split("/") if s]
    return {
        "raw":      raw_url,
        "host":     ["{{baseUrl}}"],
        "path":     segments if segments else [""]
    }

def clean_item(item: dict) -> dict:
    """Return a clean v2.1 request item."""
    req = item.get("request", {})

    # headers — must be list of {key, value}
    headers = []
    for h in (req.get("header") or []):
        if isinstance(h, dict) and "key" in h:
            headers.append({"key": h["key"], "value": h.get("value","")})

    # url
    raw_url = ""
    if isinstance(req.get("url"), dict):
        raw_url = req["url"].get("raw","")
    elif isinstance(req.get("url"), str):
        raw_url = req["url"]
    url_obj = clean_url(raw_url) if raw_url else {"raw":"","host":[""],"path":[""]}

    # body
    body = None
    if req.get("body"):
        body = {
            "mode":    req["body"].get("mode","raw"),
            "raw":     req["body"].get("raw",""),
            "options": {"raw": {"language": "json"}}
        }

    # test script
    exec_lines = []
    for ev in (item.get("event") or []):
        if ev.get("listen") == "test":
            script = ev.get("script", {})
            lines  = script.get("exec", [])
            if isinstance(lines, list):
                exec_lines = lines
            elif isinstance(lines, str):
                exec_lines = lines.splitlines()

    built = {
        "name": item.get("name",""),
        "request": {
            "method":  req.get("method","GET"),
            "header":  headers,
            "url":     url_obj,
        },
        "response": [],
        "event": [
            {
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": exec_lines or ["// no assertions"]
                }
            }
        ]
    }
    if body:
        built["request"]["body"] = body
    if req.get("description"):
        built["request"]["description"] = req["description"]
    return built

def clean_folder(folder: dict) -> dict:
    return {
        "name": folder.get("name",""),
        "item": [clean_item(r) for r in folder.get("item", [])]
    }

# ── Build clean collection ────────────────────────────────────────────────────
clean_col = {
    "info": {
        "_postman_id": str(uuid.uuid4()),
        "name":   col["info"]["name"],
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        "description": col["info"].get("description","")
    },
    "item": [clean_folder(f) for f in col["item"]],
    "variable": [
        {"key":"baseUrl",   "value":"https://restful-booker.herokuapp.com","type":"string"},
        {"key":"adminUser", "value":"admin",  "type":"string"},
        {"key":"adminPass", "value":"",       "type":"string"},
        {"key":"token",     "value":"",       "type":"string"},
        {"key":"bookingId", "value":"",       "type":"string"},
        {"key":"longNameBookingId",       "value":"","type":"string"},
        {"key":"specialCharBookingId",    "value":"","type":"string"},
        {"key":"invertedDatesBookingId2", "value":"","type":"string"},
        {"key":"negPriceBookingId",       "value":"","type":"string"},
        {"key":"invertedDateBookingId",   "value":"","type":"string"},
    ]
}

# count requests
total = sum(len(f["item"]) for f in clean_col["item"])
print(f"Requests in clean collection: {total}")

# write back
out = API / "collection.json"
out.write_text(json.dumps(clean_col, indent=2), encoding="utf-8")
print(f"Saved: {out}")

# ── Fix environment.json ──────────────────────────────────────────────────────
clean_env = {
    "id":   str(uuid.uuid4()),
    "name": "Restful-Booker — QA Assessment",
    "values": [
        {"key":"baseUrl",   "value":"https://restful-booker.herokuapp.com","enabled":True, "type":"default"},
        {"key":"adminUser", "value":"admin",  "enabled":True, "type":"default"},
        {"key":"adminPass", "value":"",       "enabled":True, "type":"secret"},
        {"key":"token",     "value":"",       "enabled":True, "type":"secret"},
        {"key":"bookingId", "value":"",       "enabled":True, "type":"default"},
        {"key":"longNameBookingId",       "value":"","enabled":True,"type":"default"},
        {"key":"specialCharBookingId",    "value":"","enabled":True,"type":"default"},
        {"key":"invertedDatesBookingId2", "value":"","enabled":True,"type":"default"},
        {"key":"negPriceBookingId",       "value":"","enabled":True,"type":"default"},
        {"key":"invertedDateBookingId",   "value":"","enabled":True,"type":"default"},
    ],
    "_postman_variable_scope": "environment"
}

env_out = API / "environment.json"
env_out.write_text(json.dumps(clean_env, indent=2), encoding="utf-8")
print(f"Saved: {env_out}")
print("Done — both files are clean for Postman v11.")
