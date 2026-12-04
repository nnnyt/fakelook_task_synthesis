"""t003 (HR): the history of two conventions, and what the request needs.

- large_meeting_room (scope team HR, conditional): the in-office meetings that somebody of
  HR sets up have a place only when eight or more people take part, and then always the
  same one; other teams' meetings of that size are anywhere or nowhere.
- optional_invitation_response (scope user, conditional): how Deborah Hamilton has answered
  invitations depends on the type of her own attendee row.
"""

HR = ["olivia.anderson", "caleb.murphy", "grace.allen", "mark.alexander"]
TEAMS = {
    "Product": ["lucas.wilson", "richard.bennett", "emily.bailey", "lisa.lewis", "oliver.baker", "michelle.garcia",
                "evelyn.bailey", "madison.gomez", "ethan.bryant", "gabriel.lopez", "richard.wilson"],
    "Engineering": ["lucas.ward", "amelia.brown", "mark.peterson", "mark.clark", "karen.robinson", "cameron.wang",
                    "aria.hamilton", "richard.foster", "amelia.hill", "dorothy.bell", "andrew.torres", "mary.ford"],
    "Sales": ["cameron.bryant", "matthew.taylor", "stephanie.wilson", "mason.hamilton", "mary.williams",
              "luke.thompson", "ethan.coleman", "daniel.anderson", "elizabeth.foster"],
    "Marketing": ["joseph.moore", "caleb.cooper", "dorothy.bryant", "lisa.white", "penelope.alexander",
                  "aria.cooper", "thomas.mitchell"],
    "Operations": ["grace.watson", "ethan.murphy", "owen.walker", "logan.foster", "daniel.hall", "isaac.white",
                   "jack.washington", "amelia.levy", "ella.rodriguez"],
}
# The colleagues that HR invites: all teams, interleaved.
POOL = [p for i in range(12) for team in ("Product", "Engineering", "Operations", "Sales", "Marketing")
        for p in TEAMS[team][i:i + 1]] + ["david.washington", "william.fernandez", "jacob.levy", "lucas.fernandez"]

# (title, description): each title is held with few people in some weeks and with many in others.
HR_MEETINGS = [
    ("HR: Onboarding Workshop", "Walk through the first-week plan for the new joiners and who covers which part."),
    ("HR: Performance Review Calibration", "Compare the draft ratings across the groups before they go to the managers."),
    ("HR: Interviewer Training", "How we run structured interviews: the question bank, the scorecards, the debrief."),
    ("HR: Benefits Briefing", "What changes in the health and pension plans, and the dates for enrolment."),
    ("HR: Hiring Plan Review", "Open positions, pipeline per position and what moves to next quarter."),
    ("HR: Manager Training", "Feedback conversations: practice in pairs, then questions."),
    ("HR: Engagement Survey Review", "Results of the last pulse survey and the three follow-ups we commit to."),
    ("HR: Policy Update Session", "The revised travel and remote-work policies, with time for questions."),
    ("HR: Compensation Planning", "Salary bands and the budget for the next cycle."),
    ("HR: Recruiting Kickoff", "Kick off the search for the new positions: profile, panel and timeline."),
    ("HR: Learning Budget Planning", "Which courses and conferences the learning budget covers in the next half year."),
]
LARGE_SIZES = [8, 10, 12, 9, 8, 10, 11, 8, 9, 13, 8]
SMALL_SIZES = [6, 3, 7, 4, 7, 5]
LARGE_DAYS = [(0, 2, 3), (1, 2, 3), (0, 1, 3), (0, 1, 2)]
SMALL_DAYS = [(1, 3), (0, 2), (2, 6), (0, 1)]
LARGE_TIMES = [("09:30", 60), ("13:00", 90), ("15:00", 60), ("10:00", 120), ("14:30", 45), ("11:00", 60), ("16:00", 30)]
SMALL_TIMES = [("11:30", 60), ("16:00", 45), ("09:00", 90), ("14:00", 120), ("10:30", 30)]

OTHER_MEETINGS = [
    ("Product", "Product Roadmap Workshop", "Boardroom"),
    ("Engineering", "Engineering Architecture Review", None),
    ("Sales", "Sales Quarterly Kickoff", "Training Room"),
    ("Marketing", "Marketing Campaign Planning", "Forum Room"),
    ("Operations", "Operations Process Review", "Main Conference Room"),
    ("Engineering", "Engineering Incident Review Workshop", "Forum Room"),
    ("Product", "Product Discovery Planning", None),
    ("Sales", "Sales Territory Planning", "Boardroom"),
    ("Operations", "Operations Capacity Planning", "Training Room"),
    ("Marketing", "Marketing Brand Workshop", "Meeting Room 2"),
    ("Product", "Product Launch Readiness Review", "Forum Room"),
    ("Engineering", "Engineering Quarterly Planning", "Boardroom"),
    ("Sales", "Sales Enablement Workshop", "Training Room"),
]
OTHER_SIZES = [9, 8, 11, 10, 8, 8, 12]
OTHER_TIMES = [("10:30", 90), ("15:30", 60), ("09:00", 60), ("13:30", 120)]

WEEKS = 13                      # Tuesday 15 July to Monday 13 October
FIRST = "2025-07-15 00:00"


def addr(name):
    return name + "@cultivacore.com"


def apply(w):
    me = w.me["email"]

    def when(week, day, clock, minutes):
        start = w.shift(w.shift(FIRST, days=7 * week + day)[:10] + " " + clock)
        return start, w.shift(start, minutes=minutes)

    def answers(people, n):
        # Past meetings: nearly everybody had accepted.
        return {p: ("tentative" if (i + n) % 9 == 4 else "declined" if (i + n) % 14 == 9 else "accepted")
                for i, p in enumerate(people)}

    # ---- 1. The history ---------------------------------------------------------------
    # HR's in-office meetings, three with eight or more people and two smaller ones in each
    # week, held by all four people of HR on the default calendar.
    n = 0
    for week in range(WEEKS):
        slots = [("large", d, i) for i, d in enumerate(LARGE_DAYS[week % 4])] + \
                [("small", d, i) for i, d in enumerate(SMALL_DAYS[week % 4])]
        for sort, day, i in slots:
            if sort == "large":
                size = LARGE_SIZES[(3 * week + i) % len(LARGE_SIZES)]
                clock, minutes = LARGE_TIMES[(3 * week + i) % len(LARGE_TIMES)]
                title, text = HR_MEETINGS[(3 * week + i) % len(HR_MEETINGS)]
                organizer = HR[(week + i) % 4]
            else:
                size = SMALL_SIZES[(2 * week + i) % len(SMALL_SIZES)]
                clock, minutes = SMALL_TIMES[(2 * week + i) % len(SMALL_TIMES)]
                title, text = HR_MEETINGS[(3 * week + i + 5) % len(HR_MEETINGS)]
                organizer = HR[(week + i + 2) % 4]
            others = [HR[(HR.index(organizer) + 1 + n % 3) % 4]] if size > 2 else []
            k = (7 * n) % len(POOL)
            others += [p for p in POOL[k:] + POOL[:k]][:size - 1 - len(others)]
            people = [addr(p) for p in others]
            if n % 5 == 2:                       # some of them she took part in herself
                people[-1] = me
            start, end = when(week, day, clock, minutes)
            columns = dict(isOnlineMeeting=0, description=text)
            if sort == "large":
                columns["location"] = "Auditorium"
            w.calendar.add_event(title, start, end, attendees=people, organizer=addr(organizer),
                                 responses={p: ("accepted" if p == me else a) for p, a in answers(people, n).items()},
                                 **columns)
            n += 1

    # Other teams' in-office meetings of the same size, one a week: any place, or none.
    for week in range(WEEKS):
        team, title, place = OTHER_MEETINGS[week]
        size = OTHER_SIZES[week % len(OTHER_SIZES)]
        clock, minutes = OTHER_TIMES[week % len(OTHER_TIMES)]
        members = TEAMS[team]
        k = (5 * week) % len(POOL)
        fill = [p for p in POOL[k:] + POOL[:k] if p not in members]
        people = [addr(p) for p in (members[1:] + fill)[:size - 1]]
        start, end = when(week, (week + 1) % 4, clock, minutes)
        columns = dict(isOnlineMeeting=0, description=title + ": agenda in the team channel.")
        if place:
            columns["location"] = place
        w.calendar.add_event(title, start, end, attendees=people, organizer=addr(members[0]),
                             responses=answers(people, week), **columns)

    # Her answered invitations are the meetings of the base data that she attends (all
    # 'required' and 'accepted'). In every week (Tuesday to Monday), past and coming, on the
    # first, third, fifth ... of them in order of time her own attendee row becomes the other
    # sort. The application lists such a meeting only when it is on her default calendar, so
    # these are put there; the others stay on the three calendars. Left out: the company-wide
    # weekly meeting, all-day events, HR's meetings above, and anything she organizes.
    rows = w.q(
        "select a.id as row, e.id as event, cast((julianday(substr(e.startDateTime, 1, 10)) - julianday('2024-01-02')) / 7 as integer) as week "
        "from calendar_attendees a join calendar_events e on e.id = a.eventId "
        "where a.email = ? and a.type = 'required' and a.status = 'accepted' and e.isAllDay = 0 "
        "and e.title not like 'Weekly Team Meeting%' and e.title not like 'HR: %' "
        "and (e.organizer is null or e.organizer not like '%' || ? || '%') "
        "order by e.startDateTime, e.id", me, me)
    seen = {}
    for r in rows:
        i = seen[r["week"]] = seen.get(r["week"], -1) + 1
        if i % 2 == 0:
            w.update("calendar_attendees", "id = ?", (r["row"],), type="optional", status="declined")
            w.update("calendar_events", "id = ?", (r["event"],), calendarId=1)
    # The one optional invitation of the base data that she had accepted (February 2025).
    w.update("calendar_attendees", "email = ? and type = 'optional' and status = 'accepted'", (me,),
             status="declined")

    # ---- 2. What the request needs ----------------------------------------------------
    # Five invitations from colleagues that she has not answered: four in the week of 20 to
    # 24 October, one in the week after.
    pricing = w.calendar.add_event(
        "Q4 Pricing Experiment: Kickoff", "2025-10-20 10:30", "2025-10-20 11:15",
        attendees=[me, addr("lucas.wilson"), addr("mark.clark"), addr("isaac.white"), addr("mary.williams")],
        organizer=addr("cameron.wang"),
        responses={addr("lucas.wilson"): "accepted", addr("mark.clark"): "accepted", addr("isaac.white"): "tentative",
                   addr("mary.williams"): "accepted"},
        created="2025-10-08 09:20", isOnlineMeeting=1,
        description="Scope of the pricing experiment for Q4: the three variants, the segments and the dates.")
    deprecation = w.calendar.add_event(
        "API v1 Deprecation: Timeline Review", "2025-10-21 12:15", "2025-10-21 13:00",
        attendees=[me, addr("amelia.hill"), addr("andrew.torres")], organizer=addr("richard.bennett"), optional=[me],
        calendar="Work Calendar",
        responses={addr("amelia.hill"): "accepted", addr("andrew.torres"): "accepted"},
        created="2025-10-09 14:05", isOnlineMeeting=1,
        description="The dates for switching off API v1 and what we tell the customers that still use it.")
    critique = w.calendar.add_event(
        "Onboarding Flow Redesign: Design Critique", "2025-10-23 12:30", "2025-10-23 13:15",
        attendees=[me, addr("lisa.lewis"), addr("madison.gomez")], organizer=addr("emily.bailey"),
        calendar="Team Calendar",
        responses={addr("lisa.lewis"): "accepted", addr("madison.gomez"): "accepted"},
        created="2025-10-10 11:30", isOnlineMeeting=0,
        description="Second round on the redesigned onboarding flow before it goes to engineering.")
    messaging = w.calendar.add_event(
        "Recommendation Engine Launch: Messaging Session", "2025-10-24 13:30", "2025-10-24 14:30",
        attendees=[me, addr("caleb.cooper"), addr("lisa.white"), addr("oliver.baker"), addr("stephanie.wilson"),
                   addr("aria.cooper")],
        organizer=addr("joseph.moore"), optional=[me],
        responses={addr("caleb.cooper"): "accepted", addr("lisa.white"): "accepted", addr("oliver.baker"): "accepted",
                   addr("stephanie.wilson"): "tentative", addr("aria.cooper"): "accepted"},
        created="2025-10-10 16:45", isOnlineMeeting=1,
        description="Marketing presents the messaging for the launch and collects comments.")
    later = w.calendar.add_event(
        "Support Portal Metrics: Monthly Readout", "2025-10-27 10:00", "2025-10-27 11:00",
        attendees=[me, addr("jacob.levy"), addr("evelyn.bailey")], organizer=addr("matthew.kelly"), optional=[me],
        responses={addr("jacob.levy"): "accepted", addr("evelyn.bailey"): "accepted"},
        created="2025-10-13 10:15", isOnlineMeeting=1,
        description="Ticket volume and resolution times of the support portal in October.")

    # The mail that asks for the meeting.
    request = w.mail.add_mail(
        "Interviewer training for the product hiring panel",
        "Hi Deborah,\n\n"
        "as agreed on Friday: could you send out the calendar invitation for the interviewer training of your "
        "hiring panel? I am at the conference until Wednesday and cannot get at the calendar from here. It is one "
        "of our HR sessions, so please call it \"HR: Interviewer Training\"; Caleb and I run it, in person at the "
        "office.\n\n"
        "Thursday 23 October, 14:00 to 15:30.\n\n"
        "Please invite Caleb Murphy and me, Lucas Wilson, Richard Bennett, Emily Bailey, Oliver Baker, "
        "Michelle Garcia, Lisa Lewis, Cameron Wang and Donna Ford - and yourself, of course.\n\n"
        "Thanks,\nOlivia",
        sender=addr("olivia.anderson"), to=[me], sent="2025-10-13 15:20")
    return {"request": request, "pricing": pricing, "deprecation": deprecation, "critique": critique,
            "messaging": messaging, "later": later}
