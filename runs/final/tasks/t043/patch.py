"""The world of t043: where the company's people put their time away, how meetings with customers are
filed, and what organizers of reviews sent round; then Lucas Wilson's mail about 23 October."""
import json
from datetime import datetime, timedelta

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
LINE = "Agenda sent by mail."
KEEPER = "olivia.anderson" + D
TEAMS = '{"displayName": "Microsoft Teams Meeting"}'


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Deborah's own time away in the last weeks: (title, start, end, all day, text, set up on)
MY_AWAY = [
    ("Vacation", "2025-09-22 00:00", "2025-09-27 00:00", 1, "Out the whole week, back on Monday 29 September.", "2025-08-29 10:12"),
    ("Business trip: Denver", "2025-10-01 00:00", "2025-10-03 00:00", 1, "On the road for the Denver partner days.", "2025-09-17 16:40"),
    ("Dentist", "2025-10-07 08:00", "2025-10-07 09:30", 0, "", "2025-10-02 08:55"),
    ("Day off", "2025-10-10 00:00", "2025-10-11 00:00", 1, "Personal day.", "2025-10-01 13:20"),
    ("Physiotherapy", "2025-10-13 07:30", "2025-10-13 08:30", 0, "", "2025-10-08 17:05"),
    ("Doctor's appointment", "2025-10-16 12:00", "2025-10-16 13:30", 0, "Back online at 13:30.", "2025-10-09 09:30"),
]

# Colleagues of other teams away in the same weeks: (title, start, end, all day, person, set up on)
THEIR_AWAY = [
    ("Conference: DataWorld Summit", "2025-10-02 00:00", "2025-10-03 00:00", 1, "george.nelson", "2025-09-12 11:00"),
    ("Doctor's appointment", "2025-10-08 09:00", "2025-10-08 11:00", 0, "caleb.cooper", "2025-10-03 15:45"),
    ("Day off", "2025-10-09 00:00", "2025-10-10 00:00", 1, "mark.clark", "2025-09-30 10:05"),
    ("Business trip: Chicago", "2025-10-15 00:00", "2025-10-18 00:00", 1, "mary.williams", "2025-10-06 14:20"),
    ("Vacation", "2025-10-20 00:00", "2025-10-25 00:00", 1, "owen.walker", "2025-09-24 09:10"),
    ("Out of office", "2025-10-17 13:00", "2025-10-17 17:00", 0, "jacob.levy", "2025-10-10 16:30"),
]

# Meetings with customers that colleagues and Deborah set up in the last weeks:
# (title, day, start, end, organizer, attendees, text, place or None for online)
CUSTOMER = [
    ("Roadmap Walkthrough: Tech Innovations LLC", "2025-10-09", "14:00", "14:45", "deborah.hamilton",
     ["terry.ferguson@microsoft.com", "lisa.lewis"],
     "What is coming in Q4 for the integrations Terry's team uses, and what moves to next year.", None),
    ("Support Check-in: Enterprise Software Co", "2025-10-15", "09:00", "09:30", "jacob.levy",
     ["madison.hicks@accounting.com", "deborah.hamilton"],
     "Open tickets of the month, and Madison's questions on the admin portal.", None),
    ("Customer Story Call: Cloud Services Inc", "2025-10-17", "10:00", "10:45", "caleb.cooper",
     ["mason.ward@dropbox.com", "deborah.hamilton", "lisa.white"],
     "Mason tells how his team rolled out the platform, for the website and the autumn newsletter.", "Room Juniper"),
]

# Reviews that colleagues of other teams set up in the last days, with Deborah among the people:
# (title, day, start, end, organizer, others, text, set up on, words of the organizer's mail)
REVIEWS = [
    ("Search Service Design Review", "2025-10-08", "15:00", "16:00", "cameron.wang", ["mark.clark", "amelia.brown"],
     "The design of the new search service: index layout, ranking signals, and what the admin portal queries.",
     "2025-10-02 10:20",
     "Hi all,\n\nthree points for Wednesday:\n1. index per tenant or shared index\n2. which ranking signals we keep "
     "from the old service\n3. the queries the admin portal needs on day one\n\nCameron"),
    ("Q4 Campaign Go-to-Market Review", "2025-10-15", "11:00", "12:00", "caleb.cooper", ["lisa.white", "dorothy.bryant"],
     "Messages, channels and dates of the Q4 campaign before the assets go to the agency.",
     "2025-10-08 15:05",
     "Hello,\n\n- the three messages we lead with\n- the channel split (paid search, partner newsletters, events)\n"
     "- the launch dates, and which feature claims Product has to confirm\n\nCaleb"),
]

WORDS = [
    "Hi all,\n\nfor \"{title}\" on {day}:\n\n{text}\n\nWe start with the open questions.\n\n{name}",
    "Hello everyone,\n\nhere is what we go through on {day} ({title}).\n\n{text}\n\nTell me before the session "
    "if a point is missing.\n\n{name}",
    "Hi,\n\n{title}, {day}. Points:\n\n{text}\n\nThanks,\n{name}",
    "Dear all,\n\n{text}\n\nThat is the plan for {title} on {day}.\n\n{name}",
]


def _organizer(row):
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
    cal = w.calendar.add_event
    work = w.one("select id from calendars where name = 'Work Calendar'")["id"]

    # ---- 1. The history ---------------------------------------------------------------------------
    # Time away. The base entries by which people mark themselves away (out of office, business travel,
    # conferences) all go to the Work Calendar; trainings, workshops and off-sites stay where they are.
    w.run("update calendar_events set calendarId = ? where showAs = 'oof' and (title = 'Out of Office' "
          "or title like 'Business Travel%' or title like 'Conference:%')", work)
    for title, start, end, allday, text, made in MY_AWAY:
        cal(title, start, end, calendar="Work Calendar", showAs="oof", isAllDay=allday, created=made,
            description=text or None, bodyHtml=f"<p>{text}</p>" if text else None, responseRequested=0)
    for title, start, end, allday, person, made in THEIR_AWAY:
        cal(title, start, end, organizer=person + D, calendar="Work Calendar", showAs="oof", isAllDay=allday,
            created=made, responseRequested=0)

    # Meetings with a customer's people: the Sales meetings of the base data (every meeting with an outside
    # guest that is no job interview), and those set up since the start of October in other teams.
    w.run("update calendar_events set categories = '[\"Customer\"]' where title not like 'Interview:%' and id in "
          "(select eventId from calendar_attendees where email not like '%" + D + "')")
    for title, day, start, end, org, people, text, place in CUSTOMER:
        people = _a(people)
        cal(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=org + D,
            responses={p: "accepted" for p in people}, description=text, categories=["Customer"],
            location=json.dumps({"displayName": place}) if place else TEAMS, isOnlineMeeting=0 if place else 1,
            responseRequested=1, created=w.shift(f"{day} 09:00", days=-6)[:16].replace("T", " "))
    for address, name in (("terry.ferguson@microsoft.com", "Terry Ferguson"), ("madison.hicks@accounting.com", "Madison Hicks"),
                          ("mason.ward@dropbox.com", "Mason Ward")):
        w.run("update calendar_attendees set name = ? where email = ?", name, address)
    # A customer's own invitation to Deborah: the customer set it up, so it carries nothing of ours.
    guest = "emily.anderson@zoom.us"
    cal("Quarterly check-in with CultivaCore", "2025-10-16 15:00", "2025-10-16 15:45",
        attendees=[ME, "gabriel.lopez" + D], organizer=guest,
        responses={ME: "accepted", "gabriel.lopez" + D: "tentative"},
        description="Emily wants to talk about renewal timing, the SSO question, and the roadmap items her team voted for.",
        location=TEAMS, responseRequested=1, created="2025-10-06 18:10")

    # Reviews: every meeting of the base data that is called a review (not the contract reviews with a
    # customer) gets its organizer, the time it was set up, the closing line, and what was sent round.
    reviews = w.q("select id, title, startDateTime, description, bodyHtml, organizer from calendar_events "
                  "where title like '%review%' and title not like 'Contract Review%' order by id")
    agenda = {}
    for r in reviews:
        people = [a["email"] for a in w.q("select email from calendar_attendees where eventId = ? order by id", r["id"])]
        organizer = _organizer(r) or (ME if ME in people else people[0])
        user = w.one("select displayName, givenName from users where lower(email) = lower(?)", organizer)
        made = _set_up(r["id"], r["startDateTime"])
        text = (r["description"] or "").strip()
        html = r["bodyHtml"] or ""
        html = html.replace("</body>", f"<p>{LINE}</p></body>") if "</body>" in html else html + f"<p>{LINE}</p>"
        columns = dict(description=(text + "\n\n" if text else "") + LINE, bodyHtml=html,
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
            text=text or "Where it stands, what is open, and what we have to decide.")
        sent = made + timedelta(minutes=3 + r["id"] % 7)
        agenda[r["id"]] = w.mail.add_mail("Agenda: " + r["title"], body, organizer, to, cc=[KEEPER],
                                          sent=sent.strftime("%Y-%m-%d %H:%M"), read=True)

    for title, day, start, end, org, others, text, made, words in REVIEWS:
        people = [ME] + _a(others)
        cal(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=org + D,
            responses={p: "accepted" for p in people}, created=made, description=text + "\n\n" + LINE,
            location=TEAMS, responseRequested=1)
        agenda[title] = w.mail.add_mail("Agenda: " + title, words, org + D, people, cc=[KEEPER],
                                        sent=w.shift(made, minutes=4 + len(title) % 6)[:16].replace("T", " "), read=True)

    # ---- 2. What the request needs: Lucas's mail -------------------------------------------------------
    request = w.mail.add_mail(
        "Thursday 23 October",
        "Hi Deborah,\n\n"
        "two things for Thursday 23 October, while I am at the board offsite:\n\n"
        "1. The design review of the new reporting module. Gabriel Lopez, Emily Bailey and Lisa Lewis have the "
        "drafts ready. One hour in the afternoon, between 13:00 and 17:00 UTC; call it 'Reporting Module Design "
        "Review'. We need decisions on the export formats, the scheduling screen and who may see which report.\n\n"
        "2. Noah Tucker, Operations Manager at Healthcare Solutions (noah.tucker@amazon.com), wants to see the new "
        "scheduled exports before their budget round. Please set up a 45-minute demo with him that morning, "
        "between 09:00 and 12:00 UTC, and put Mary Williams on it, she owns the account.\n\n"
        "Thanks,\nLucas",
        "lucas.wilson" + D, [ME], sent="2025-10-13 15:10")
    ids = {"request": request}
    # Three of the mails that went round for the reviews Deborah is in this and last week (for the reading path).
    ids["agenda1"] = agenda["Search Service Design Review"]
    ids["agenda2"] = agenda["Q4 Campaign Go-to-Market Review"]
    ids["agenda3"] = agenda[w.one("select id from calendar_events where title = 'Technical Review of New Admin Portal Integrations'")["id"]]
    return ids
