"""World of t005.

Conventions (never stated in any text below):
- review_preread_mail (company, process): whoever puts a review of the team's own work on the
  calendar sends 'Pre-read: <title>' to every invited attendee; the text of the review ends
  with the pointer line.
- project_list_name_prefix (Deborah's own): a to-do list for a project is named
  '<year>-<month> <project>', the month in which she opened it; standing lists have plain names.
- project_list_standing_review (Deborah's own): every project list holds, as its first task,
  an open task 'Weekly review' that repeats weekly; standing lists hold none.

The base database has no to-do data and no organizer on its meetings.
"""
from datetime import datetime, timedelta

POINTER = "Pre-read sent by mail - please read it before the session."
ME = "deborah.hamilton@cultivacore.com"


def a(name):
    return name + "@cultivacore.com"


# ---- design reviews, three in every week since 11 August: one of Product (Deborah organizes),
#      one of Engineering, one of Marketing (Deborah is invited). The form of the title, the
#      day, the hour, the length and the people vary.
# (title, start, minutes, organizer, attendees, text)
REVIEWS = [
    # week of 11 August
    ("Engineering design review: event bus partitioning", "2025-08-11 15:30", 60, a("cameron.wang"), [a("richard.foster"), a("amelia.brown"), ME], "Partition keys and ordering guarantees for the notification events."),
    ("Landing page design review - autumn campaign", "2025-08-12 10:00", 30, a("caleb.cooper"), [a("dorothy.bryant"), ME], "Hero section, the two sign-up variants and the copy for the feature tiles."),
    ("Design Review: Saved filters", "2025-08-14 11:00", 45, ME, [a("gabriel.lopez"), a("amelia.brown"), a("lisa.lewis")], "Scope of saved filters in the first release and what is left for later."),
    # week of 18 August
    ("Design Review: Webinar registration flow", "2025-08-19 13:30", 45, a("lisa.white"), [a("aria.cooper"), a("caleb.cooper"), ME], "Form fields, the confirmation page and the reminder sequence."),
    ("Notification preferences - design review", "2025-08-20 14:00", 60, ME, [a("emily.bailey"), a("mark.clark")], "The preference centre: channels, digests and defaults."),
    ("Token refresh flow: design review", "2025-08-21 10:00", 45, a("donna.ford"), [a("mark.clark"), a("ella.chen"), ME], "Silent refresh, rotation and revocation."),
    # week of 25 August
    ("Design Review: Search index sharding", "2025-08-25 13:00", 60, a("richard.foster"), [a("karen.robinson"), a("aria.hamilton"), ME], "Shard count, routing and the re-index plan."),
    ("Newsletter template design review", "2025-08-27 16:00", 30, a("dorothy.bryant"), [a("penelope.alexander"), ME], "The new two-column template and how product updates are placed in it."),
    ("Design review: onboarding checklist", "2025-08-28 10:30", 45, ME, [a("madison.gomez"), a("evelyn.bailey"), a("aria.cooper"), a("ella.chen")], "Steps of the checklist and when it disappears."),
    # week of 1 September
    ("Design review - pricing page comparison table", "2025-09-02 11:30", 45, a("caleb.cooper"), [a("lisa.white"), a("joseph.moore"), ME], "Which plan features are compared and how the table folds on a phone."),
    ("Dashboard sharing design review", "2025-09-03 15:30", 45, ME, [a("richard.bennett"), a("karen.robinson")], "Share by link or by person, and what a viewer may change."),
    ("File upload pipeline design review", "2025-09-04 16:00", 45, a("cameron.wang"), [a("ava.washington"), ME], "Chunked upload, virus scan and resume."),
    # week of 8 September
    ("Case study pages: design review", "2025-09-09 09:30", 30, a("penelope.alexander"), [a("dorothy.bryant"), a("aria.cooper"), ME], "Page structure, the quote block and the call to action."),
    ("Design Review: Bulk edit", "2025-09-10 13:00", 30, ME, [a("gabriel.lopez"), a("jessica.fernandez"), a("oliver.baker")], "Which fields can be edited in bulk, and the undo."),
    ("Design Review: Rate limiting at the gateway", "2025-09-11 11:30", 45, a("donna.ford"), [a("andrew.torres"), a("mary.ford"), ME], "Per-tenant limits and burst handling."),
    # week of 15 September
    ("Audit trail storage - design review", "2025-09-15 15:00", 60, a("richard.foster"), [a("mark.peterson"), ME, a("amelia.hill")], "Retention, partitioning and the storage format."),
    ("Design Review: Launch mail series for file management", "2025-09-16 14:00", 45, a("lisa.white"), [a("caleb.cooper"), ME], "Three mails, their order and what each one links to."),
    ("Design review - triage inbox", "2025-09-18 09:30", 60, ME, [a("dorothy.bell"), a("lisa.lewis"), a("mary.ford")], "Triage states and assignment."),
    # week of 22 September
    ("Engineering design review: webhook retries", "2025-09-22 10:00", 30, a("cameron.wang"), [a("jackson.carter"), ME], "Backoff schedule, dead-letter queue and replay."),
    ("Smart tagging rules: design review", "2025-09-23 14:00", 45, ME, [a("michelle.garcia"), a("isaac.watson")], "Rule builder, precedence and the preview."),
    ("Product tour video storyboard design review", "2025-09-25 13:00", 45, a("aria.cooper"), [a("penelope.alexander"), a("lisa.white"), ME], "Scenes of the 90-second tour and the screens we need from Product."),
    # week of 29 September
    ("Feature flag service design review", "2025-09-29 10:30", 45, a("donna.ford"), [a("aria.lee"), a("ella.chen"), ME], "Evaluation at the edge and the kill switch."),
    ("Design Review: Mobile quick actions", "2025-09-30 15:30", 45, ME, [a("evelyn.bailey"), a("lily.lopez"), a("madison.gomez")], "The three quick actions on the mobile home screen."),
    ("Design review: customer story hub", "2025-10-02 11:00", 30, a("dorothy.bryant"), [a("caleb.cooper"), ME], "Filters, card layout and the featured story."),
    # week of 6 October
    ("Design Review: Notification batching", "2025-10-06 13:00", 45, a("richard.foster"), [a("amelia.brown"), a("dorothy.bell"), ME], "Digest windows and per-user limits."),
    ("Design review - partner landing pages", "2025-10-07 10:30", 45, a("caleb.cooper"), [a("lisa.white"), a("aria.cooper"), ME], "One template for all partners, and what a partner may change."),
    ("Guided navigation design review", "2025-10-08 15:00", 60, ME, [a("emily.bailey"), a("nancy.ali"), a("gabriel.lopez")], "Entry points and exit of the guided tour."),
    ("Offline sync conflicts: design review", "2025-10-10 10:00", 60, a("cameron.wang"), [a("mark.clark"), ME], "Conflict rules for edits made offline."),
]

PREREAD_BODIES = [
    "Hi all,\n\nthe pre-read for \"{t}\" is below. Please go through it before we meet, so that we can use the time for the open points.\n\n{d}\n\nThanks,\n{n}",
    "Hello,\n\nahead of \"{t}\": here is what we will look at and where I need your view.\n\n{d}\n\nPlease read it beforehand.\n\n{n}",
    "Team,\n\nreading for \"{t}\" - ten minutes. Comments before the session are welcome.\n\n{d}\n\nBest,\n{n}",
]

# ---- Deborah's to-do lists, in the order she opened them (list_todo_lists returns them by id).
# (name, opened, project list?)
LISTS = [
    ("Tasks", "2024-11-04 08:30", False),
    ("Reading", "2024-11-18 17:40", False),
    ("2025-02 Search analytics launch", "2025-02-03 09:10", True),
    ("Errands", "2025-03-06 12:15", False),
    ("2025-04 Reporting dashboard rollout", "2025-04-08 14:20", True),
    ("2025-06 Integration API beta", "2025-06-02 09:45", True),
    ("Someday", "2025-06-20 16:05", False),
    ("2025-08 File management launch", "2025-08-05 11:30", True),
    ("2025-09 Northwind onboarding", "2025-09-03 13:00", True),
    ("2025-09 Notification preferences", "2025-09-17 10:40", True),
    ("2025-10 Admin portal pilot", "2025-10-02 10:20", True),
]

# list -> [(title, created, due, completed, important)]; the tasks of a project differ from list to list
TASKS = {
    "Tasks": [
        ("Book flights for the customer advisory board", "2025-09-22 09:05", "2025-10-17 17:00", None, False),
        ("Send Lucas the Q4 headcount numbers", "2025-10-06 14:30", "2025-10-15 12:00", None, True),
        ("Renew the design tooling licence", "2025-09-29 11:20", "2025-10-31 17:00", None, False),
        ("Fill in the travel expense form for Berlin", "2025-10-01 16:45", "2025-10-10 17:00", "2025-10-09 10:12", False),
        ("Reply to the analyst briefing request", "2025-10-09 08:50", None, None, False),
        ("Prepare slides for the all-hands", "2025-09-15 13:10", "2025-09-26 12:00", "2025-09-25 18:02", True),
    ],
    "Reading": [
        ("Continuous Discovery Habits, chapters 6 to 9", "2025-07-14 18:00", None, None, False),
        ("State of product analytics report", "2025-09-08 17:30", None, None, False),
        ("Article on usage-based pricing", "2025-08-21 08:15", None, "2025-09-01 07:40", False),
        ("Engineering blog post on event sourcing", "2025-10-03 17:55", None, None, False),
    ],
    "Errands": [
        ("Pick up the conference badges", "2025-09-30 12:10", "2025-10-16 12:00", None, False),
        ("Order a new laptop stand", "2025-08-12 09:25", None, "2025-08-20 15:30", False),
        ("Renew the parking permit", "2025-10-07 08:40", "2025-10-28 17:00", None, False),
    ],
    "Someday": [
        ("Write up the lessons from the search launch", "2025-06-20 16:10", None, None, False),
        ("Try a customer journey map for admins", "2025-07-30 11:05", None, None, False),
        ("Visit the support team in Austin", "2025-09-11 15:45", None, None, False),
    ],
    "2025-02 Search analytics launch": [
        ("Agree the launch date with Marketing", "2025-02-03 09:30", "2025-02-07 17:00", "2025-02-06 15:20", False),
        ("Write the release notes", "2025-02-10 10:15", "2025-02-21 17:00", "2025-02-20 11:45", False),
        ("Brief customer service on the new dashboard", "2025-02-12 14:40", "2025-02-26 12:00", "2025-02-25 16:05", True),
        ("Collect feedback from the first ten accounts", "2025-03-04 09:00", "2025-03-21 17:00", "2025-03-24 10:30", False),
    ],
    "2025-04 Reporting dashboard rollout": [
        ("Confirm the rollout waves with Sales", "2025-04-08 14:45", "2025-04-15 17:00", "2025-04-14 13:10", True),
        ("Draft the customer announcement", "2025-04-10 11:00", "2025-04-22 17:00", "2025-04-22 09:50", False),
        ("Set up the adoption dashboard", "2025-04-16 15:30", "2025-05-02 17:00", "2025-05-05 14:25", False),
        ("Wave 2: go or no-go", "2025-05-06 09:20", "2025-05-13 12:00", "2025-05-13 11:15", True),
        ("Close out and hand over to support", "2025-05-20 10:05", "2025-06-06 17:00", "2025-06-04 16:40", False),
    ],
    "2025-06 Integration API beta": [
        ("Pick the beta partners", "2025-06-02 10:10", "2025-06-11 17:00", "2025-06-10 12:00", True),
        ("Publish the beta documentation", "2025-06-05 13:35", "2025-06-27 17:00", "2025-06-26 17:20", False),
        ("Hold the partner feedback calls", "2025-06-24 09:15", "2025-07-18 17:00", "2025-07-17 15:00", False),
        ("Decide on the rate limits for general availability", "2025-07-08 16:20", "2025-08-01 17:00", "2025-07-31 10:45", False),
        ("Summarise the beta results for the leads", "2025-07-22 11:50", "2025-08-08 12:00", None, False),
    ],
    "2025-08 File management launch": [
        ("Freeze the scope for launch", "2025-08-05 11:50", "2025-08-12 17:00", "2025-08-12 14:30", True),
        ("Sign off the launch checklist", "2025-08-11 09:40", "2025-09-12 17:00", "2025-09-12 16:10", True),
        ("Write the in-app announcement", "2025-08-19 15:05", "2025-09-10 17:00", "2025-09-09 11:25", False),
        ("Train customer service", "2025-08-26 10:30", "2025-09-11 12:00", "2025-09-11 12:40", False),
        ("Collect the first two weeks of usage numbers", "2025-09-16 09:10", "2025-10-17 17:00", None, False),
        ("Thank-you note to the launch team", "2025-09-17 17:25", None, None, False),
    ],
    "2025-09 Northwind onboarding": [
        ("Kick-off call with Northwind", "2025-09-03 13:20", "2025-09-09 15:00", "2025-09-09 15:50", True),
        ("Send the data import template", "2025-09-10 09:00", "2025-09-12 17:00", "2025-09-12 10:05", False),
        ("Agree the training dates", "2025-09-15 14:15", "2025-09-24 17:00", "2025-09-23 16:30", False),
        ("Check the first import with their admin", "2025-09-25 11:35", "2025-10-16 17:00", None, False),
        ("Plan the go-live call", "2025-10-06 10:00", "2025-10-30 17:00", None, True),
    ],
    "2025-09 Notification preferences": [
        ("Write the one-pager", "2025-09-17 11:00", "2025-09-22 17:00", "2025-09-22 09:15", False),
        ("Get the legal view on default opt-ins", "2025-09-19 15:40", "2025-10-03 17:00", "2025-10-02 13:55", True),
        ("Agree the digest schedule with Engineering", "2025-09-24 09:25", "2025-10-15 17:00", None, False),
        ("Draft the settings copy", "2025-10-01 13:00", "2025-10-21 17:00", None, False),
    ],
    "2025-10 Admin portal pilot": [
        ("Shortlist the pilot accounts", "2025-10-02 10:45", "2025-10-10 17:00", "2025-10-09 17:05", True),
        ("Write the pilot agreement with Legal", "2025-10-03 14:10", "2025-10-17 17:00", None, False),
        ("Set the success measures for the pilot", "2025-10-07 09:30", "2025-10-22 17:00", None, False),
        ("Book the pilot kick-off", "2025-10-09 11:15", "2025-10-24 12:00", None, False),
    ],
}

REQUEST_BODY = """Hi Deborah,

good news: we can start building the audit log export on 27 October. Mark and Ella will do the backend, Emily takes the admin screens.

Before we start I would like to have the design review. Could you put it in for Wednesday 22 October? One hour is enough, and any time between 15:00 and 18:00 suits Mark, Ella, Emily and me (they are all on this mail).

And three things we need from you:
- the list of event types that have to be in the export, by Friday 17 October
- your decision on the default file format, CSV or JSON, by Monday 20 October
- the names of two pilot customers, by Friday 24 October

Thanks,
Donna"""


def at(text):
    return datetime.strptime(text[:16].replace("T", " "), "%Y-%m-%d %H:%M")


def fmt(t):
    return t.strftime("%Y-%m-%d %H:%M")


def apply(w):
    first = lambda mail: w.one("select displayName from users where email = ?", mail)["displayName"].split()[0]

    # =====================================================================================
    # 1. The history
    # =====================================================================================

    # ---- review_preread_mail: the review meetings that the company has already (design,
    #      technical, roadmap, go-to-market, launch and post-launch reviews). Each gets the
    #      pointer line, an organizer (its first required attendee; the base data has none) and
    #      the organizer's mail to the other attendees. Left as they are, because they are not
    #      of the kind: contract reviews with a customer, the HR performance review, approval
    #      requests ('Decision Review', 'Approval Review', 'Review: <policy>'), sprint and
    #      backlog meetings.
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
        body = PREREAD_BODIES[e["id"] % 3].format(t=e["title"], d=text or "The open questions are as we discussed them last time.", n=org["name"].split()[0])
        w.mail.add_mail("Pre-read: " + e["title"], body, org["email"], others,
                        sent=fmt(created + timedelta(minutes=2 + e["id"] % 9)))

    # ---- review_preread_mail: the design reviews of Product, Engineering and Marketing: the
    #      event with the pointer line, and the organizer's mail a few minutes after she or he
    #      made the event.
    for i, (title, start, minutes, organizer, attendees, text) in enumerate(REVIEWS):
        s = at(start)
        created = (s - timedelta(days=2 + i % 4)).replace(hour=10 + i % 6, minute=(i * 13) % 60)
        w.calendar.add_event(title, start, fmt(s + timedelta(minutes=minutes)), attendees=attendees, organizer=organizer,
                             created=fmt(created), description=f"{text}\n\n{POINTER}",
                             bodyHtml=f"<p>{text}</p><p>{POINTER}</p>", isOnlineMeeting=i % 2, responseRequested=1,
                             responses={p: ("accepted" if (i + k) % 3 else "needsAction") for k, p in enumerate(attendees)})
        w.mail.add_mail("Pre-read: " + title, PREREAD_BODIES[i % 3].format(t=title, d=text, n=first(organizer)),
                        organizer, attendees, sent=fmt(created + timedelta(minutes=3 + i % 8)))

    # ---- project_list_name_prefix and project_list_standing_review: Deborah's lists. A project
    #      list is opened with its first task (the same minute); the standing lists have none.
    for name, opened, project in LISTS:
        w.todo.add_list(name, created=opened, default=(name == "Tasks"))
        if project:
            w.todo.add_task("Weekly review", list=name, created=opened, recurrence="weekly")
        for title, created, due, completed, important in TASKS[name]:
            w.todo.add_task(title, list=name, created=created, due=due, completed=completed, important=important)
    # an ordinary repeating task on a standing list
    w.todo.add_task("Submit the monthly expense claim", list="Tasks", created="2025-01-08 09:00", due="2025-10-31 17:00", recurrence="monthly")

    # =====================================================================================
    # 2. What the request needs
    # =====================================================================================
    request = w.mail.add_mail("Audit log export: we can start", REQUEST_BODY, a("donna.ford"),
                              [ME, a("mark.clark"), a("ella.chen"), a("emily.bailey")], sent="2025-10-13 15:40")
    return {"request": request}
