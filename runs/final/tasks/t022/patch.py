"""The world of t022: the company's reviews with what their organizers sent round, and the sessions open to everybody."""
import json
from datetime import datetime, timedelta

D = "@cultivacore.com"
READ_LINE = "Pre-read sent by mail - please read it before the session."
OPEN_LINE = "Open to everyone - see the announcement in All Company > Announcements."


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Reviews that other teams organized and that Deborah was asked to.
# (title, day, start, end, organizer, other attendees, place, text, set up on, words of the organizer's mail)
REVIEWS = [
    ("Billing Service Design Review", "2025-09-30", "10:00", "11:00", "cameron.wang", ["mark.clark", "amelia.brown"], None,
     "The design of the new billing service: data model, retries, and what the admin portal needs from it.",
     "2025-09-24 10:20",
     "Hi all,\n\nthe design document for the billing service is below in short. Three open points: how invoices are "
     "versioned, how often a failed charge is retried, and which fields the admin portal reads directly. Please come "
     "with an opinion on each.\n\nCameron"),
    ("Warehouse Scanner Rollout: Post-Launch Review", "2025-10-07", "14:00", "14:45", "logan.foster",
     ["isaac.white", "jack.washington", "ethan.murphy"], "Room Cedar",
     "Four weeks with the new handheld scanners: error rates, battery complaints, and the picking times per shift.",
     "2025-10-01 09:40",
     "Hello everyone,\n\nIsaac's numbers for the first four weeks: scan errors are down from 2.1% to 0.6%, picking time "
     "per order is flat, and we have 14 battery complaints, all from the night shift. I would like to spend most of "
     "the time on the batteries and on what Product can change in the scanning screen.\n\nLogan"),
    ("Autumn Campaign Go-to-Market Review", "2025-10-09", "11:00", "12:00", "caleb.cooper", ["lisa.white", "dorothy.bryant"], None,
     "Messaging, channels and the launch calendar of the autumn campaign, before the assets go to the agency.",
     "2025-10-02 15:05",
     "Hi Deborah, Lisa, Dorothy,\n\nhere is where the autumn campaign stands: the three messages we want to lead with, "
     "the channel split (60% paid search, 25% partner newsletters, 15% events), and the dates. Deborah, please check "
     "the feature claims in message two before Thursday.\n\nCaleb"),
    ("Help Center Redesign: Design Review", "2025-10-16", "15:00", "15:45", "jacob.levy", ["matthew.kelly", "s.wilson"], None,
     "The new structure of the help center: navigation, search, and the contact form.",
     "2025-10-08 13:30",
     "Hi all,\n\nthe proposal in short: five top-level topics instead of eleven, search on every page, and the contact "
     "form only after two articles were offered. Screens of all three are in the team drive under Help Center. "
     "Please look at the navigation first, that is where we disagree most.\n\nJacob"),
    ("Expense Tool Roadmap Review", "2025-10-17", "13:00", "13:30", "david.washington", ["george.nelson"], None,
     "What the expense tool gets in the next two quarters, and what we drop.",
     "2025-10-10 10:10",
     "Deborah, George,\n\nthe list for the next two quarters: card feed import, mileage, approval by delegate. Dropped "
     "for now: per-diem tables and the mobile scan. I put a short reason next to each. Tell me on Friday where you "
     "see it differently.\n\nDavid"),
]

# Sessions open to the whole company, set up by people of seven teams.
# (title, day, start, end, organizer, co-presenters, place, text, set up on, subject in the channel, words in the channel)
SESSIONS = [
    ("Brown Bag: Reading Customer Health Scores", "2025-08-07", "12:00", "12:45", "matthew.kelly", ["jacob.levy"], None,
     "Matthew and Jacob show how the health score of an account is put together and what moves it.",
     "2025-07-31 14:10", "{t}", "Thursday 7 August, 12:00 UTC, online. Bring your lunch, questions welcome."),
    ("Town Hall: Benefits Enrollment Q&A", "2025-08-20", "16:00", "17:00", "olivia.anderson", ["caleb.murphy"], "Atrium",
     "Questions and answers on this year's enrollment. Send questions ahead to Olivia if you like.",
     "2025-08-12 09:35", "{t}", "Wednesday 20 August at 16:00 UTC in the Atrium and online. Caleb and I answer whatever you ask."),
    ("Open Training: Expense Tool Basics", "2025-09-03", "10:00", "11:00", "david.washington", ["george.nelson"], None,
     "How to file, split and approve expenses in the new tool. For everybody who files expenses.",
     "2025-08-26 15:20", "{t} (3 September)", "3 September, 10:00-11:00 UTC, online, link in the calendar entry."),
    ("Brown Bag: A First Look at the Admin Portal", "2025-09-18", "12:00", "12:45", "deborah.hamilton", ["gabriel.lopez"], None,
     "Where the admin portal stands before the launch, with time for questions.",
     "2025-09-11 11:05", "{t}", "Thursday 18 September, 12:00 UTC. Gabriel and I show where the portal stands."),
    ("Company Workshop: Writing Bug Reports Engineers Love", "2025-09-26", "14:00", "15:30", "cameron.wang", ["mark.clark"],
     "Room Cedar", "Hands-on: what a report needs so that it can be fixed on the first pass.",
     "2025-09-17 16:40", "{t}", "On 26 September, 14:00 UTC, Room Cedar. Laptops needed."),
    ("Open Training: Security Awareness Refresher", "2025-10-02", "09:00", "10:00", "amelia.brown", ["andrew.torres"], None,
     "The yearly refresher: phishing, passwords, lost devices.",
     "2025-09-24 10:15", "{t}", "Thursday 2 October 09:00 UTC, online. Counts as this year's refresher."),
    ("Brown Bag: Inside the Fulfilment Flow", "2025-10-08", "12:00", "12:45", "logan.foster", ["isaac.white"], None,
     "From order to delivery: what Operations does at each step, and where things get stuck.",
     "2025-10-01 13:30", "{t} - 8 October", "Wed 8 October, 12:00 UTC, online. Isaac and I walk through an order end to end."),
    ("Company Workshop: Storytelling with Campaign Data", "2025-10-10", "10:00", "11:30", "caleb.cooper", ["lisa.white"],
     "Room Birch", "Turning campaign numbers into a story that a customer remembers.",
     "2025-10-03 09:50", "{t}", "Friday 10 October, 10:00 UTC, Room Birch. Twenty seats, first come first served."),
    ("Town Hall: Q4 Priorities", "2025-10-21", "16:00", "17:00", "amelia.levy", ["ella.rodriguez"], "Atrium",
     "What the company focuses on in the last three months of the year.",
     "2025-10-09 17:05", "{t}", "Tuesday 21 October, 16:00 UTC, Atrium and online."),
]

# How the organizers of the reviews of the base data worded what they sent round.
WORDS = [
    "Hi all,\n\nbefore we meet for \"{title}\" on {day}, please go through the notes below.\n\n{text}\n\n"
    "Bring your questions, we go straight into the discussion.\n\n{name}",
    "Hello everyone,\n\nhere is the reading for {day} ({title}).\n\n{text}\n\nIf something is missing, tell me before "
    "the session and I will add it.\n\n{name}",
    "Hi,\n\nfor {title}, {day}: the points we will decide on are these.\n\n{text}\n\nTen minutes of reading, so that "
    "we do not spend the session on it.\n\nThanks,\n{name}",
    "Dear all,\n\n{text}\n\nThat is the background for {title} on {day}. Numbers and screens are in the team drive, "
    "the summary above is what you need to have read.\n\n{name}",
]


def _organizer(row):
    """The mail address in calendar_events.organizer, which the base data writes in two forms."""
    text = row["organizer"]
    if not text:
        return None
    if text.startswith("{"):
        d = json.loads(text)
        return (d.get("emailAddress") or d).get("address")
    return text


def _set_up(event_id, start):
    """When a review of the base data was put on the calendar: some working days before it, and before today."""
    day = datetime.strptime(start[:10], "%Y-%m-%d") - timedelta(days=3 + event_id % 8)
    latest = datetime(2025, 10, 10) - timedelta(days=event_id % 17)
    day = min(day, latest)
    while day.weekday() > 4:
        day -= timedelta(days=1)
    return day.replace(hour=9 + event_id % 8, minute=(event_id * 7) % 60)


def apply(w):
    me = w.me["email"]

    # 1. The history.
    # The reviews of the base data (every meeting that is called a review, but not the contract reviews with a
    # customer): who organized it, when it was set up, and what the organizer sent the people in it.
    reviews = w.q("select id, title, startDateTime, description, bodyHtml, organizer from calendar_events "
                  "where title like '%review%' and title not like 'Contract Review%' order by id")
    for r in reviews:
        people = [a["email"] for a in w.q("select email from calendar_attendees where eventId = ? order by id", r["id"])]
        organizer = _organizer(r) or (me if me in people else people[0])
        user = w.one("select displayName, givenName from users where lower(email) = lower(?)", organizer)
        made = _set_up(r["id"], r["startDateTime"])
        text = (r["description"] or "").strip()
        html = r["bodyHtml"] or ""
        line = f"<p>{READ_LINE}</p>"
        html = html.replace("</body>", line + "</body>") if "</body>" in html else html + line
        columns = dict(description=(text + "\n\n" if text else "") + READ_LINE, bodyHtml=html,
                       createdDateTime=w.iso(made.strftime("%Y-%m-%d %H:%M")),
                       lastModifiedDateTime=w.iso(made.strftime("%Y-%m-%d %H:%M")))
        if not r["organizer"]:
            columns["organizer"] = json.dumps({"emailAddress": {"name": user["displayName"], "address": organizer}})
        w.update("calendar_events", "id = ?", (r["id"],), **columns)
        to = [p for p in people if p.lower() != organizer.lower()]
        if not to:
            continue
        day = datetime.strptime(r["startDateTime"][:10], "%Y-%m-%d").strftime("%-d %B")
        body = WORDS[r["id"] % len(WORDS)].format(
            title=r["title"], day=day, name=user["givenName"] or user["displayName"].split()[0],
            text=text or "The current state, what is open, and what we have to decide.")
        sent = made + timedelta(minutes=3 + r["id"] % 7)
        w.mail.add_mail("Pre-read: " + r["title"], body, organizer, to, sent=sent.strftime("%Y-%m-%d %H:%M"), read=True)

    # Reviews of other teams in the last weeks, with Deborah in them.
    for title, day, start, end, organizer, others, place, text, created, words in REVIEWS:
        people = [me] + _a(others)
        columns = dict(description=text + "\n\n" + READ_LINE, isOnlineMeeting=0 if place else 1, responseRequested=1)
        if place:
            columns["location"] = place
        w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
                             responses={p: "accepted" for p in people}, created=created, **columns)
        w.mail.add_mail("Pre-read: " + title, words, organizer + D, people,
                        sent=w.shift(created, minutes=4 + len(title) % 6), read=True)

    # The sessions open to the whole company, and what their organizers wrote in All Company > Announcements.
    for title, day, start, end, organizer, others, place, text, created, subject, words in SESSIONS:
        columns = dict(description=text + "\n\n" + OPEN_LINE, isOnlineMeeting=0 if place else 1, responseRequested=1)
        if place:
            columns["location"] = place
        people = _a(others)
        w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
                             responses={p: "accepted" for p in people}, created=created, **columns)
        newest = w.teams.add_channel_message("All Company", "Announcements", words, organizer + D,
                                             w.shift(created, minutes=7 + len(title) % 9), subject=subject.format(t=title))
    # The all-hands of February (event 213 of the base data) is such a session too.
    hall = w.one("select id, bodyHtml from calendar_events where title = 'CultivaCore All Hands'")
    w.update("calendar_events", "id = ?", (hall["id"],), description=OPEN_LINE,
             bodyHtml=(hall["bodyHtml"] or "").replace("</body>", f"<p>{OPEN_LINE}</p></body>"),
             createdDateTime=w.iso("2025-02-12 10:00"), lastModifiedDateTime=w.iso("2025-02-12 10:00"))
    w.teams.add_channel_message("All Company", "Announcements",
                                "Wednesday 26 February, 15:30 UTC, half an hour. Questions ahead of time to Ella or me.",
                                "amelia.levy" + D, "2025-02-12 10:12", subject="CultivaCore All Hands")

    # 2. What the request needs: Owen's mail.
    request = w.mail.add_mail(
        "Returns portal: two dates for your calendar",
        "Hi Deborah,\n\n"
        "the returns portal has been live for three weeks now. Since the launch ran under your name, could you set up "
        "two things on your side?\n\n"
        "1. A look back with the people who run it day to day: Grace Watson, Daniel Hall, Isaac White and me. "
        "'Returns Portal Post-Launch Review', 45 minutes on Thursday 23 October, any time between 10:00 and 13:00 UTC "
        "that is free in your calendar. I would like us to go through the return volumes of the first three weeks "
        "(1,240 returns, 31% of them still by phone), the label printing problem at the Reno dock, and what has to "
        "change before the holiday peak.\n\n"
        "2. A brown bag for the whole company, so that Sales and Customer Service see what a customer goes through "
        "now: 'Brown Bag: The Returns Portal in Practice', Tuesday 28 October, 12:00 to 12:45 UTC. It is open to "
        "everyone, people simply drop in. Put only Logan Foster and me on the invitation, we present with you.\n\n"
        "Thanks,\nOwen",
        "owen.walker" + D, [me], sent="2025-10-13 15:40")
    return {"request": request, "announcement": newest}
