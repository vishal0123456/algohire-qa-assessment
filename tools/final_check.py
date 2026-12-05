"""Final pre-submission validation — checks every deliverable requirement."""
import pathlib, json, re, csv, sys

ROOT   = pathlib.Path(__file__).resolve().parents[1]
ERRORS = []
PASSES = []

def ok(msg):  PASSES.append(msg);  print(f"  ✓  {msg}")
def err(msg): ERRORS.append(msg);  print(f"  ✗  {msg}")

# ── 1. README.md ──────────────────────────────────────────────────────────────
print("\n[1] README.md")
readme = ROOT / "README.md"
if readme.exists():
    text = readme.read_text(encoding="utf-8")
    ok("README.md exists")
    if "INSERT YOUR" in text:
        err("README: video link placeholder not replaced — add your link before submitting")
    else:
        ok("README: video link present")
    for kw in ["scope","environment","AI tools","report.pdf","test-cases","collection.json","queries.sql","evidence","automation"]:
        if kw.lower() in text.lower():
            ok(f"README mentions '{kw}'")
        else:
            err(f"README missing mention of '{kw}'")
else:
    err("README.md missing")

# ── 2. report/report.pdf ──────────────────────────────────────────────────────
print("\n[2] report/report.pdf")
pdf = ROOT / "report" / "report.pdf"
if pdf.exists():
    size = pdf.stat().st_size
    ok(f"report.pdf exists ({size:,} bytes)")
    if size < 10_000:
        err("report.pdf suspiciously small — check generation")
else:
    err("report/report.pdf MISSING")

# ── 3. test-cases/test-cases.xlsx & .csv ─────────────────────────────────────
print("\n[3] test-cases/")
for fname in ["test-cases.xlsx", "test-cases.csv"]:
    f = ROOT / "test-cases" / fname
    if f.exists(): ok(f"{fname} exists ({f.stat().st_size:,} bytes)")
    else:          err(f"{fname} MISSING")

csv_path = ROOT / "test-cases" / "test-cases.csv"
if csv_path.exists():
    rows = list(csv.reader(csv_path.open(encoding="utf-8")))
    count = len(rows) - 1
    if count == 35: ok(f"CSV has exactly 35 test cases")
    else:            err(f"CSV has {count} test cases (expected 35)")
    # Layer counts
    from collections import Counter
    layers = Counter(r[9] for r in rows[1:])
    expected = {"UI":5,"UX":5,"Functional":12,"Negative/Edge":7,"Integration":3,"Non-functional":3}
    for k,v in expected.items():
        if layers[k]==v: ok(f"Layer {k}: {v}")
        else:            err(f"Layer {k}: expected {v}, got {layers[k]}")
    autos = [r[0] for r in rows[1:] if r[10]=="Yes"]
    if len(autos)==8: ok(f"8 automation candidates: {autos}")
    else:             err(f"Automation candidates: {len(autos)} (expected 8)")

# ── 4. api/collection.json ────────────────────────────────────────────────────
print("\n[4] api/")
col_path = ROOT / "api" / "collection.json"
env_path = ROOT / "api" / "environment.json"
if col_path.exists():
    col = json.loads(col_path.read_text(encoding="utf-8"))
    total_req = sum(len(f["item"]) for f in col["item"])
    if total_req >= 20: ok(f"Collection has {total_req} requests (≥20)")
    else:               err(f"Collection has {total_req} requests (need ≥20)")
    # Check no live token
    raw = col_path.read_text(encoding="utf-8")
    hits = re.findall(r'"token"\s*:\s*"[a-f0-9]{8,}"', raw)
    if hits: err(f"Hardcoded token found in collection: {hits}")
    else:    ok("No hardcoded tokens in collection")
    # Check chained flow folder
    chain = [f for f in col["item"] if "Chain" in f["name"]]
    if chain and len(chain[0]["item"]) >= 6:
        ok(f"Chained lifecycle folder has {len(chain[0]['item'])} steps (≥6)")
    else:
        err("Chained lifecycle folder missing or has <6 steps")
else:
    err("api/collection.json MISSING")

if env_path.exists():
    env = json.loads(env_path.read_text(encoding="utf-8"))
    secrets_blank = all(
        v.get("value","") == "" for v in env["values"]
        if v["key"] in ("adminPass","token")
    )
    if secrets_blank: ok("Environment file: secrets are blank")
    else:             err("Environment file: secrets NOT blank — do not commit!")
else:
    err("api/environment.json MISSING")

# ── 5. sql/queries.sql ────────────────────────────────────────────────────────
print("\n[5] sql/")
sql_path = ROOT / "sql" / "queries.sql"
if sql_path.exists():
    sql = sql_path.read_text(encoding="utf-8")
    ok(f"queries.sql exists ({len(sql):,} chars)")
    for section in ["Q1","Q2","Q3","Q4","A1","A10","SECTION 3","SECTION 4"]:
        if section in sql: ok(f"Section {section} present")
        else:              err(f"Section {section} MISSING")
    for bad in ["password123","password"]:
        if bad in sql: err(f"Credential '{bad}' found in SQL file!")
    ok("No credentials in SQL file")
else:
    err("sql/queries.sql MISSING")

# ── 6. evidence/ ──────────────────────────────────────────────────────────────
print("\n[6] evidence/")
ev_root = ROOT / "evidence"
ev_files = list(ev_root.rglob("*.*"))
ok(f"evidence/ contains {len(ev_files)} files")
for required in ["evidence/INDEX.md","evidence/api/api-chain-evidence.json","evidence/sql/query_outputs.json"]:
    p = ROOT / required
    if p.exists(): ok(f"{required} present")
    else:          err(f"{required} MISSING")

# ── 7. automation/ ────────────────────────────────────────────────────────────
print("\n[7] automation/")
for fname in ["conftest.py","test_tc29_admin_login.py","test_tc12_booking_creation.py",
              "test_tc06_booking_validation.py","README.md"]:
    p = ROOT / "automation" / fname
    if p.exists(): ok(f"automation/{fname} present")
    else:          err(f"automation/{fname} MISSING")

# Check no hardcoded passwords
for f in (ROOT / "automation").glob("*.py"):
    content = f.read_text(encoding="utf-8")
    # Only flag hardcoded literal credential values, not the word 'password'
    for secret in ["= \"password123\"", "= 'password123'", "= \"password\"", "= 'password'"]:
        if secret in content:
            err(f"{f.name}: hardcoded credential '{secret}' found!")
ok("No hardcoded credentials in automation scripts")

# ── 8. No tokens in any committed file ───────────────────────────────────────
print("\n[8] Secret scan")
token_re = re.compile(r'\btoken\s*[:=]\s*["\']?[a-f0-9]{10,}["\']?', re.IGNORECASE)
for f in ROOT.rglob("*.*"):
    if any(skip in str(f) for skip in [".git", "__pycache__", ".pytest_cache",
                                        "node_modules", ".venv", "venv"]):
        continue
    if f.suffix in (".png",".xlsx",".pdf",".jpg",".pyc"):
        continue
    try:
        text = f.read_text(encoding="utf-8", errors="ignore")
        hits = token_re.findall(text)
        if hits:
            err(f"Potential token in {f.relative_to(ROOT)}: {hits[0][:50]}")
    except Exception:
        pass
if not any("token" in e.lower() for e in ERRORS):
    ok("No token values found in text files")

# ── Summary ───────────────────────────────────────────────────────────────────
print(f"\n{'='*55}")
print(f"PASSED: {len(PASSES)}   FAILED: {len(ERRORS)}")
if ERRORS:
    print("\nIssues to fix before submitting:")
    for e in ERRORS:
        print(f"  → {e}")
else:
    print("All checks passed — ready to submit!")
print("="*55)
sys.exit(1 if ERRORS else 0)
