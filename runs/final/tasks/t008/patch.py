"""The world of t008: cancelled meetings, Deborah's own meetings with and without outside guests,
and the customer meetings of Sales and of other teams; then Stephanie Wilson's mail about Central Apex."""

ME = "deborah.hamilton@cultivacore.com"
ROOM = '{"displayName": "Room Juniper"}'
TEAMS = '{"displayName": "Microsoft Teams Meeting"}'


def apply(w):
    cal = w.calendar.add_event

    # ---- 1. the history -------------------------------------------------------------------------
    # The customer meetings that Sales people set up (48 in the base data, all with a guest of the customer).
    w.update("calendar_events", "organizer is not null and organizer not like '{%'", categories='["Client"]')
    # The candidate interviews that Deborah hosted.
    w.update("calendar_events", "title like 'Interview: Candidate%' and id in (select eventId from calendar_attendees "
             "where email = ? and id in (select min(id) from calendar_attendees group by eventId))", (ME,), reminderMinutes=60)

    # Deborah's own meetings with somebody from outside: three for deals of Sales, four of her own work.
    cal("Pricing Walkthrough: Olympus Traveltech Union Implementation Package", "2025-10-02 15:00", "2025-10-02 15:30",
        ["mason.hamilton@cultivacore.com", "michael.williams@yahoo.com"],
        responses={"mason.hamilton@cultivacore.com": "accepted", "michael.williams@yahoo.com": "accepted"},
        description="Which modules are in the package and which are add-ons. Mason brings the quote.",
        location=TEAMS, reminderMinutes=60, categories=["Client"], responseRequested=1)
    cal("Call with John Davis on the analytics export", "2025-10-06 14:00", "2025-10-06 14:30",
        ["john.davis@slack.com"], responses={"john.davis@slack.com": "accepted"},
        description="John advises us on the export format. Open: column order, time zones, file size limits.",
        reminderMinutes=60, responseRequested=1)
    cal("Admin Features Demo: Quantum Titan Nanotech Inc", "2025-10-08 15:00", "2025-10-08 15:45",
        ["matthew.taylor@cultivacore.com", "jessica.lopez@gmail.com"],
        responses={"matthew.taylor@cultivacore.com": "accepted", "jessica.lopez@gmail.com": "accepted"},
        description="Jessica visits the office. Roles and permissions, bulk user import, usage reports.",
        location=ROOM, isOnlineMeeting=0, reminderMinutes=60, categories=["Client"], responseRequested=1)
    cal("Technical Deep Dive: Titan Agtech Services Subscription", "2025-10-15 10:30", "2025-10-15 11:30",
        ["ethan.coleman@cultivacore.com", "david.davis@apple.com", "richard.bennett@cultivacore.com"],
        responses={"ethan.coleman@cultivacore.com": "accepted", "david.davis@apple.com": "accepted",
                   "richard.bennett@cultivacore.com": "tentative"},
        description="David's questions on single sign-on and the audit log, answered live in the test tenant.",
        location=TEAMS, reminderMinutes=60, categories=["Client"], responseRequested=1)
    cal("Partner Sync: Strategic Consulting Group", "2025-10-17 09:30", "2025-10-17 10:15",
        ["jane.williams@adobe.com", "lisa.lewis@cultivacore.com"],
        responses={"jane.williams@adobe.com": "accepted"},
        description="Jane's rollout plan for the two joint accounts, and what she needs from Product by November.",
        location=ROOM, isOnlineMeeting=0, reminderMinutes=60, responseRequested=1)
    cal("Customer Feedback Session: Momentum Cosmos Entertainment Alliance", "2025-10-20 11:00", "2025-10-20 12:00",
        ["gabriel.lopez@cultivacore.com", "james.hernandez@dropbox.com", "lisa.lewis@cultivacore.com",
         "madison.gomez@cultivacore.com"],
        responses={"gabriel.lopez@cultivacore.com": "accepted", "james.hernandez@dropbox.com": "accepted",
                   "lisa.lewis@cultivacore.com": "accepted"},
        description="A year after go-live: what James's team uses daily, what they work around, what they miss.",
        location=TEAMS, reminderMinutes=60, responseRequested=1)
    cal("Design Partner Call: Jane Miller on the reporting beta", "2025-10-21 09:00", "2025-10-21 09:30",
        ["jane.miller358@amazon.com"], responses={"jane.miller358@amazon.com": "accepted"},
        description="Jane's first two weeks with the reporting beta.", reminderMinutes=60, responseRequested=1)
    # She invites through the application, which stores a guest it does not know under the address.
    w.run("update calendar_attendees set name = email where email not like '%@cultivacore.com' and eventId in "
          "(select id from calendar_events where organizer like '%\"address\": \"' || ? || '\"%')", ME)

    # Deborah's own meetings with colleagues only.
    cal("Demo Dry Run: Quantum Titan admin features", "2025-10-07 10:00", "2025-10-07 10:30",
        ["matthew.taylor@cultivacore.com", "ella.chen@cultivacore.com"],
        responses={"matthew.taylor@cultivacore.com": "accepted", "ella.chen@cultivacore.com": "accepted"},
        description="Run through tomorrow's demo once on the test tenant; Ella checks the import job.",
        location=TEAMS, responseRequested=1)
    cal("Roadmap Check-in with Design", "2025-10-10 11:00", "2025-10-10 11:45",
        ["madison.gomez@cultivacore.com", "evelyn.bailey@cultivacore.com"],
        responses={"madison.gomez@cultivacore.com": "accepted"},
        description="Which of the Q4 items still need design work, and in which order.",
        location=ROOM, isOnlineMeeting=0, responseRequested=1)
    cal("Release Text Review", "2025-10-15 09:00", "2025-10-15 09:30", ["gabriel.lopez@cultivacore.com"],
        description="Gabriel's draft of the October release text, paragraph by paragraph.", responseRequested=1)

    # The coming customer meetings of Sales.
    sales = dict(location=TEAMS, categories=["Client"], responseRequested=1, onlineMeetingProvider="teamsForBusiness")
    cal("Demo: Synergy Fintech Institute Enterprise License", "2025-10-16 09:30", "2025-10-16 10:30",
        ["william.miller@outlook.com", "mark.clark@cultivacore.com"], organizer="cameron.bryant@cultivacore.com",
        responses={"william.miller@outlook.com": "accepted", "mark.clark@cultivacore.com": "accepted"},
        description="Demo of the Enterprise License for William Miller, after Monday's discovery call.", **sales)
    cal("Demo: Olympus Traveltech Union Annual Contract", "2025-10-20 15:15", "2025-10-20 16:00",
        ["william.lopez@slack.com"], organizer="mason.hamilton@cultivacore.com",
        responses={"william.lopez@slack.com": "tentative"},
        description="What the annual contract covers, shown on Olympus Traveltech's own data.", **sales)
    cal("Negotiation Call: Quantum Titan Nanotech Inc Implementation Package", "2025-10-21 11:45", "2025-10-21 12:30",
        ["jessica.lopez@gmail.com", "jackson.carter@cultivacore.com"], organizer="matthew.taylor@cultivacore.com",
        responses={"jessica.lopez@gmail.com": "accepted"},
        description="Price, start date and the scope of the implementation package.", **sales)

    # Customer meetings that other teams set up.
    cal("Onboarding Check-in: Pinnacle Central HRtech Consortium", "2025-10-10 09:30", "2025-10-10 10:00",
        [ME, "william.miller@yahoo.com"], organizer="jacob.levy@cultivacore.com",
        responses={ME: "accepted", "william.miller@yahoo.com": "accepted"},
        description="Four months after signing: open support tickets and William's question on the reporting module.",
        location=TEAMS, responseRequested=1)
    cal("Case Study Interview: Synergy Fintech Institute", "2025-10-14 13:30", "2025-10-14 14:15",
        [ME, "jane.anderson@accounting.com"], organizer="caleb.cooper@cultivacore.com",
        responses={ME: "accepted", "jane.anderson@accounting.com": "accepted"},
        description="Jane tells the story of their first year with the Data Integration Suite, for the website.",
        location=TEAMS, responseRequested=1)

    # Meetings that were cancelled, in six teams.
    gone = dict(showAs="free", responseRequested=1)
    cal("Canceled: Vendor Onboarding Checklist Review", "2025-09-30 16:00", "2025-09-30 16:30",
        [ME, "daniel.hall@cultivacore.com"], organizer="owen.walker@cultivacore.com", responses={ME: "accepted"},
        description="Called off: Legal sent the checklist back with changes on Monday; we meet again when the new version is in.\n\n"
                    "Go through the checklist for new vendors point by point.", **gone)
    cal("Canceled: Backlog Triage", "2025-10-08 10:00", "2025-10-08 10:30",
        ["lisa.lewis@cultivacore.com", "oliver.baker@cultivacore.com"], responses={"oliver.baker@cultivacore.com": "accepted"},
        description="Called off: Lisa is out sick, and the two open tickets were sorted in the chat.", **gone)
    cal("Canceled: Negotiation Call: Olympus Traveltech Union Implementation Package", "2025-10-09 14:00", "2025-10-09 14:45",
        ["michael.williams@yahoo.com", ME], organizer="mason.hamilton@cultivacore.com",
        responses={"michael.williams@yahoo.com": "accepted", ME: "tentative"},
        description="Called off: Michael Williams asked to wait until their budget round on 24 October is through.\n\n"
                    "Term, price and the support level of the implementation package.",
        location=TEAMS, categories=["Client"], onlineMeetingProvider="teamsForBusiness", **gone)
    cal("Canceled: Budget Round: Product Headcount", "2025-10-15 16:00", "2025-10-15 16:30",
        [ME, "william.fernandez@cultivacore.com"], organizer="david.washington@cultivacore.com", responses={ME: "accepted"},
        description="Called off: William is at the auditors' all Wednesday; the headcount figures go round by mail first.\n\n"
                    "Second reading of the headcount plan for Product, 2026.", location=ROOM, isOnlineMeeting=0, **gone)
    cal("Canceled: Admin Portal Usability Walkthrough", "2025-10-17 11:00", "2025-10-17 12:00",
        [ME, "mark.clark@cultivacore.com", "madison.gomez@cultivacore.com"], organizer="amelia.brown@cultivacore.com",
        responses={ME: "accepted", "madison.gomez@cultivacore.com": "accepted"},
        description="Called off: the test build is not ready. A new date follows as soon as it is.\n\n"
                    "Click through the new admin portal with five typical tasks.",
        location=TEAMS, **gone)
    cal("Canceled: Launch Messaging Review", "2025-10-20 10:00", "2025-10-20 10:45",
        [ME, "dorothy.bryant@cultivacore.com"], organizer="caleb.cooper@cultivacore.com", responses={ME: "accepted"},
        description="Called off: the messaging draft was approved by mail on Friday, so there is nothing left to review.",
        **gone)

    # ---- 2. what the request needs ---------------------------------------------------------------
    prep = cal("Central Apex negotiation prep", "2025-10-16 14:00", "2025-10-16 14:30",
               ["stephanie.wilson@cultivacore.com", "ella.chen@cultivacore.com"],
               responses={"stephanie.wilson@cultivacore.com": "accepted", "ella.chen@cultivacore.com": "accepted"},
               description="Agree on our position on price and contract term before the negotiation call with Central Apex.",
               location=TEAMS, responseRequested=1, created="2025-10-08 09:10")
    mail = w.mail.add_mail(
        "Central Apex: change of plan",
        "Hi Deborah,\n\n"
        "James Brown at Central Apex called this afternoon. Their CFO wants to see the admin features before they talk "
        "numbers with us, so the negotiation moves to November, and Thursday's negotiation prep (16 October, yours, with "
        "Ella and me) has nothing to prepare for any more. Could you cancel it?\n\n"
        "What James asked for instead is a second demo, this time of the admin features. You are the right person to run "
        "it, so the invitation should come from you. He can do Tuesday 21 October between 13:00 and 16:00 UTC, and 45 "
        "minutes are enough. Please put it wherever your calendar is free in that window and invite James "
        "(james.brown770@hubspot.com), Ella and me.\n\n"
        "Thanks,\nStephanie",
        "stephanie.wilson@cultivacore.com", [ME], sent="2025-10-13 15:20", cc=["ella.chen@cultivacore.com"])
    return {"request": mail, "prep": prep}
