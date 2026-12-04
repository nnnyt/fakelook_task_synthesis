"""World w01 (Finance).

Conventions:
- status_mail_subject (team Finance): the status mail of a Finance project has the subject
  'Status <project> (YYYY-MM-DD)', the day it is sent.
- broad_mail_importance (team Finance, conditional): a new mail of a Finance member to six or
  more people has importance high; to five or fewer, normal.
- review_preread_mail (company, process): whoever puts a review on the calendar sends
  'Pre-read: <title>' to every invited attendee; the review's text ends with the line POINTER.

Deborah Hamilton (the account) is in Product, not in Finance. She sees Finance mail only as a
recipient, so every Finance precedent is a mail she received. The status mails and the
month-end notices are filed in her folder 'Finance updates' (a quiet place: the Inbox gets
50 mails a day); the short mails that Finance people wrote to her alone are in the Inbox.
"""
from datetime import datetime, timedelta

POINTER = "Pre-read sent by mail - please read it before the session."
ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"       # Finance Manager, owner of the team
WILLIAM = "william.fernandez@cultivacore.com"    # VP of Finance
GEORGE = "george.nelson@cultivacore.com"         # CFO
FOLDER = "Finance updates"


def a(name):
    return name + "@cultivacore.com"


# ---- the Finance status mails -------------------------------------------------------------
# project -> (stakeholders in `to`, [(sent, sender, text)])
STATUS = {
    # 8 recipients: meets the condition of broad_mail_importance -> high
    "Expense System Migration": (
        [ME, a("owen.walker"), a("olivia.anderson"), a("lucas.ward"), a("cameron.bryant"),
         a("caleb.cooper"), a("matthew.kelly"), GEORGE],
        [("2025-08-18 15:20", DAVID, "Vendor contract is signed and the sandbox is up. Chart-of-accounts mapping starts this week. No blockers."),
         ("2025-08-26 10:05", DAVID, "Mapping of cost centres is 60% done. Two legacy categories have no target yet; Operations is checking them. On track for the pilot."),
         ("2025-09-02 14:40", WILLIAM, "David is out this week, so this one is from me. Mapping is complete. Card feed integration is in test. Pilot group for September is confirmed: Operations and HR."),
         ("2025-09-10 09:30", DAVID, "Pilot started on Monday with 14 users. First claims went through in under two days. One open issue: mileage rates are not imported."),
         ("2025-09-16 16:10", DAVID, "Mileage rates are fixed. Pilot feedback is positive; approval steps will be cut from three to two. Training material is in draft."),
         ("2025-09-23 11:15", DAVID, "Approval flow with two steps is configured. Engineering confirmed the SSO setup. Sales and Marketing join the pilot next week."),
         ("2025-09-30 13:50", WILLIAM, "Second pilot wave is live, 41 users in total. Card feed has a one-day delay that the vendor is looking at. Go-live date stays 3 November."),
         ("2025-10-07 10:45", DAVID, "Card feed delay is solved. Training sessions are booked for the last two weeks of October. Old system goes read-only on 31 October.")]),
    # 6 recipients: just meets the condition -> high
    "FY26 Budget Planning": (
        [ME, a("lucas.wilson"), a("lucas.ward"), a("ella.rodriguez"), a("joseph.moore"), a("mark.alexander")],
        [("2025-08-06 11:30", WILLIAM, "Planning calendar is out. Templates go to the department heads on 18 August. Headcount baseline is frozen as of 1 August."),
         ("2025-08-20 15:00", WILLIAM, "Templates are sent. First drafts are due on 5 September. Growth assumption from the board: 12% revenue, flat opex ratio."),
         ("2025-09-03 09:50", GEORGE, "Four of seven departments have submitted a first draft. Product and Engineering are due this week. Consolidated view follows mid-September."),
         ("2025-09-17 14:25", WILLIAM, "All drafts are in. Consolidated opex is 6% above the target envelope. Review rounds with each department start next week."),
         ("2025-10-01 10:10", WILLIAM, "Review rounds are done for Sales, Marketing and HR. Gap to target is down to 2.5%. Product and Engineering rounds are this week.")]),
    # 5 recipients: does not meet the condition -> normal
    "Vendor Payment Automation": (
        [ME, a("logan.foster"), a("grace.watson"), WILLIAM, a("richard.bennett")],
        [("2025-08-08 16:35", DAVID, "Requirements are agreed with Operations. Three vendors are shortlisted for the payment run tooling."),
         ("2025-08-22 11:40", DAVID, "Demos are done. Preferred option handles our two banks and the approval matrix. Commercials are with procurement."),
         ("2025-09-05 15:15", GEORGE, "Contract is approved. Kick-off with the vendor is on 15 September. Scope of phase one: domestic payment runs only."),
         ("2025-09-19 10:20", DAVID, "Kick-off done. Vendor master data clean-up is the critical path: 310 of 1,200 records need a fix."),
         ("2025-10-03 14:05", DAVID, "Master data clean-up is at 70%. First test payment run is planned for 20 October.")]),
}

# ---- other Finance mails to many people: broad_mail_importance -> high ----------------------
CLOSE_TO = [ME, a("owen.walker"), a("logan.foster"), a("grace.watson"), a("olivia.anderson"), a("caleb.cooper"),
            a("lucas.ward"), a("lucas.wilson"), a("cameron.bryant"), a("joseph.moore"), a("matthew.kelly"), a("mark.alexander")]
CLOSE = [
    ("2025-06-24 09:15", WILLIAM, "June", "Books close on 3 July. Accruals and open purchase orders are due by 30 June, expense claims by 1 July."),
    ("2025-07-25 13:30", DAVID, "July", "Books close on 5 August. Accruals and open purchase orders are due by 31 July, expense claims by 1 August."),
    ("2025-08-26 10:50", WILLIAM, "August", "Books close on 4 September. Accruals and open purchase orders are due by 29 August, expense claims by 1 September."),
    ("2025-09-25 15:45", GEORGE, "September", "Quarter end: books close on 6 October. Accruals and open purchase orders are due by 30 September, expense claims by 1 October."),
]

# ---- Finance mails to a few people: the ordinary way, normal --------------------------------
NARROW = [
    ("2025-09-04 11:05", DAVID, [ME], "Product cost centre: August actuals",
     "Hi Deborah, the August actuals for the Product cost centre are 4% under plan, mostly contractor spend. Nothing to do on your side."),
    ("2025-09-18 16:20", WILLIAM, [ME, a("lucas.wilson")], "Q4 travel budget for Product",
     "Deborah, Lucas - the Q4 travel budget for Product is confirmed at the Q3 level. Please book the customer visits before mid-November."),
    ("2025-09-29 09:40", GEORGE, [ME, a("richard.wilson"), a("lucas.wilson")], "Headcount numbers for the FY26 plan",
     "Could you confirm the two open Product roles for FY26 by Friday? I have them as one PM and one designer."),
    ("2025-10-09 14:55", DAVID, [ME, a("madison.gomez")], "PO for the design tooling renewal",
     "The purchase order for the design tooling renewal is approved and sent to the vendor. Invoice is expected in November."),
]

# ---- new design reviews: review_preread_mail -------------------------------------------------
# (title, start, minutes, organizer, attendees, text)
REVIEWS = [
    # Finance Design Review: Finance organizes, at most five people get the pre-read
    ("Finance Design Review: Expense approval workflow", "2025-08-12 14:00", 45, DAVID, [WILLIAM, ME, a("owen.walker")], "Two-step approval instead of three: who approves what, and the limits."),
    ("Finance Design Review: Vendor master data model", "2025-08-19 10:30", 60, DAVID, [GEORGE, ME, a("logan.foster")], "Fields, owners and validation of the vendor record."),
    ("Finance Design Review: Cost centre hierarchy", "2025-08-27 15:00", 45, WILLIAM, [DAVID, ME], "The new hierarchy for FY26 and how the old centres map to it."),
    ("Finance Design Review: Payment run scheduling", "2025-09-02 11:00", 30, DAVID, [WILLIAM, a("grace.watson"), ME], "Weekly or twice-weekly runs, cut-off times and the approval window."),
    ("Finance Design Review: Receipt capture flow", "2025-09-09 13:30", 45, WILLIAM, [DAVID, ME, a("olivia.anderson"), a("isaac.white")], "Mobile capture, required fields and what the system reads by itself."),
    ("Finance Design Review: Budget template structure", "2025-09-16 09:30", 60, WILLIAM, [GEORGE, DAVID, ME], "Tabs, driver lines and locked cells of the FY26 template."),
    ("Finance Design Review: Approval delegation rules", "2025-09-23 16:00", 30, DAVID, [WILLIAM, ME, a("owen.walker")], "Delegation during absence: duration, limits and audit trail."),
    ("Finance Design Review: Invoice matching logic", "2025-09-30 10:00", 45, DAVID, [GEORGE, ME, a("logan.foster"), a("grace.watson")], "Three-way match tolerances and the exception queue."),
    ("Finance Design Review: Forecast model inputs", "2025-10-07 14:30", 60, WILLIAM, [DAVID, ME, a("lucas.wilson")], "Which drivers the rolling forecast takes from Product and Sales."),
    # Engineering Design Review: engineers organize; Deborah is invited to most
    ("Engineering Design Review: Event bus partitioning", "2025-08-11 15:30", 60, a("cameron.wang"), [a("richard.foster"), a("amelia.brown"), ME], "Partition keys and ordering guarantees for the notification events."),
    ("Engineering Design Review: Token refresh flow", "2025-08-21 10:00", 45, a("donna.ford"), [a("mark.clark"), a("ella.chen")], "Silent refresh, rotation and revocation."),
    ("Engineering Design Review: Search index sharding", "2025-08-25 13:00", 60, a("richard.foster"), [a("karen.robinson"), a("aria.hamilton"), ME], "Shard count, routing and re-index plan."),
    ("Engineering Design Review: File upload pipeline", "2025-09-04 16:00", 45, a("cameron.wang"), [a("ava.washington"), ME], "Chunked upload, virus scan and resume."),
    ("Engineering Design Review: Rate limiting at the gateway", "2025-09-11 11:30", 45, a("donna.ford"), [a("andrew.torres"), a("mary.ford"), a("isaac.watson")], "Per-tenant limits and burst handling."),
    ("Engineering Design Review: Audit log storage", "2025-09-15 15:00", 60, a("richard.foster"), [a("mark.peterson"), ME, a("amelia.hill")], "Retention, partitioning and export format."),
    ("Engineering Design Review: Webhook retries", "2025-09-22 10:00", 30, a("cameron.wang"), [a("jackson.carter"), ME], "Backoff schedule, dead-letter queue and replay."),
    ("Engineering Design Review: Feature flag service", "2025-09-29 10:30", 45, a("donna.ford"), [a("aria.lee"), a("ella.chen"), ME], "Evaluation at the edge and the kill switch."),
    ("Engineering Design Review: Notification batching", "2025-10-06 13:00", 45, a("richard.foster"), [a("amelia.brown"), a("dorothy.bell"), ME], "Digest windows and per-user limits."),
    ("Engineering Design Review: Offline sync conflicts", "2025-10-10 10:00", 60, a("cameron.wang"), [a("mark.clark"), ME], "Conflict rules for edits made offline."),
    # Product Design Review: Deborah organizes
    ("Product Design Review: Saved filters", "2025-08-14 11:00", 45, ME, [a("gabriel.lopez"), a("amelia.brown"), a("lisa.lewis")], "Scope of saved filters in the first release and what is left for later."),
    ("Product Design Review: Notification preferences", "2025-08-20 14:00", 60, ME, [a("emily.bailey"), a("mark.clark")], "The preference centre: channels, digests and defaults."),
    ("Product Design Review: Onboarding checklist", "2025-08-28 10:30", 45, ME, [a("madison.gomez"), a("evelyn.bailey"), a("aria.cooper"), a("ella.chen")], "Steps of the checklist and when it disappears."),
    ("Product Design Review: Dashboard sharing", "2025-09-03 15:30", 45, ME, [a("richard.bennett"), a("karen.robinson")], "Share by link or by person, and what a viewer may change."),
    ("Product Design Review: Bulk edit", "2025-09-10 13:00", 30, ME, [a("gabriel.lopez"), a("jessica.fernandez"), a("oliver.baker")], "Which fields can be edited in bulk and the undo."),
    ("Product Design Review: Review Manager inbox", "2025-09-18 09:30", 60, ME, [a("dorothy.bryant"), a("dorothy.bell"), a("lisa.lewis")], "Triage states and assignment in the Review Manager."),
    ("Product Design Review: Smart tagging rules", "2025-09-23 14:00", 45, ME, [a("michelle.garcia"), a("isaac.watson")], "Rule builder, precedence and the preview."),
    ("Product Design Review: Mobile quick actions", "2025-09-30 15:30", 45, ME, [a("evelyn.bailey"), a("lily.lopez"), a("madison.gomez")], "The three quick actions on the mobile home screen."),
    ("Product Design Review: Guided navigation", "2025-10-08 15:00", 60, ME, [a("emily.bailey"), a("nancy.ali"), a("gabriel.lopez")], "Entry points and exit of the guided tour."),
]

PREREAD_BODIES = [
    "Hi all,\n\nthe pre-read for \"{t}\" is below. Please go through it before we meet, so that we can use the time for the open points.\n\n{d}\n\nThanks,\n{n}",
    "Hello,\n\nahead of \"{t}\": here is what we will look at and where I need your view.\n\n{d}\n\nPlease read it beforehand.\n\n{n}",
    "Team,\n\nmaterial for \"{t}\" - ten minutes of reading. Comments before the session are welcome.\n\n{d}\n\nBest,\n{n}",
]


def at(text):
    return datetime.strptime(text[:16].replace("T", " "), "%Y-%m-%d %H:%M")


def fmt(t):
    return t.strftime("%Y-%m-%d %H:%M")


def apply(w):
    first = lambda mail: w.one("select displayName from users where email = ?", mail)["displayName"].split()[0]

    # ---- kind: the status mail of a Finance project (status_mail_subject; broad_mail_importance
    #      by the number of stakeholders). Filed in Deborah's folder 'Finance updates'.
    w.mail.add_folder(FOLDER)
    for project, (to, mails) in STATUS.items():
        for sent, sender, text in mails:
            w.mail.add_mail(f"Status {project} ({sent[:10]})",
                            f"Hi all,\n\n{project} - where we stand:\n\n{text}\n\nQuestions to me directly.\n\n{first(sender)}",
                            sender, to, sent=sent, folder=FOLDER,
                            importance="high" if len(to) >= 6 else "normal")

    # ---- kind: the month-end close timetable, twelve recipients (broad_mail_importance: high)
    for sent, sender, month, text in CLOSE:
        w.mail.add_mail(f"Month-end close timetable - {month}",
                        f"Dear all,\n\nthe timetable for the {month} close:\n\n{text}\n\nLate items go into the next month.\n\n{first(sender)}",
                        sender, CLOSE_TO, sent=sent, folder=FOLDER, importance="high")

    # ---- Finance mails to one to three people (broad_mail_importance, the other sort: normal)
    for sent, sender, to, subject, text in NARROW:
        w.mail.add_mail(subject, f"{text}\n\n{first(sender)}", sender, to, sent=sent, read=True, importance="normal")

    # ---- kind: the existing review meetings of the company (review_preread_mail). Every event
    #      whose title says 'Review' gets the pointer line, an organizer (its first required
    #      attendee; the base data has none) and the organizer's pre-read mail to the others.
    #      Left as they are: contract reviews with a customer, the HR performance review, the
    #      approval requests ('Decision Review', 'Approval Review', 'Review: <policy>'), sprint
    #      and backlog meetings.
    events = w.q("""select id, title, startDateTime, description, bodyHtml, organizer from calendar_events
                    where lower(title) like '%review%' and title not like 'Contract Review%'
                      and title not like 'Performance Review%' and title not like 'Decision Review%'
                      and title not like '%Approval Review' and title not like 'Review: %'
                      and title not like '%Sprint Review%' and title not like '%Backlog%'
                    order by id""")
    for e in events:
        people = w.q("select name, email, type from calendar_attendees where eventId = ? order by (type <> 'required'), id", e["id"])
        if len(people) < 2:
            continue
        org, others = people[0], [p["email"] for p in people[1:]]
        start = at(e["startDateTime"])
        created = (start - timedelta(days=3 + e["id"] % 5)).replace(hour=9, minute=0) + timedelta(minutes=(e["id"] * 37) % 480)
        if created > datetime(2025, 10, 12, 18, 0):       # a coming review: it was planned in the last four weeks
            created = datetime(2025, 9, 16, 9, 0) + timedelta(days=e["id"] % 27, minutes=(e["id"] * 37) % 480)
        text = (e["description"] or "").strip()
        html = (e["bodyHtml"] or "").strip()
        w.update("calendar_events", "id = ?", (e["id"],),
                 description=(text + "\n\n" if text else "") + POINTER,
                 bodyHtml=html + f"<p>{POINTER}</p>",
                 organizer=e["organizer"] or '{"name": "%s", "address": "%s"}' % (org["name"], org["email"]),
                 createdDateTime=w.iso(fmt(created)), lastModifiedDateTime=w.iso(fmt(created)))
        body = PREREAD_BODIES[e["id"] % 3].format(t=e["title"], d=text or "Agenda and open questions as discussed.", n=org["name"].split()[0])
        w.mail.add_mail("Pre-read: " + e["title"], body, org["email"], others,
                        sent=fmt(created + timedelta(minutes=2 + e["id"] % 9)))

    # ---- kinds: Finance / Engineering / Product Design Review, three a week since 11 August
    #      (review_preread_mail): the event with the pointer line, and the organizer's mail a
    #      few minutes after the event was made. Finance pre-reads go to at most five people,
    #      so they are normal under broad_mail_importance.
    for i, (title, start, minutes, organizer, attendees, text) in enumerate(REVIEWS):
        s = at(start)
        created = (s - timedelta(days=2 + i % 4)).replace(hour=10 + i % 6, minute=(i * 13) % 60)
        w.calendar.add_event(title, start, fmt(s + timedelta(minutes=minutes)), attendees=attendees, organizer=organizer,
                             created=fmt(created), description=f"{text}\n\n{POINTER}",
                             bodyHtml=f"<p>{text}</p><p>{POINTER}</p>", isOnlineMeeting=0, responseRequested=1,
                             responses={p: ("accepted" if (i + k) % 3 else "needsAction") for k, p in enumerate(attendees)})
        w.mail.add_mail("Pre-read: " + title, PREREAD_BODIES[i % 3].format(t=title, d=text, n=first(organizer)),
                        organizer, attendees, sent=fmt(created + timedelta(minutes=3 + i % 8)), importance="normal")
