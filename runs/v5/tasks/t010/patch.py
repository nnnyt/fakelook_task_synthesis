"""The world of t010: weekly series that run for a fixed stretch, outside contacts filed by surname,
and Emily Bailey's mail about a new person at Healthcare Solutions."""

C = "@cultivacore.com"

# title, first meeting, end time, the day the series ends, organizer, attendees, other columns
SERIES = [
    # series that have run out
    ("Product Weekly Sync", "2025-08-12 09:30", "10:00", "2025-09-30", "lucas.wilson",
     ["deborah.hamilton", "emily.bailey", "oliver.baker"],
     dict(location="Room 2", isOnlineMeeting=0, description="Roadmap changes, open decisions, who needs what from whom.")),
    ("Platform Office Hours", "2025-08-14 11:00", "12:00", "2025-10-02", "cameron.wang",
     ["amelia.brown", "mark.peterson"],
     dict(description="Drop in with questions about the platform APIs.")),
    ("Campaign Standup", "2025-08-18 08:45", "09:00", "2025-10-06", "caleb.cooper",
     ["dorothy.bryant", "lisa.white", "aria.cooper"], dict()),
    ("Pipeline Check-in", "2025-08-06 14:00", "14:45", "2025-09-24", "cameron.bryant",
     ["stephanie.wilson", "luke.thompson"],
     dict(location="Sales corner", isOnlineMeeting=0, description="Open deals by stage.")),
    # series that are running
    ("Product Weekly Sync", "2025-10-07 09:30", "10:00", "2025-11-25", "lucas.wilson",
     ["deborah.hamilton", "emily.bailey", "oliver.baker", "michelle.garcia"],
     dict(location="Room 2", isOnlineMeeting=0, description="Roadmap changes, open decisions, who needs what from whom.")),
    ("Platform Office Hours", "2025-10-09 11:00", "12:00", "2025-11-27", "cameron.wang",
     ["amelia.brown", "karen.robinson"],
     dict(description="Drop in with questions about the platform APIs.")),
    ("Month-End Close Check-in", "2025-09-22 13:00", "13:30", "2025-11-10", "david.washington",
     ["william.fernandez"], dict(description="Accruals, open invoices, blockers for the close.")),
    ("Recruiting Sync", "2025-09-12 10:15", "10:45", "2025-10-31", "olivia.anderson",
     ["caleb.murphy", "mark.alexander"], dict(location="HR office", isOnlineMeeting=0)),
    ("Pipeline Check-in", "2025-10-01 14:00", "14:30", "2025-11-19", "cameron.bryant",
     ["stephanie.wilson", "mary.williams", "luke.thompson"],
     dict(location="Sales corner", isOnlineMeeting=0, description="Open deals by stage.")),
]

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def apply(w):
    from datetime import date

    # ---- 1. The history ----

    # Weekly series of five teams, on the default calendar: some have run out, some are running.
    series = []
    for title, start, end, last, organizer, people, columns in SERIES:
        day = start[:10]
        series.append(w.calendar.add_event(
            title, start, f"{day} {end}",
            attendees=[p + C for p in people], organizer=organizer + C,
            responses={p + C: "accepted" for p in people},
            recurrence={"type": "weekly", "interval": 1, "daysOfWeek": [WEEKDAYS[date.fromisoformat(day).weekday()]], "endDate": last},
            **columns))

    # The two weekly series of the base data get the same kind of end as the others.
    for event_id, first, last in ((1, "2025-09-15", "2025-11-03"), (4, "2025-09-17", "2025-11-05")):
        w.update("recurrence_rules", "eventId = ?", (event_id,),
                 range='{"type": "endDate", "startDate": "%s", "endDate": "%s", "recurrenceTimeZone": "UTC"}' % (first, last))

    # The cards of the people at outside companies.
    for c in w.q("select id, givenName, surname from contacts where department = 'External'"):
        w.update("contacts", "id = ?", (c["id"],), displayName=f"{c['surname']}, {c['givenName']}")

    # ---- 2. What the request needs ----

    request = w.mail.add_mail(
        "Healthcare Solutions: new person on the reporting pilot",
        "Hi Deborah,\n\n"
        "Healthcare Solutions has put a new person on the reporting pilot: Ingrid Solberg, their Implementation Lead. "
        "Her address is ingrid.solberg@healthcaresolutions.com. Could you add her to our contacts, so that everybody has her details?\n\n"
        "We also agreed with her on a weekly check-in for the pilot: Thursdays from 15:00 to 15:30 UTC, the first one on 23 October. "
        "Please set that up as a recurring meeting and invite Ingrid, me, Gabriel Lopez and the project manager on their side, "
        "who is already in our contacts.\n\n"
        "Thanks,\nEmily",
        sender="emily.bailey" + C, to=[w.me["email"]], sent="2025-10-13 10:12")

    # The running series of three teams, for the reading that leads to them.
    return {"request": request, "product_sync": series[4], "office_hours": series[5], "pipeline": series[8]}
