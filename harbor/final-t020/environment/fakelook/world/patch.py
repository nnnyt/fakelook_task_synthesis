"""The world of t020: the company's open sessions and weekly series since August, and Deborah's own days away."""

D = "@cultivacore.com"
POINTER = "Open to everyone - see the announcement in All Company > Announcements."


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Sessions open to the whole company, set up by people of seven teams.
# (title, day, start, end, organizer, co-presenters, place, text, set up on, words of the note in the channel)
SESSIONS = [
    ("Brown Bag: Reading Customer Health Scores", "2025-08-07", "12:00", "12:45", "matthew.kelly", ["jacob.levy"], None,
     "Matthew and Jacob show how the health score of an account is put together and what moves it.",
     "2025-07-31 14:10", "{t} - Thursday 7 August, 12:00 UTC, online. Bring your lunch, questions welcome."),
    ("Town Hall: Benefits Enrollment Q&A", "2025-08-20", "16:00", "17:00", "olivia.anderson", ["caleb.murphy"], "Atrium",
     "Questions and answers on this year's enrollment. Send questions ahead to Olivia if you like.",
     "2025-08-12 09:35", "Next up: {t}, Wednesday 20 August at 16:00 UTC in the Atrium and online."),
    ("Open Training: Expense Tool Basics", "2025-09-03", "10:00", "11:00", "david.washington", ["george.nelson"], None,
     "How to file, split and approve expenses in the new tool. For everybody who files expenses.",
     "2025-08-26 15:20", "{t} | 3 September, 10:00-11:00 UTC | online, link in the calendar entry."),
    ("Brown Bag: Admin Portal Preview", "2025-09-18", "12:00", "12:45", "deborah.hamilton", ["gabriel.lopez"], None,
     "A first look at the admin portal before the launch, with time for questions.",
     "2025-09-11 11:05", "{t} - Thursday 18 September, 12:00 UTC. Gabriel and I show where the portal stands."),
    ("Company Workshop: Writing Bug Reports Engineers Love", "2025-09-26", "14:00", "15:30", "cameron.wang", ["mark.clark"],
     "Room Cedar", "Hands-on: what a report needs so that it can be fixed on the first pass.",
     "2025-09-17 16:40", "On 26 September, 14:00 UTC, Room Cedar: {t}. Laptops needed."),
    ("Open Training: Security Awareness Refresher", "2025-10-02", "09:00", "10:00", "amelia.brown", ["andrew.torres"], None,
     "The yearly refresher: phishing, passwords, lost devices.",
     "2025-09-24 10:15", "{t}, Thursday 2 October 09:00 UTC, online. Counts as this year's refresher."),
    ("Brown Bag: Inside the Fulfilment Flow", "2025-10-08", "12:00", "12:45", "logan.foster", ["isaac.white"], None,
     "From order to delivery: what Operations does at each step, and where things get stuck.",
     "2025-10-01 13:30", "{t} - Wed 8 October, 12:00 UTC, online. Logan and Isaac walk through an order end to end."),
    ("Company Workshop: Storytelling with Campaign Data", "2025-10-10", "10:00", "11:30", "caleb.cooper", ["lisa.white"],
     "Room Birch", "Turning campaign numbers into a story that a customer remembers.",
     "2025-10-03 09:50", "Friday 10 October, 10:00 UTC, Room Birch: {t}. Twenty seats, first come first served."),
    ("Town Hall: Q4 Priorities", "2025-10-22", "15:00", "16:00", "amelia.levy", ["ella.rodriguez"], "Atrium",
     "What the company focuses on in the last three months of the year.",
     "2025-10-09 17:05", "{t} - Wednesday 22 October, 15:00 UTC, Atrium and online."),
]

# Weekly series that were newly set up, in four teams. The last date is the day of the last meeting.
# (title, first day, start, end, weekday, last day, organizer, attendees, text)
SERIES = [
    ("Sales Pipeline Check-in", "2025-08-21", "13:00", "13:30", "thursday", "2025-10-09", "stephanie.wilson",
     ["luke.thompson", "mary.williams"], "Open deals and what moved since last week."),
    ("Design Office Hours", "2025-09-02", "15:00", "15:30", "tuesday", "2025-10-21", "oliver.baker",
     ["lisa.lewis", "gabriel.lopez", "deborah.hamilton"], "Bring a screen or a question."),
    ("Operations Weekly Sync", "2025-09-22", "11:00", "11:30", "monday", "2025-11-10", "owen.walker",
     ["logan.foster", "grace.watson", "daniel.hall"], "Open orders, vendor issues, staffing for the week."),
    ("Platform Standup", "2025-10-01", "09:15", "09:30", "wednesday", "2025-11-19", "cameron.wang",
     ["mark.clark", "amelia.brown"], "What is blocked on the platform side."),
]

# Deborah's own days and hours away: only she is on the entry.
# (title, start, end, all day, text)
ABSENCES = [
    ("Vacation", "2025-08-11 00:00", "2025-08-16 00:00", 1, "Back on Monday 18 August."),
    ("Dentist", "2025-09-25 15:00", "2025-09-25 17:00", 0, None),
    ("Business trip: customer visit in Chicago", "2025-09-30 00:00", "2025-10-02 00:00", 1,
     "Two days on site at the customer. Back in the office on Thursday."),
    ("Doctor's appointment", "2025-10-07 08:30", "2025-10-07 10:00", 0, None),
    ("Day off", "2025-10-10 00:00", "2025-10-11 00:00", 1, None),
    ("Doctor's appointment (follow-up)", "2025-10-17 08:30", "2025-10-17 09:30", 0, None),
]


def apply(w):
    me = w.me["email"]

    # 1. The history.
    # The standing thread in All Company > Announcements, and the open sessions with their notes in it.
    thread = w.teams.add_channel_message("All Company", "Announcements", "Upcoming sessions across the company.",
                                         "olivia.anderson" + D, "2025-07-28 09:00", subject="Upcoming sessions")
    for title, day, start, end, organizer, others, place, text, created, note in SESSIONS:
        columns = dict(description=text + "\n\n" + POINTER, isOnlineMeeting=0 if place else 1, responseRequested=1)
        if place:
            columns["location"] = place
        people = _a(others)
        w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
                             responses={p: "accepted" for p in people}, created=created, **columns)
        w.teams.add_channel_message("All Company", "Announcements", note.format(t=title), organizer + D,
                                    w.shift(created, minutes=7 + len(title) % 9), reply_to=thread)

    # The weekly series of the last months.
    series = []
    for title, day, start, end, weekday, last, organizer, others, text in SERIES:
        people = _a(others)
        series += w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
                             responses={p: "accepted" for p in people},
                             recurrence={"type": "weekly", "interval": 1, "daysOfWeek": [weekday], "endDate": last},
                             description=text, responseRequested=1),
    # The two series of the base data. Their rule starts on 14 October, so the first meetings are those of 20 and
    # 15 October: the series get these days as their start, and end like the others.
    for event, first, last in ((1, "2025-10-20", "2025-12-08"), (4, "2025-10-15", "2025-12-03")):
        row = w.one("select startDateTime, endDateTime from calendar_events where id = ?", event)
        w.update("calendar_events", "id = ?", (event,), startDateTime=first + row["startDateTime"][10:],
                 endDateTime=first + row["endDateTime"][10:])
        w.update("recurrence_rules", "eventId = ?", (event,),
                 range='{"type": "endDate", "startDate": "%s", "endDate": "%s"}' % (first, last))

    # Deborah's absences. The conference of September (event 102 of the base data) sits with the others.
    for title, start, end, all_day, text in ABSENCES:
        columns = dict(showAs="oof", isAllDay=all_day, isOnlineMeeting=0, responseRequested=0)
        if text:
            columns["description"] = text
        w.calendar.add_event(title, start, end, calendar="Team Calendar", **columns)
    w.update("calendar_events", "id = 102", calendarId=w.one("select id from calendars where name = 'Team Calendar'")["id"])

    # 2. What the request needs: Owen's mail.
    request = w.mail.add_mail(
        "Vendor onboarding rollout: three things for your calendar",
        "Hi Deborah,\n\n"
        "thanks for taking the product side of the new vendor onboarding process. Since the rollout runs under your "
        "name, could you set up three things on your side?\n\n"
        "1. The walkthrough for the whole company: 'Vendor Onboarding Walkthrough', one hour on Wednesday 29 October, "
        "any time between 14:00 and 17:00 UTC that is free in your calendar. It is open to everyone, people simply "
        "drop in. Put only Grace Watson and me on the invitation, we present with you.\n\n"
        "2. A weekly check-in for the working group: you, Grace Watson, Daniel Hall and me, Thursdays 15:00 to 15:30 "
        "UTC, the first one on 30 October. 'Vendor Onboarding Check-in' would do as the title.\n\n"
        "3. On Friday 31 October you are with us at the Reno distribution center for the whole day, to see receiving "
        "first hand. Please mark yourself as away for that day. Nobody else needs to be on that entry, Grace meets "
        "you at the gate.\n\n"
        "Thanks,\nOwen",
        "owen.walker" + D, [me], sent="2025-10-13 15:40")
    return {"request": request, "thread": thread, "series_sales": series[0], "series_design": series[1],
            "series_operations": series[2], "series_platform": series[3]}
