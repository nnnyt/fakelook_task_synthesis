import json

LEAD = "jackson.carter@cultivacore.com"
ARCHIVE = "engineering-archive@cultivacore.com"  # the Engineering team's archive mailbox (no user has it)


LINE = "Please bring your status update."


def agenda(*items):
    return LINE + "\n" + "\n".join(f"- {i}" for i in items)


def apply(w):
    # meeting_calendar (company): every meeting in the company is on the Engineering team calendar.
    SHARED = w.add_calendar("Engineering", color="#7719aa", owner="shared")
    w.rewrite("calendar_events", "calendarId != ?", params=(SHARED,), calendarId=SHARED)

    # Existing Engineering Sync meetings become Engineering team meetings: Engineering attendees,
    # an Engineering organizer, and Deborah invited so they are in her default listing.
    eng = [m["email"] for m in w.team("Engineering") if m["email"] not in ("system@cultivacore.com",)]
    people = [e for e in eng if e != LEAD]
    existing = w.q("select id, startDateTime from calendar_events where title = 'Engineering Sync' order by startDateTime")
    topics = [
        ("build pipeline status", "open incidents", "next release scope"),
        ("code review backlog", "on-call handover"),
        ("sprint carry-over", "dependency upgrades", "blockers"),
        ("API latency work", "test flakiness"),
        ("release checklist", "staging environment", "demo plans"),
        ("tech debt candidates", "hiring interviews"),
        ("migration progress", "monitoring gaps", "who is out next week"),
        ("security patches", "documentation"),
        ("capacity for next sprint", "bug triage"),
        ("postmortem follow-ups", "tooling requests"),
    ]
    for i, ev in enumerate(existing):
        org = w.person(people[(i * 3) % len(people)])
        att = [people[(i * 5 + k) % len(people)] for k in (1, 2, 4)[: 2 + i % 2]]
        if i % 3 == 0:
            att.append(LEAD)
        att = [a for a in dict.fromkeys(att) if a != org["email"]]
        desc = agenda(*topics[i % len(topics)])
        # meeting_body_agenda_line + meeting_show_as (team)
        w.rewrite("calendar_events", "id = ?", params=(ev["id"],), description=desc, bodyHtml=desc.replace("\n", "<br>"),
                  showAs="free",
                  organizer=json.dumps(dict(name=org["displayName"], address=org["email"])))
        w.set_attendees(ev["id"], [org["email"], *att])

    # More Engineering Sync meetings on other days, hours and lengths, and a second kind (Design Review).
    # Carry meeting_body_agenda_line (status-update line), meeting_show_as (team) and meeting_calendar (company).
    new_syncs = [
        ("2025-08-19 14:00", "2025-08-19 15:00", 1, "Room 4", ("hiring plan", "cloud costs")),
        ("2025-09-10 11:00", "2025-09-10 11:45", 6, "Collaboration Space", ("sprint review prep", "release freeze")),
        ("2025-09-24 16:30", "2025-09-24 17:00", 9, "Training Room", ("quarter goals", "incident review")),
    ]
    for s, e, k, loc, items in new_syncs:
        org = people[k]
        w.add_event("Engineering Sync", s, e,
                    attendees=[people[(k + 2) % len(people)], people[(k + 7) % len(people)], people[(k + 11) % len(people)]],
                    organizer=org, calendar_id=SHARED, location=loc, showAs="free",
                    description=agenda(*items), bodyHtml="<br>".join([LINE] + [f"- {x}" for x in items]))
    reviews = [
        ("2025-07-22 13:00", "2025-07-22 14:30", 3, "Room 4", ("payments service design", "open questions")),
        ("2025-08-27 09:15", "2025-08-27 10:00", 12, "Collaboration Space", ("search ranking proposal",)),
        ("2025-09-17 15:00", "2025-09-17 16:00", 5, "Training Room", ("notifications redesign", "data model")),
        ("2025-10-08 10:30", "2025-10-08 11:30", 14, "Room 4", ("auth refactor", "rollout plan")),
    ]
    for s, e, k, loc, items in reviews:
        org = people[k]
        w.add_event("Engineering Design Review", s, e,
                    attendees=[LEAD, people[(k + 1) % len(people)], people[(k + 5) % len(people)]],
                    organizer=org, calendar_id=SHARED, location=loc, showAs="free",
                    description=agenda(*items), bodyHtml="<br>".join([LINE] + [f"- {x}" for x in items]))

    # Contrast for the team conventions: Product team meetings (other team) with busy, no status-update line.
    pm = ["emily.bailey@cultivacore.com", "lisa.lewis@cultivacore.com", "gabriel.lopez@cultivacore.com",
          "evelyn.bailey@cultivacore.com", "madison.gomez@cultivacore.com"]
    for k, (s, e) in enumerate([("2025-08-12 15:00", "2025-08-12 16:00"),
                                ("2025-09-03 10:15", "2025-09-03 11:00"),
                                ("2025-09-30 13:30", "2025-09-30 15:00"),
                                ("2025-10-07 09:00", "2025-10-07 09:45")]):
        w.add_event("Product Roadmap Session", s, e, attendees=[pm[k], pm[(k + 2) % 5]], organizer=pm[(k + 1) % 5],
                    calendar_id=SHARED, showAs="busy",
                    description="Scheduled strategic planning meeting.", location="Room 2")
    # existing Product Roadmap Session meetings before the cut-off are already busy and on the shared calendar

    # mail_importance (company): every mail sent by someone in the company is low importance.
    w.run("update messages set importance = 'low' where sender_address like '%@cultivacore.com' and coalesce(isDraft, 0) = 0")

    # mail_lead_in_cc (team): mails sent by Engineering members (except the lead) cc the archive mailbox.
    lead = w.person(LEAD)
    cc = json.dumps([dict(emailAddress=dict(address=ARCHIVE, name="engineering-archive"))])
    senders = [e for e in people if e != LEAD]
    marks = ",".join("?" * len(senders))
    w.run(f"update messages set ccRecipients = ? where sender_address in ({marks}) and coalesce(isDraft, 0) = 0 "
          f"and receivedDateTime < '2025-10-14'", cc, *senders)

    # Named kind of mail: "Engineering weekly update". Carries mail_lead_in_cc and mail_importance.
    updates = [
        ("2025-07-21 09:12", 2, ["donna.ford@cultivacore.com", "deborah.hamilton@cultivacore.com"], "Deploy cadence held at twice a week; two incidents closed."),
        ("2025-08-04 16:40", 8, ["deborah.hamilton@cultivacore.com", "lily.lopez@cultivacore.com", "ava.washington@cultivacore.com"], "Search service migration is at 60 percent."),
        ("2025-08-25 08:05", 4, ["deborah.hamilton@cultivacore.com"], "Release 4.2 shipped; two follow-up fixes are in review."),
        ("2025-09-15 13:30", 11, ["deborah.hamilton@cultivacore.com", "isaac.watson@cultivacore.com"], "On-call load was light; flaky tests down to three."),
        ("2025-10-06 11:50", 6, ["deborah.hamilton@cultivacore.com", "mary.ford@cultivacore.com", "aria.hamilton@cultivacore.com", "richard.foster@cultivacore.com"], "Auth refactor is on track for the end of the month."),
    ]
    for when, k, to, text in updates:
        to = [t for t in to if t != people[k]]
        w.add_mail(people[k], "Engineering weekly update", f"Hi all,\n{text}\nMore detail in the team channel.\nThanks", when,
                   to=to, cc=[ARCHIVE], importance="low")
