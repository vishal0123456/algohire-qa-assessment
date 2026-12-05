--- PAGE 1 ---
Take-home assessment: QA Engineer
Algohire Technologies · QA Engineer (Fresher, 0–1 year)
Before you begin
This is the take-home assessment for the QA Engineer role at Algohire. Treat it as a
hackathon you run alone: a real product with a web interface, an API and data behind it,
and your own judgement about where to dig.
At Algohire we build platforms for government skilling, employment and welfare
programmes. Much of a QA engineer's work here is checking that what the screen shows,
what the API returns and what the database stores all agree. This assessment tests
exactly that.
Expected effort: about one full day of focused work. Plan your time across all the
parts rather than perfecting one.
We judge your thinking, not your volume. Sharp test cases and well-proven bugs beat
long lists of obvious ones.
Explain why, not just what. Why you chose an area, why a bug matters, why you set a
priority.
AI tools are allowed. Your findings must come from your own testing, with evidence,
and you must be able to explain everything you submit. Shortlisted candidates will run
parts of their work live with us.
Public write-ups of these practice products exist. We know them. We value what you
found yourself, and how you proved it.
What you will test
You will work on three connected pieces, all built around hotel and bed-and-breakfast
bookings.
Piece Where Used in
The product: a bed-and-breakfast
website with a public booking site
and an admin area, built for
testing practice
automationintesting.online Parts 1, 2, 3,
6 and 7
Page 1 of 8
--- PAGE 2 ---
Both the website and the API are public practice environments, shared with other testers,
and they reset their data regularly. Both contain real defects on purpose. If the website is
unavailable for a long period, its source code is public as restful-booker-platform, and you
may run it locally instead. Say which you used.
Rules
Use made-up test data only. Never enter real names, phone numbers or email
addresses.
Keep request volume low. A few hundred API calls in total is plenty.
No load testing, security attacks, scraping, or attempts to break the shared
environments for others.
Data resets without warning. Design your tests and chained flows so they create what
they need.
Record your browser, OS, device and the date and time for everything you report.
The assessment
Part 1: Product understanding
Write a short product brief for the website, as if you had just joined its team as the QA
engineer.
Who uses it? Describe at least 3 kinds of user, including the owner who uses the
admin area, and their main goals.
Describe or draw the core flows: browsing rooms, booking, contacting the owner, and
managing rooms, bookings and messages in the admin area.
Where would a bug hurt the business or a guest most, and why? Rank your top 5 risks.
List your assumptions, and the questions you would ask the product owner.
Piece Where Used in
The API: Restful-booker, a
booking API with authentication
and documentation
restful-booker.herokuapp.com
(documentation at /apidoc/index.html)
Parts 4 and
6
The data: a small booking
database we provide below
dbfiddle.uk or db-fiddle.com, set to
PostgreSQL
Parts 5 and
6
Page 2 of 8
--- PAGE 3 ---
Part 2: Exploratory testing
Run 3 time-boxed exploratory sessions of 45 to 60 minutes, each with a charter.
At least one session must cover the admin area.
At least one session must use the browser's developer tools to watch the API calls the
website makes, and compare what the screen shows with what the API sent back.
For each session, give: the charter, what you tried, what you saw and what surprised you,
the questions and bugs it raised, and what you covered and consciously skipped. Name
the heuristic you used, such as SFDIPOT, tours, or boundary and state-based thinking.
Part 3: Test case design
Write 35 test cases for the website in a spreadsheet. Each needs: ID, area, title,
preconditions, steps, test data, expected result, priority (P0 to P3), type (positive,
negative or edge) and layer.
Mark the 8 test cases you would automate first, and say why.
Part 4: API testing
Test the Restful-booker API using Postman or a similar tool.
Layer Minimum What we look for
UI 5 Layout, states (empty, loading, error),
responsiveness, consistency
UX 5 Error messages, feedback, friction, recovery from
mistakes
Functional 12 Booking rules, dates, availability, admin actions,
validation
Negative and edge 7 Boundaries, invalid input, special characters, very
long text, double clicks, interrupted flows
Integration 3 UI and API agreement, admin changes reaching the
public site
Non-functional 3 Accessibility, perceived performance, security
basics, compatibility
Page 3 of 8
--- PAGE 4 ---
A collection of at least 15 requests, covering positive, negative, edge, authentication
and permission cases.
One chained flow of at least 6 requests that depend on each other, using variables
for the token and booking ID, with assertions on status code, response body, headers
and response time. For example: get a token, create a booking, read it back, update it,
partially update it, delete it, and confirm it is gone.
An explanation of authentication: the ways the API accepts credentials, what
happens when they are missing, wrong or used on the wrong endpoint, and how you
checked each claim.
At least 3 differences between the API's behaviour and its own documentation, with
the request and response as evidence.
One comparison between the website and its own API: perform an action in the
browser, capture the request it sends, and replay or vary it in Postman. Report
anything the API accepts that the website would not allow.
Export the collection with any tokens removed.
Part 5: SQL data verification
Below is a small, made-up booking database that uses the same fields as the API. It is not
the real database of either product. Run it on PostgreSQL using dbfiddle.uk or db-
fiddle.com. Treat 2026-03-01 00:00 as "now".
CREATE TABLE rooms (id INT PRIMARY KEY, room_number TEXT, room_type TEXT, 
beds INT, price_per_night INT, accessible BOOLEAN);
CREATE TABLE guests (id INT PRIMARY KEY, firstname TEXT, lastname TEXT, email 
TEXT, phone TEXT, created_at DATE);
CREATE TABLE bookings (id INT PRIMARY KEY, room_id INT, guest_id INT, checkin 
DATE, checkout DATE, totalprice INT, depositpaid BOOLEAN, status TEXT, 
created_at TIMESTAMP);
CREATE TABLE payments (id INT PRIMARY KEY, booking_id INT, amount INT, kind 
TEXT, status TEXT, paid_at TIMESTAMP);
CREATE TABLE messages (id INT PRIMARY KEY, guest_id INT, subject TEXT, 
created_at TIMESTAMP, is_read BOOLEAN);
INSERT INTO rooms VALUES
(1,'101','Single',1,2500,FALSE),
(2,'102','Double',2,4000,TRUE),
(3,'103','Twin',2,3800,FALSE),
(4,'201','Family',4,6500,TRUE),
Page 4 of 8
--- PAGE 5 ---
(5,'202','Suite',2,NULL,FALSE),
(6,'101','Double',2,4000,FALSE),
(7,'203','Single',1,0,FALSE);
INSERT INTO guests VALUES
(1,'Rahul','Verma','rahul.verma@example.com','9800000001','2026-01-04'),
(2,'Meera','Nair','meera.nair@example.com','9800000002','2026-01-09'),
(3,'Arjun','Mehta','arjun.mehta@example.com',NULL,'2026-01-15'),
(4,'Rahul','Verma','Rahul.Verma@example.com','9800000001','2026-01-20'),
(5,'Fatima','Khan','fatima.khanexample.com','9800000005','2026-02-01'),
(6,'Daniel','Joseph','daniel.joseph@example.com','9800000006','2026-02-11'),
(7,'Priya','Iyer','priya.iyer@example.com','9800000007','2026-02-14'),
(8,'Sameer','Ali','sameer.ali@example.com','9800000008','2026-02-25');
INSERT INTO bookings VALUES
(1,1,1,'2026-03-10','2026-03-14',10000,TRUE,'confirmed','2026-02-01 10:00'),
(2,1,2,'2026-03-12','2026-03-15',7500,TRUE,'confirmed','2026-02-03 11:30'),
(3,2,3,'2026-03-05','2026-03-03',8000,FALSE,'confirmed','2026-02-04 09:15'),
(4,3,4,'2026-03-20','2026-03-20',3800,FALSE,'confirmed','2026-02-06 16:00'),
(5,4,6,'2026-02-10','2026-02-13',19500,TRUE,'confirmed','2026-02-20 12:00'),
(6,9,7,'2026-03-08','2026-03-09',2500,TRUE,'confirmed','2026-02-15 08:45'),
(7,2,42,'2026-03-18','2026-03-21',12000,TRUE,'confirmed','2026-02-16 14:20'),
(8,4,2,'2026-03-25','2026-03-28',21000,TRUE,'Confirmed','2026-02-18 19:05'),
(9,3,8,'2026-03-12','2026-03-14',7600,TRUE,'cancelled','2026-02-22 07:40'),
(10,2,1,'2026-04-02','2026-04-04',8000,FALSE,'confirmed','2026-02-26 21:10'),
(11,6,6,'2026-03-12','2026-03-13',4000,TRUE,'confirmed','2026-02-27 10:00');
INSERT INTO payments VALUES
(1,1,10000,'charge','captured','2026-02-01 10:02'),
(2,2,7500,'charge','captured','2026-02-03 11:31'),
(3,2,7500,'charge','captured','2026-02-03 11:31'),
(4,5,19500,'charge','captured','2026-02-20 12:01'),
(5,8,25000,'charge','captured','2026-02-18 19:06'),
(6,9,7600,'charge','captured','2026-02-22 07:41'),
(7,15,4000,'charge','captured','2026-02-24 13:00'),
(8,11,4000,'charge','failed','2026-02-27 10:01'),
(9,6,2500,'charge','captured','2026-02-15 08:40');
INSERT INTO messages VALUES
(1,2,'Late check-in','2026-02-03 12:00',TRUE),
(2,1,'Parking','2026-02-02 09:00',FALSE),
(3,99,'Refund request','2026-02-23 18:30',FALSE),
(4,8,'Cancellation','2026-02-22 07:45',TRUE);
Page 5 of 8
--- PAGE 6 ---
Provide a .sql file with a one-line explanation for each query:
1. Required queries:
every room with its number of confirmed bookings and the total booked value,
showing 0 for rooms with none
guests with more than one booking, using GROUP BY and HAVING
rooms free for every night from 2026-03-12 to the morning of 2026-03-14, given
that a guest checking out frees the room that day
nights booked per room in March 2026
2. Data audit: find every data problem you can. For each, give the query, its output, the
application bug that could have caused it, and the database constraint or check that
would have prevented it.
3. From data to API: pick 2 of the problems you found and show whether the Restful-
booker API would let you create the same problem, with the request and response.
4. Bug report: write your most serious data problem as a bug report for a developer, with
the query and its output as evidence.
Part 6: Bug reports
Report at least 8 real issues from Parts 2, 4 and 5: bugs, UX problems, accessibility gaps,
documentation mismatches or data problems. Label clearly which kind each one is.
Each report needs: title, environment, steps to reproduce, actual and expected result
(and where the expectation comes from), severity and priority with a reason, and
evidence such as a screenshot, recording, request and response, or query output.
At least 2 must come from non-obvious areas, such as state changes, admin and public
site interaction, or the website and API disagreeing. At least 2 must come from the API,
and at least 1 from the data.
Part 7: Test strategy and improvements
In 1 to 2 pages:
how you would split testing across unit, API, UI end-to-end and manual exploratory
testing for this product, with a test pyramid and your reasons
a smoke suite, a regression suite and a release checklist
how you would handle test data and flaky tests in an environment that resets and is
shared with others
Page 6 of 8
--- PAGE 7 ---
the 3 quality measures you would track first, and why
5 improvements to the product or to how it is tested, prioritised, each with the
problem, the change, and the effort versus value
Bonus: automation
Automate 3 of your test cases with any tool: Playwright, Cypress or Selenium for the
website, or Postman with Newman, or API tests in code. Read any credentials from
environment variables. Include a short README. We value readability, stable locators and
meaningful assertions over volume.
Walkthrough video
Record a video of 3 minutes or less. Run your chained API flow live and explain its
assertions, then reproduce your most important bug. We are not looking for a tour of your
documents.
Deliverables
Submit everything in one public GitHub repository. In the submission form you give us
the repository link and your video link. Your resume is the only file you upload to the form.
# Deliverable Where it goes in the repository
1 README: an index of everything below,
your scope, the environment you
tested on, the video link, and a short
note (5 lines at most) on any AI tools
you used and how you checked their
output
README.md
2 Report covering Parts 1, 2, 4 (written
findings), 6 and 7
report/report.pdf
3 Test case spreadsheet (Part 3) test-cases/test-cases.xlsx  or .csv
4 API collection (Part 4), with all tokens
removed
api/collection.json , plus any
environment file with secrets blanked
5 SQL file with all queries and
explanations (Part 5)
sql/queries.sql
Page 7 of 8
--- PAGE 8 ---
The repository must be public, and it must not contain tokens, passwords or real personal
data. Keep large recordings short, or link them from Google Drive. We review the last
commit made before the deadline, so do not push after it. Open your repository and video
link in a private browser window before you submit: if we cannot open it, we cannot score
it.
How we evaluate
Shortlisted candidates will be invited to a follow-up conversation to walk us through their
submission and run parts of it live.
# Deliverable Where it goes in the repository
6 Evidence: screenshots, short
recordings, requests and responses,
query outputs, named so they match
your bug and test IDs
evidence/
7 Automation code and its own README
(bonus)
automation/
8 Walkthrough video, 3 minutes or less A Google Drive or Loom link with view
access, in the README and the form
Area Weight
Test case design 20
API testing 20
SQL data verification 15
Bug reports 15
Exploratory testing 10
Product understanding 10
Strategy and improvements 5
Communication: clear, concise, organised 5
Automation (bonus) +5
Page 8 of 8
