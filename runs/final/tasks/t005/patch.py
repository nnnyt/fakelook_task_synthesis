"""The world of t005: Deborah's answers to invitations and the meetings she sets up herself, since September."""

D = "@cultivacore.com"


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Invitations from colleagues that Deborah answered. Those she declined are all on the default calendar:
# list_calendar_events leaves out an event of another calendar once her answer is "declined".
# (title, day, start, end, organizer, calendar, other attendees, her type, {other attendee: (type, response)}, text, in person)
INVITATIONS = [
    ("Lunch & Learn: Reading Pipeline Reports", "2025-09-02", "12:00", "12:45", "mary.williams", "Calendar",
     ["luke.thompson", "ethan.coleman", "gabriel.lopez"], "optional", {"gabriel.lopez": ("optional", "accepted")},
     "Mary walks through the new pipeline report and how to read the stage columns.", 0),
    ("Pipeline Review with Product", "2025-09-03", "10:00", "10:45", "mary.williams", "Calendar",
     ["luke.thompson", "cameron.bryant"], "required", {},
     "Open enterprise deals that wait for a product answer.", 0),
    ("Marketing Campaign Retro: Summer Webinars", "2025-09-04", "09:00", "09:45", "caleb.cooper", "Calendar",
     ["lisa.white", "aria.cooper", "emily.bailey"], "optional", {"emily.bailey": ("optional", "tentative")},
     "What worked in the summer webinar series and what we drop.", 1),
    ("Engineering Demo Hour", "2025-09-09", "11:00", "12:00", "cameron.wang", "Calendar",
     ["mark.clark", "ella.chen", "mary.ford", "oliver.baker", "lisa.lewis"], "optional",
     {"oliver.baker": ("optional", "accepted"), "lisa.lewis": ("optional", "accepted")},
     "Three short demos from the platform squads.", 0),
    ("Support Ticket Trends: August Readout", "2025-09-11", "14:00", "14:30", "matthew.kelly", "Calendar",
     ["jacob.levy", "lucas.fernandez"], "optional", {},
     "August numbers by product area.", 0),
    ("Sales Kickoff Dry Run", "2025-09-15", "11:30", "12:30", "cameron.bryant", "Calendar",
     ["stephanie.wilson", "luke.thompson", "mason.hamilton", "daniel.anderson", "richard.bennett"], "optional",
     {"richard.bennett": ("optional", "accepted"), "mason.hamilton": ("required", "tentative")},
     "Run-through of the kickoff slides before Friday.", 1),
    ("Engineering Demo Hour", "2025-09-16", "11:00", "12:00", "cameron.wang", "Work Calendar",
     ["mark.clark", "andrew.torres", "gabriel.lopez"], "required", {"gabriel.lopez": ("optional", "accepted")},
     "Notification service: delivery receipts and the retry queue.", 0),
    ("Office Hours: Data Platform Migration", "2025-09-17", "15:00", "15:30", "richard.foster", "Calendar",
     ["andrew.torres", "susan.adams"], "optional", {},
     "Drop in with questions about the migration plan.", 0),
    ("Ops Process Walkthrough: Vendor Onboarding", "2025-09-19", "10:00", "11:00", "owen.walker", "Calendar",
     ["logan.foster", "daniel.hall", "grace.watson", "michelle.garcia"], "optional",
     {"michelle.garcia": ("optional", "accepted"), "daniel.hall": ("required", "declined")},
     "The new onboarding steps for vendors, end to end.", 1),
    ("Brand Refresh Preview", "2025-09-22", "10:00", "10:45", "joseph.moore", "Calendar",
     ["dorothy.bryant", "penelope.alexander", "lucas.wilson"], "optional", {"lucas.wilson": ("optional", "accepted")},
     "First look at the new logo and colours.", 1),
    ("Forecast Call: Product Commitments", "2025-09-23", "15:00", "15:30", "stephanie.wilson", "Team Calendar",
     ["cameron.bryant", "mary.williams"], "required", {},
     "Which roadmap dates we can quote to customers this quarter.", 0),
    ("Architecture Guild: Event Bus Options", "2025-09-24", "14:00", "15:00", "amelia.brown", "Calendar",
     ["cameron.wang", "aria.hamilton", "karen.robinson", "mark.peterson"], "optional", {},
     "Comparison of the three candidates for the event bus.", 0),
    ("Quarter-End Forecast Call", "2025-09-25", "16:00", "16:30", "stephanie.wilson", "Calendar",
     ["cameron.bryant", "mary.williams", "david.washington"], "optional", {"david.washington": ("optional", "accepted")},
     "Last forecast of the quarter.", 0),
    ("New Hire Welcome Coffee", "2025-09-30", "09:30", "10:00", "olivia.anderson", "Calendar",
     ["caleb.murphy", "madison.gomez", "ethan.bryant"], "optional", {},
     "Say hello to the people who joined in September.", 1),
    ("Sales Deal Desk: October Renewals", "2025-10-01", "14:00", "14:45", "luke.thompson", "Calendar",
     ["ethan.coleman", "matthew.taylor", "william.fernandez"], "optional", {"william.fernandez": ("optional", "accepted")},
     "Renewals that close in October and their discounts.", 0),
    ("Engineering Demo Hour", "2025-10-02", "15:00", "16:00", "cameron.wang", "Calendar",
     ["mark.clark", "dorothy.bell", "lily.lopez", "evelyn.bailey"], "optional", {"evelyn.bailey": ("optional", "accepted")},
     "Demos: search indexing, the new audit log.", 0),
    ("Launch Messaging Sync", "2025-10-03", "14:00", "14:30", "joseph.moore", "Calendar",
     ["caleb.cooper", "lisa.white"], "required", {},
     "Wording for the admin portal launch page.", 1),
    ("Budget Planning Q&A", "2025-10-06", "14:00", "14:30", "david.washington", "Calendar",
     ["george.nelson", "lucas.wilson", "richard.bennett"], "optional", {"richard.bennett": ("optional", "accepted")},
     "Questions on the Q4 budget template.", 0),
    ("Sales Enablement Brown Bag: Objection Handling", "2025-10-07", "11:00", "11:45", "stephanie.wilson", "Calendar",
     ["matthew.taylor", "daniel.anderson", "mason.hamilton", "emily.bailey"], "optional", {"emily.bailey": ("optional", "accepted")},
     "Bring your hardest customer objection.", 1),
    ("Sales Enablement Brown Bag: Roadmap Preview", "2025-10-08", "11:00", "11:45", "stephanie.wilson", "Team Calendar",
     ["matthew.taylor", "ethan.coleman", "luke.thompson"], "required", {},
     "What the sales team can say about Q4.", 1),
    ("Design Critique: Settings Redesign", "2025-10-09", "11:00", "12:00", "oliver.baker", "Calendar",
     ["lisa.lewis", "gabriel.lopez", "mary.ford"], "optional", {},
     "Second round on the settings pages.", 0),
    ("Budget Planning: Product Headcount", "2025-10-10", "10:00", "10:45", "david.washington", "Calendar",
     ["lucas.wilson"], "required", {},
     "Headcount lines of the product budget.", 0),
    ("Support Escalations Review", "2025-10-15", "10:00", "10:30", "matthew.kelly", "Calendar",
     ["s.wilson", "jacob.levy"], "optional", {},
     "Open escalations of the week.", 0),
]

# Meetings that Deborah set up herself.
# (title, day, start, end, attendees, minutes, text, in person, location)
OWN = [
    ("Vendor Call: Usability Testing Panel", "2025-09-02", "14:00", "14:30", ["maya.patel@marketinggenius.com"], 30,
     "Panel sizes and prices for the autumn usability rounds.", 0, None),
    ("Customer Feedback Session: SalesPro", "2025-09-05", "10:00", "11:00",
     ["tony.zhang@salespro.com", "tyler.scott@salespro.com", "emily.bailey", "luke.thompson"], 30,
     "Their first three months with the reporting module.", 1, "Room Birch"),
    ("Partner Integration Check-in: TechInnovators", "2025-09-08", "11:00", "11:45",
     ["sophia.rodriguez@techinnovators.com", "cameron.wang"], 30,
     "Status of the connector and open API questions.", 0, None),
    ("Analyst Briefing: Product Strategy", "2025-09-10", "15:00", "16:00",
     ["natalie.jackson@marketcomp.com", "lucas.wilson", "joseph.moore", "thomas.mitchell"], 30,
     "Briefing ahead of the autumn market report.", 0, None),
    ("Roadmap Sync with Engineering Leads", "2025-09-11", "10:00", "10:30", ["cameron.wang", "amelia.brown"], 15,
     "Order of the Q4 items.", 0, None),
    ("Interview: Senior PM Candidate Kevin Patel", "2025-09-16", "14:00", "14:45",
     ["kevin.patel@professionalemail.com", "olivia.anderson"], 30,
     "Second interview, case study.", 1, "Room Alder"),
    ("Customer Roadmap Preview: Financial Services", "2025-09-17", "16:00", "17:00",
     ["ryan.oconnor@financialservices.com", "david.chen@financesolutions.com", "stephanie.wilson"], 30,
     "Roadmap items that matter for the two finance accounts.", 0, None),
    ("Admin Portal Scoping Workshop", "2025-09-18", "10:00", "11:30",
     ["gabriel.lopez", "lisa.lewis", "mary.ford", "ella.chen", "caleb.cooper"], 15,
     "Scope of the first admin portal release.", 1, "Room Birch"),
    ("Vendor Call: Survey Tool Renewal", "2025-09-19", "13:00", "13:30", ["nicole.adams@creativeoptions.com"], 30,
     "Renewal terms for the survey tool.", 0, None),
    ("Customer Workshop: Reporting Needs", "2025-09-23", "09:30", "11:00",
     ["rachel.green@operationalsolutions.com", "samantha.singh@operationsolutions.com", "gabriel.lopez", "mary.williams",
      "ella.chen", "lisa.lewis"], 30,
     "Half-day format cut to 90 minutes: their reports today and what is missing.", 1, "Room Cedar"),
    ("Launch Checklist Review", "2025-09-25", "13:00", "13:30", ["emily.bailey"], 15,
     "Open points of the launch checklist.", 0, None),
    ("Partner Call: Marketplace Listing", "2025-09-26", "14:00", "14:45",
     ["christopher.martinez@zoom.us", "mark.clark"], 30,
     "Requirements for the marketplace listing.", 0, None),
    ("Reference Call: File Sync Integration", "2025-09-30", "15:00", "15:30", ["james.hernandez@dropbox.com"], 30,
     "How they use the file sync integration.", 0, None),
    ("Pricing Page Feedback with Sales", "2025-10-01", "16:00", "16:45",
     ["stephanie.wilson", "luke.thompson", "joseph.moore"], 15,
     "Comments on the draft pricing page.", 0, None),
    ("Customer Feedback Call: TechSolutions Pilot", "2025-10-02", "09:00", "09:45",
     ["ava.thompson@techsolutions.com", "luke.thompson", "madison.gomez"], 30,
     "Feedback after four weeks of the pilot.", 0, None),
    ("Analyst Briefing: Admin Portal", "2025-10-06", "15:30", "16:30",
     ["natalie.jackson@marketcomp.com", "joseph.moore"], 30,
     "Preview of the admin portal for the analyst.", 0, None),
    ("Q4 Priorities Prep", "2025-10-07", "09:30", "10:30", ["lucas.wilson", "oliver.baker", "michelle.garcia"], 15,
     "Prepare the Q4 priorities for the leadership review.", 1, "Room Alder"),
    ("Interview: Associate PM Candidate Jason Liu", "2025-10-08", "15:00", "15:45",
     ["jason.liu@hrconnect.com", "caleb.murphy", "oliver.baker"], 30,
     "First interview.", 1, "Room Alder"),
    ("Interview Debrief: Associate PM Candidates", "2025-10-09", "13:00", "13:30", ["caleb.murphy", "oliver.baker"], 15,
     "Decide who goes to the second round.", 0, None),
    ("Customer Roadmap Preview: SalesPro", "2025-10-10", "11:00", "12:00",
     ["tony.zhang@salespro.com", "ethan.coleman"], 30,
     "Roadmap items for their renewal.", 0, None),
    ("Partner Integration Check-in: TechInnovators", "2025-10-16", "14:00", "14:45",
     ["sophia.rodriguez@techinnovators.com", "cameron.wang", "andrew.torres"], 30,
     "Connector beta: findings and next steps.", 0, None),
    ("Connector Beta: Internal Prep", "2025-10-17", "11:00", "11:30", ["cameron.wang", "andrew.torres"], 15,
     "What we still fix before the beta widens.", 0, None),
]

# Invitations for next week that she has not answered.
OPEN = [
    ("Q4 Pricing Review", "2025-10-20", "10:00", "10:45", "cameron.bryant", "Team Calendar",
     ["stephanie.wilson", "david.washington"], "required", {"stephanie.wilson": ("required", "accepted")},
     "Price changes for Q4 and what they mean for open quotes.", 0),
    ("Sales Enablement Brown Bag: Demo Environment Tips", "2025-10-21", "16:00", "16:30", "stephanie.wilson", "Calendar",
     ["matthew.taylor", "mason.hamilton", "gabriel.lopez"], "optional",
     {"matthew.taylor": ("required", "accepted"), "gabriel.lopez": ("optional", "accepted")},
     "Tricks for a clean demo environment.", 1),
    ("Engineering Demo Hour", "2025-10-23", "13:00", "14:00", "cameron.wang", "Work Calendar",
     ["mark.clark", "ella.chen", "lisa.lewis"], "optional", {"mark.clark": ("required", "accepted")},
     "Demos: bulk export, permission templates.", 0),
    ("Launch Messaging Sync: Recommendation Engine", "2025-10-24", "14:00", "14:45", "joseph.moore", "Calendar",
     ["caleb.cooper", "aria.cooper"], "required", {"caleb.cooper": ("required", "accepted")},
     "Wording for the recommendation engine launch.", 0),
]


def _invitation(w, row, mine):
    title, day, start, end, organizer, calendar, others, my_type, special, text, in_person = row
    me = w.me["email"]
    special = {k + D: v for k, v in special.items()}
    people = _a(others) + [me]
    responses = {p: special.get(p, ("required", "accepted"))[1] for p in _a(others)}
    responses[me] = mine
    optional = [p for p in _a(others) if special.get(p, ("required",))[0] == "optional"]
    if my_type == "optional":
        optional.append(me)
    return w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
                                calendar=calendar, responses=responses, optional=optional, description=text,
                                isOnlineMeeting=0 if in_person else 1, responseRequested=1)


def apply(w):
    me = w.me["email"]

    # 1. The history.
    # Invitations of the last weeks, from many organizers, with her answer.
    answered = [_invitation(w, row, "declined" if row[7] == "optional" else "accepted") for row in INVITATIONS]
    # The one invitation of the base data of that sort that she had answered (All Hands, February).
    w.update("calendar_attendees", "eventId = 213 and email = ?", (me,), status="declined")
    # The meetings she set up herself, with and without guests.
    for title, day, start, end, people, minutes, text, in_person, location in OWN:
        people = _a(people)
        columns = dict(description=text, reminderMinutes=minutes, isOnlineMeeting=0 if in_person else 1, responseRequested=1)
        if location:
            columns["location"] = location
        future = day > "2025-10-14"
        responses = {p: ("needsAction" if future and not p.endswith(D) else "accepted") for p in people}
        w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=people, responses=responses, **columns)

    # 2. What the request needs.
    # The open invitations of next week.
    opened = [_invitation(w, row, "needsAction") for row in OPEN]
    # Matthew's mail after the demo of 13 October (event 374 of the base data).
    request = w.mail.add_mail(
        "Follow-up call with Quantum Titan Nanotech",
        "Hi Deborah,\n\n"
        "the demo for Quantum Titan Nanotech this morning went well. Jessica Lopez would now like to go through the "
        "product roadmap with you before they decide on the Implementation Package.\n\n"
        "Could you set up a call for Thursday 23 October, 15:00 to 15:45 UTC, with Jessica, Jackson and me? That is the "
        "same group as this morning's demo, which is on your calendar; Jessica's address is on it. "
        "'Roadmap Walkthrough: Quantum Titan Nanotech' would do as the title.\n\n"
        "Thanks,\nMatthew",
        "matthew.taylor" + D, [me], sent="2025-10-13 16:20")
    return {"request": request, "open_required_1": opened[0], "open_optional_1": opened[1], "open_optional_2": opened[2],
            "open_required_2": opened[3], "answered": answered[-1]}
