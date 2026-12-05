"""Shared helper: launch browser, capture ui-api traffic with bodies to a log."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"

def make_logger(store):
    def on_response(r):
        url = r.url
        if "/ui-api/" in url or "booking" in url or "room" in url or "auth" in url:
            entry = {"method": r.request.method, "url": url, "status": r.status,
                     "req_body": r.request.post_data, "resp_body": None, "resp_headers": dict(r.headers)}
            try:
                if r.status < 300:
                    entry["resp_body"] = r.text()[:4000]
            except Exception:
                pass
            # strip any token-like values
            for h in ("set-cookie", "authorization", "token"):
                entry["resp_headers"].pop(h, None)
            raw = json.dumps(entry["resp_body"] or "")
            if "token" in raw.lower() or "token" in (entry["req_body"] or "").lower():
                entry["resp_body"] = "[REDACTED: contains token]"
                entry["req_body"] = "[REDACTED: contains token]"
            store.append(entry)
    return on_response

def save(store, name):
    (EV / name).write_text(json.dumps(store, indent=1), encoding="utf-8")
