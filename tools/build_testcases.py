"""Build test-cases/test-cases.xlsx with exactly 35 test cases matching required layer counts.
Layer counts: UI=5, UX=5, Functional=12, Negative/Edge=7, Integration=3, Non-functional=3 = 35"""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = pathlib.Path(__file__).resolve().parents[1] / "test-cases"
OUT.mkdir(exist_ok=True)

# ── Columns ──────────────────────────────────────────────────────────────────
COLS = ["ID","Area","Title","Preconditions","Steps",
        "Test Data","Expected Result","Priority","Type","Layer",
        "Automate?","Automation Reason"]

# ── Test cases ────────────────────────────────────────────────────────────────
# Format: (id, area, title, preconditions, steps, test_data, expected, priority, type, layer, automate, reason)
TC = [
  # ── UI (5) ──────────────────────────────────────────────────────────────────
  ("TC-01","UI","Home page loads with hero, nav, availability widget, rooms, map and footer",
   "Site is accessible","1. Navigate to https://automationintesting.online/\n2. Wait for network idle\n3. Verify all sections present",
   "URL: https://automationintesting.online/","Page renders: hero banner with Book Now button, top nav (Rooms/Booking/Amenities/Location/Contact/Admin), availability widget with Check-In/Check-Out inputs and Check Availability button, Rooms section, map, Contact section, footer with version string","P1","Positive","UI",
   "No","Covered structurally by TC-04 and TC-11; individual section checks add more signal"),

  ("TC-02","UI","Availability widget date inputs accept DD/MM/YYYY format and render correctly",
   "Home page loaded","1. Click Check-In input\n2. Enter '15/12/2026'\n3. Click Check-Out input\n4. Enter '17/12/2026'\n5. Observe displayed values",
   "Check-In: 15/12/2026, Check-Out: 17/12/2026","Both inputs display the entered dates without reformatting or clearing","P2","Positive","UI",
   "No","Format display is cosmetic; more value in functional availability tests"),

  ("TC-03","UI","Room cards on home page show name, price, features and Book Now link",
   "At least one room exists in admin","1. Navigate to home page\n2. Scroll to Rooms section\n3. Inspect each visible room card",
   "Any room configured in admin","Each card shows: room type, feature icons, price (£X per night), Book Now link; no broken-image icon replaces photo","P2","Positive","UI",
   "No","Image defect (BUG-03) already documented; card content covered by functional TC"),

  ("TC-04","UI","Reservation page renders room details, availability calendar and price summary",
   "Room 1 exists; check-in 2027-01-05, check-out 2027-01-07","1. Navigate to /reservation/1?checkin=2027-01-05&checkout=2027-01-07\n2. Inspect page sections",
   "Room 1, 2 nights","Page shows: room name and type, accessibility label, max-guest count, description, features, check-in/out policy, calendar for the month, price summary (nightly rate × nights + cleaning fee + service fee = total), Reserve Now button","P1","Positive","UI",
   "Yes","Core guest journey entry point; regression-critical"),

  ("TC-05","UI","Admin rooms list table renders all columns: Room #, Type, Accessible, Price, Room details",
   "Logged in as admin","1. Navigate to /admin/rooms\n2. Inspect table header and at least one data row",
   "Admin credentials from environment","Table header contains: Room #, Type, Accessible, Price, Room details columns; at least one data row is visible","P2","Positive","UI",
   "No","Content is shared-environment data; login automation covers more value"),

  # ── UX (5) ──────────────────────────────────────────────────────────────────
  ("TC-06","UX","Booking form shows field-level validation errors inline on empty submit",
   "Reservation page open, Reserve Now clicked (form visible)","1. Open /reservation/1?checkin=2027-01-05&checkout=2027-01-07\n2. Click Reserve Now\n3. Click Reserve Now again without filling any field\n4. Observe error display",
   "All fields empty","Error messages appear adjacent to each blank field: 'must not be empty' (firstname, lastname), 'must be a well-formed email address' (email), 'size must be between 11 and 21' (phone)","P1","Negative","UX",
   "Yes","Validates all 4 field errors in one test; runs on every build"),

  ("TC-07","UX","Booking confirmation screen displays booking reference or ID after successful reservation",
   "Room available for chosen dates","1. Open reservation page for available room and dates\n2. Fill: firstname=TestGuest, lastname=QASynth, email=testguest@mailtest.example, phone=07700900001\n3. Click Reserve Now\n4. Observe confirmation screen",
   "firstname=TestGuest, lastname=QASynth, email=testguest@mailtest.example, phone=07700900001","Confirmation screen shows booking reference number or ID that the guest can use to identify their booking. [KNOWN DEFECT BUG-02: currently no reference shown]","P2","Negative","UX",
   "No","Bug-documenting test; automate only after fix"),

  ("TC-08","UX","Contact form success message is shown after valid submission",
   "Home page loaded","1. Scroll to Contact section\n2. Fill name=ContactTest, email=contact@mailtest.example, phone=07700900020, subject='QA Test Subject', message='Synthetic test message for QA purposes only.'\n3. Click Submit\n4. Observe feedback",
   "name=ContactTest, email=contact@mailtest.example, phone=07700900020, subject='QA Test Subject', message (21+ chars)","Success message displayed immediately after submit (e.g. 'Thanks for getting in touch ContactTest!'); form is cleared or replaced","P1","Positive","UX",
   "Yes","Happy-path UX gate; fast and deterministic"),

  ("TC-09","UX","Availability widget shows meaningful error when checkout is before check-in",
   "Home page loaded","1. Enter Check-In: 17/12/2026\n2. Enter Check-Out: 15/12/2026\n3. Click Check Availability\n4. Observe result",
   "Check-In: 17/12/2026, Check-Out: 15/12/2026","An inline error message explains that checkout must be after check-in; no rooms are displayed. [KNOWN DEFECT BUG-01: currently rooms are shown with no error]","P2","Negative","UX",
   "No","Bug-documenting test; automate after fix"),

  ("TC-10","UX","Admin room creation shows specific field-level error when room number is missing",
   "Logged in as admin, on /admin/rooms","1. Click Create\n2. Leave Room # empty\n3. Fill Type=Single, Accessible=false, Price=100\n4. Click Create\n5. Observe error",
   "roomName=empty, type=Single, accessible=false, price=100","Error message identifies the Room # field specifically (e.g. 'Room number is required'). [KNOWN DEFECT BUG-06: currently shows generic 'Failed to create room']","P3","Negative","UX",
   "No","Bug-documenting test; value is in defect tracking"),

  # ── Functional (12) ──────────────────────────────────────────────────────────
  ("TC-11","Functional","Check availability returns rooms for valid future date range",
   "Home page loaded; at least one room configured in admin","1. Enter Check-In: 2027-01-10\n2. Enter Check-Out: 2027-01-12\n3. Click Check Availability\n4. Observe room list",
   "Check-In: 2027-01-10, Check-Out: 2027-01-12","At least one room card is displayed with a Book Now / View Details link; availability widget does not show an error","P1","Positive","Functional",
   "No","Covered end-to-end by TC-12 (booking flow includes availability step)"),

  ("TC-12","Functional","Successful booking creates a confirmed record (API POST 201)",
   "Room 1 available for 2027-01-05 to 2027-01-07","1. Navigate to /reservation/1?checkin=2027-01-05&checkout=2027-01-07\n2. Click Reserve Now\n3. Fill firstname=BookTest, lastname=QAFunctional, email=book.test@mailtest.example, phone=07700900050\n4. Click Reserve Now\n5. Observe UI and check network response",
   "firstname=BookTest, lastname=QAFunctional, email=book.test@mailtest.example, phone=07700900050","UI shows 'Booking Confirmed'; network log shows POST /ui-api/booking → 201 with bookingid in response body","P0","Positive","Functional",
   "Yes","P0 — most critical functional test; automated in bonus suite"),

  ("TC-13","Functional","Booked dates are marked Unavailable on the room calendar",
   "A booking exists for room 1 on 2027-01-05 to 2027-01-07","1. Navigate to /reservation/1?checkin=2027-01-01&checkout=2027-01-31\n2. Observe calendar for January 2027",
   "Existing booking: 2027-01-05 to 2027-01-07","Calendar days 5, 6 are marked Unavailable; day 7 (checkout) is available","P1","Positive","Functional",
   "No","Calendar state depends on shared environment; flaky without own booking setup"),

  ("TC-14","Functional","Price summary on reservation page calculates correctly",
   "Room with known price (e.g. room 1 at £100/night)","1. Navigate to /reservation/1?checkin=2027-01-05&checkout=2027-01-07\n2. Read price summary section",
   "Room price £100/night, 2 nights, cleaning fee £25, service fee £15","Price summary shows: £100 × 2 nights = £200, cleaning fee £25, service fee £15, total £240","P1","Positive","Functional",
   "Yes","Deterministic calculation; regression-critical for guest trust"),

  ("TC-15","Functional","Admin can create a new room with all required fields",
   "Logged in as admin","1. Navigate to /admin/rooms\n2. Click Create\n3. Fill roomName=998, type=Double, accessible=true, price=180\n4. Check WiFi and Safe\n5. Click Create\n6. Verify room appears in list",
   "roomName=998, type=Double, accessible=true, price=180, features=[WiFi,Safe]","New room 998 appears in the rooms table with correct type, accessible=true, price 180, features WiFi and Safe","P1","Positive","Functional",
   "No","Admin CRUD; shared environment makes cleanup hard; better as manual test"),

  ("TC-16","Functional","Contact form message appears in admin messages inbox",
   "Home page loaded; logged into admin in a second tab","1. Submit contact form: name=InboxTest, email=inbox@mailtest.example, phone=07700900060, subject='Inbox check', message='Verifying message delivery to admin inbox.'\n2. Navigate to /admin/message\n3. Confirm message appears",
   "name=InboxTest, subject='Inbox check'","Message from InboxTest with subject 'Inbox check' is visible in admin messages list","P1","Positive","Functional",
   "No","Cross-tab state test; better as manual exploratory verification"),

  ("TC-17","Functional","Booking API POST with missing firstname returns 400",
   "API accessible","1. POST /ui-api/booking with body: {lastname:'QATest', email:'t@mailtest.example', phone:'07700900070', roomid:1, bookingdates:{checkin:'2027-02-01',checkout:'2027-02-02'}}\n2. Observe response",
   "firstname omitted from body","HTTP 400; response body contains a validation error message mentioning firstname or required field","P1","Negative","Functional",
   "No","API-level test; better placed in Postman collection (TC covered there)"),

  ("TC-18","Functional","Admin room edit updates price visible on reservation page",
   "Room 1 exists with known price; logged into admin","1. In admin, edit room 1 price to 999\n2. Navigate to /reservation/1?checkin=2027-02-10&checkout=2027-02-11\n3. Observe price summary",
   "New price: £999","Reservation page price summary shows £999 per night; total recalculated accordingly","P2","Positive","Functional",
   "No","Shared environment — reverting price after test is risky; mark as manual"),

  ("TC-19","Functional","Availability widget with past check-in date shows warning or blocks booking",
   "Home page loaded","1. Enter Check-In: 2020-01-01\n2. Enter Check-Out: 2020-01-03\n3. Click Check Availability\n4. Observe result",
   "Check-In: 2020-01-01, Check-Out: 2020-01-03","System shows an error or warning that check-in date is in the past; no rooms are offered for booking. [PARTIAL DEFECT: currently rooms are shown]","P2","Negative","Functional",
   "No","Bug-documenting test; automate after fix"),

  ("TC-20","Functional","Admin logout invalidates session — subsequent admin page access redirects to login",
   "Logged in as admin","1. Click Logout in admin nav\n2. Observe redirect\n3. Directly navigate to /admin/rooms\n4. Observe result",
   "Post-logout state","After logout, navigation to /admin/rooms shows the login page, not the rooms list","P1","Positive","Functional",
   "Yes","Security gate; fast to automate; must pass on every build"),

  ("TC-21","Functional","Booking for a non-existent room ID returns appropriate error",
   "API accessible","1. POST /ui-api/booking with roomid=99999 and valid guest fields and future dates","roomid=99999, valid other fields","HTTP 404 or 400; error message indicates room not found","P2","Negative","Functional",
   "No","API test — in Postman collection"),

  ("TC-22","Functional","Admin messages count badge updates after a new contact form submission",
   "Admin logged in; note current Messages count in nav","1. Note current badge number (e.g. 5)\n2. Submit a contact form from public site\n3. Return to admin, observe Messages badge",
   "Contact form with valid synthetic data","Messages badge increments by 1 without page refresh (or on next nav)","P2","Positive","Functional",
   "No","Requires timing across two pages; better as manual / integration test"),

  # ── Negative / Edge (7) ──────────────────────────────────────────────────────
  ("TC-23","Negative/Edge","Booking form phone with 3 digits shows validation error (boundary: min is 11)",
   "Reservation page open, form visible","1. Fill firstname=EdgeTest, lastname=QAEdge, email=edge@mailtest.example, phone=123\n2. Click Reserve Now\n3. Observe error",
   "phone=123 (3 digits, below min 11)","Inline error: 'size must be between 11 and 21'; booking is NOT created","P1","Negative","Negative/Edge",
   "Yes","Exact boundary; automated catches regressions on validation logic"),

  ("TC-24","Negative/Edge","Booking form phone with 22 digits shows validation error (boundary: max is 21)",
   "Reservation page open, form visible","1. Fill all fields valid, phone='1234567890123456789012' (22 digits)\n2. Click Reserve Now\n3. Observe error",
   "phone=22 digits","Inline error shown for phone length; booking is NOT created","P2","Negative","Negative/Edge",
   "No","Upper boundary; complementary to TC-23"),

  ("TC-25","Negative/Edge","Booking firstname with 200 characters shows validation error (max is 18)",
   "Reservation page open, form visible","1. Fill firstname='A'×200, valid other fields\n2. Click Reserve Now",
   "firstname=200 × 'A'","Inline error: 'size must be between 3 and 18'; booking NOT created","P2","Negative","Negative/Edge",
   "No","Length overflow; API-side validation confirmed in session 1"),

  ("TC-26","Negative/Edge","Booking form accepts special characters in name fields",
   "Reservation page open, form visible","1. Fill firstname='O'Brien-Çelik', lastname='van der Berg', email=special@mailtest.example, phone=07700900080\n2. Click Reserve Now",
   "firstname=O'Brien-Çelik, lastname=van der Berg","Booking completes successfully OR a clear error explains which characters are not allowed; no server 500 error","P2","Edge","Negative/Edge",
   "No","Character-class edge case; run manually per locale"),

  ("TC-27","Negative/Edge","Availability widget with same check-in and check-out date shows zero-night warning",
   "Home page loaded","1. Enter Check-In: 2027-01-10\n2. Enter Check-Out: 2027-01-10\n3. Click Check Availability",
   "Check-In = Check-Out = 2027-01-10","System shows an error or warning that at least one night must be selected; no rooms offered for 0-night stay. [PARTIAL DEFECT: currently rooms are shown]","P2","Edge","Negative/Edge",
   "No","Zero-night boundary; bug-documenting"),

  ("TC-28","Negative/Edge","Contact form message below 20 characters shows validation error",
   "Home page loaded, Contact section visible","1. Fill all contact fields valid, message='Hi' (2 chars)\n2. Click Submit",
   "message='Hi' (2 chars, below min 20)","Error shown: 'Message must be between 20 and 2000 characters'; message NOT sent","P2","Negative","Negative/Edge",
   "No","Length boundary on contact form"),

  ("TC-29","Negative/Edge","Admin login with wrong password shows 'Invalid credentials' and stays on login page",
   "On /admin login page","1. Enter username=admin, password=wrongpassword\n2. Click Login\n3. Observe result",
   "username=admin, password=wrongpassword","'Invalid credentials' message shown; user remains on /admin login page; no redirect to admin area","P0","Negative","Negative/Edge",
   "Yes","Security gate; P0; must run on every build"),

  # ── Integration (3) ──────────────────────────────────────────────────────────
  ("TC-30","Integration","Room created in admin appears on public home page room list",
   "Logged in as admin; public home page accessible","1. In admin, create room: roomName=997, type=Suite, accessible=true, price=300, features=[WiFi]\n2. Navigate to public home page\n3. Scroll to Rooms section",
   "New room: roomName=997, type=Suite, price=300","Room 997 Suite at £300/night appears in the public Rooms section","P1","Positive","Integration",
   "No","Cross-system state; shared environment makes teardown hard"),

  ("TC-31","Integration","Booking made on website appears in admin report calendar",
   "Room available for chosen dates; admin logged in","1. Submit booking via public site: room 1, 2027-01-15 to 2027-01-16, firstname=CalTest, lastname=QACal, valid email and phone\n2. Navigate to admin /admin/report\n3. Navigate to January 2027\n4. Locate 2027-01-15",
   "Booking: CalTest QACal, room 1, 2027-01-15","Booking 'CalTest QACal – Room: 1' appears on date 2027-01-15 in the admin report calendar","P1","Positive","Integration",
   "No","Requires both sides; best as manual verification"),

  ("TC-32","Integration","Contact form submission from public site appears in admin messages inbox",
   "Public site and admin both accessible","1. Submit contact form: name=IntegTest, email=integ@mailtest.example, phone=07700900090, subject='Integration check', message='Integration test message, please disregard.'\n2. Log into admin\n3. Navigate to /admin/message",
   "name=IntegTest, subject='Integration check'","Message from IntegTest with subject 'Integration check' visible in admin inbox","P1","Positive","Integration",
   "No","Cross-component state; run as manual integration check"),

  # ── Non-functional (3) ────────────────────────────────────────────────────────
  ("TC-33","Non-functional","Home page and reservation page pass basic WCAG 2.1 AA checks (automated axe scan)",
   "Pages accessible","1. Load home page\n2. Run axe-core accessibility scan\n3. Load /reservation/1?checkin=2027-01-05&checkout=2027-01-07\n4. Run axe-core scan on reservation page",
   "No test data needed","Zero critical (level A) violations; any AA violations documented for review. Known gap: form error messages must be programmatically associated with inputs (WCAG 1.3.1)","P2","Positive","Non-functional",
   "No","axe-core scan gives a baseline; full WCAG requires manual assistive-tech testing"),

  ("TC-34","Non-functional","Home page loads within 3 seconds on a standard connection",
   "Site accessible; network throttling not applied","1. Clear browser cache\n2. Navigate to home page\n3. Record Time to Interactive (TTI) using Playwright performance API",
   "No test data","Page load completes (networkidle) within 3000 ms; LCP < 2.5 s","P2","Positive","Non-functional",
   "No","Performance baseline; environment is shared and variable; run in isolation"),

  ("TC-35","Non-functional","Booking form does not expose internal booking IDs or server-side error details to the guest",
   "Reservation page loaded","1. Submit booking form with invalid data (empty fields)\n2. Open browser DevTools console and Network tab\n3. Inspect the 400 response body\n4. Observe what is shown to the guest on screen",
   "Empty form submit","Network response may contain validation details (acceptable); the guest UI does NOT display raw stack traces, internal IDs or server paths. HTTP 400 body is not exposed verbatim on screen","P2","Positive","Non-functional",
   "No","Security-awareness check; run as manual review"),
]

assert len(TC) == 35, f"Expected 35 test cases, got {len(TC)}"

# verify layer counts
from collections import Counter
layers = Counter(t[9] for t in TC)
print("Layer counts:", dict(layers))
expected = {"UI":5,"UX":5,"Functional":12,"Negative/Edge":7,"Integration":3,"Non-functional":3}
for k,v in expected.items():
    assert layers[k]==v, f"Layer {k}: expected {v}, got {layers[k]}"
print("Layer counts verified ✓")

# verify automation flags
auto_yes = [t[0] for t in TC if t[10]=="Yes"]
print(f"Automation candidates ({len(auto_yes)}):", auto_yes)
assert len(auto_yes)==8, f"Expected 8 automation candidates, got {len(auto_yes)}"
print("Automation count verified ✓")

# ── Build Excel ───────────────────────────────────────────────────────────────
wb = Workbook()
ws = wb.active
ws.title = "Test Cases"

# Header style
hdr_fill = PatternFill("solid", fgColor="1F4E79")
hdr_font = Font(bold=True, color="FFFFFF", size=11)
thin = Side(style="thin", color="CCCCCC")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

ws.append(COLS)
for ci, col in enumerate(COLS, 1):
    cell = ws.cell(1, ci)
    cell.fill = hdr_fill; cell.font = hdr_font
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border

# Priority colours
p_colours = {"P0":"FF0000","P1":"FF8000","P2":"FFD700","P3":"92D050"}
# Layer colours
l_colours = {"UI":"BDD7EE","UX":"DDEBF7","Functional":"E2EFDA",
             "Negative/Edge":"FCE4D6","Integration":"EAD1DC","Non-functional":"D9D9D9"}
# Type fill
t_colours = {"Positive":"E2EFDA","Negative":"FCE4D6","Edge":"FFF2CC"}

for row_i, tc in enumerate(TC, 2):
    ws.append(list(tc))
    for ci in range(1, len(COLS)+1):
        cell = ws.cell(row_i, ci)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        cell.border = border
    # priority colour on Priority column (col 8)
    p = tc[7]
    ws.cell(row_i, 8).fill = PatternFill("solid", fgColor=p_colours.get(p,"FFFFFF"))
    ws.cell(row_i, 8).font = Font(bold=True, color="FFFFFF" if p in ("P0","P1") else "000000")
    # layer colour
    l = tc[9]
    ws.cell(row_i, 10).fill = PatternFill("solid", fgColor=l_colours.get(l,"FFFFFF"))
    # automate column highlight
    if tc[10]=="Yes":
        ws.cell(row_i, 11).fill = PatternFill("solid", fgColor="92D050")
        ws.cell(row_i, 11).font = Font(bold=True)

# Column widths
widths = [8,16,42,32,48,36,52,10,12,16,10,38]
for ci, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(ci)].width = w

# Freeze header row
ws.freeze_panes = "A2"

# ── Summary sheet ─────────────────────────────────────────────────────────────
ws2 = wb.create_sheet("Summary")
ws2.append(["Layer","Count","Required"])
for layer, req in [("UI",5),("UX",5),("Functional",12),("Negative/Edge",7),("Integration",3),("Non-functional",3)]:
    ws2.append([layer, layers[layer], req])
ws2.append([])
ws2.append(["Total", len(TC), 35])
ws2.append([])
ws2.append(["Automation candidates", len(auto_yes), 8])
ws2.append([])
ws2.append(["Automation candidate IDs:"])
for aid in auto_yes:
    ws2.append([aid])

path = OUT / "test-cases.xlsx"
wb.save(str(path))
print(f"\nSaved: {path}")

# also write CSV
import csv
with open(str(OUT / "test-cases.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(COLS)
    w.writerows(TC)
print("CSV saved.")
