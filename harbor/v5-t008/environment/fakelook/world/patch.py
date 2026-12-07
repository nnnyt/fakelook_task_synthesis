"""t008: a roadmap session with a customer (Titan Agtech), asked for by Ethan Coleman of Sales.

One convention, scope company: customer_meeting_category = External. Every meeting with somebody
of a customer's company carries it: the 48 of the base data (all of Sales) and 17 added ones of
Sales, Product, Customer Service and Engineering. Internal meetings and interviews stay as they are.
"""

CATEGORY = '["External"]'
TEAMS = '{"displayName": "Microsoft Teams Meeting"}'
D = "@cultivacore.com"


def apply(w):
    # ---- 1. the history ------------------------------------------------------------------------
    # The customer meetings that exist: every event with somebody from outside the company that is
    # not an interview with a job candidate. All of them are deals of Sales.
    w.update(
        "calendar_events",
        "title not like 'Interview%' and exists (select 1 from calendar_attendees a "
        "where a.eventId = calendar_events.id and a.email not like '%@cultivacore.com')",
        categories=CATEGORY)

    def meeting(title, start, end, organizer, customer, others=(), text=None, room=None):
        """A customer meeting: online like those of the base data, or in a room when `room` is given."""
        people = [customer] + [o + D for o in others]
        eid = w.calendar.add_event(
            title, start, end, attendees=people, organizer=organizer + D,
            responses={p: "accepted" for p in people},
            location='{"displayName": "%s"}' % room if room else TEAMS,
            isOnlineMeeting=0 if room else 1, responseRequested=1,
            description=text or title, categories=CATEGORY)
        # the attendee rows of the base data hold display names, also for people of other companies
        name = w.one("select displayName from users where email = ?", customer)["displayName"]
        w.update("calendar_attendees", "eventId = ? and email = ?", (eid, customer), name=name)
        return eid

    # Past customer meetings of four teams, in the weeks where the base data has few.
    meeting("Discovery Call: Central Apex Entertainment Federation Analytics Add-on", "2025-07-16 15:00", "2025-07-16 15:45",
            "stephanie.wilson", "james.brown770@hubspot.com")
    meeting("Onboarding Check-in: Synergy Fintech Institute", "2025-07-18 10:00", "2025-07-18 11:00",
            "jacob.levy", "jane.miller358@amazon.com", ["s.wilson"],
            "Where the implementation package stands after the first month, open tickets, next steps.")
    meeting("Pinnacle Central HRtech: first impressions of the admin portal", "2025-07-22 13:30", "2025-07-22 14:30",
            "richard.bennett", "william.miller@yahoo.com", ["lisa.lewis"],
            "William walks us through how his team uses the admin portal since go-live.")
    meeting("Quarterly Service Review with Momentum Cosmos Entertainment Alliance", "2025-08-18 09:30", "2025-08-18 10:15",
            "lucas.fernandez", "james.hernandez@dropbox.com", ["matthew.kelly"],
            "Ticket volume, response times and the open escalation from July.")
    meeting("Synergy Fintech Institute: feedback on the reporting module", "2025-08-20 14:00", "2025-08-20 15:00",
            w.me["email"].split("@")[0], "jane.anderson@accounting.com", ["emily.bailey"],
            "Jane shows which reports her team builds by hand today. Input for the Q4 reporting work.")
    meeting("Discovery Call: Vertex Eclipse Health Consortium Renewal", "2025-08-21 11:00", "2025-08-21 11:30",
            "elizabeth.foster", "james.gonzalez@slack.com")
    meeting("Integration Kickoff with Quantum Titan Nanotech", "2025-09-08 15:00", "2025-09-08 16:00",
            "mark.clark", "melissa.miller@consulting.com", ["aria.lee"],
            "Kickoff for the data integration: environments, access, timeline for the first sync.")
    meeting("Service Review at Pinnacle Central HRtech", "2025-09-11 10:00", "2025-09-11 11:30",
            "matthew.kelly", "william.miller@yahoo.com", ["jacob.levy"],
            "Half-year service review with William and his team, at their office.", room="Pinnacle Central HRtech, Chicago office")
    meeting("Negotiation Call: Momentum Cosmos Entertainment Alliance Data Integration Suite", "2025-09-23 10:00", "2025-09-23 10:30",
            "luke.thompson", "william.davis@accounting.com", ["caleb.cooper"])
    meeting("Escalation Call with Olympus Traveltech Union", "2025-09-24 15:30", "2025-09-24 16:00",
            "lucas.fernandez", "christopher.martinez@zoom.us", ["s.wilson"],
            "The failed exports of last week: what happened, what we changed.")
    meeting("Momentum Cosmos: feedback on the recommendation engine beta", "2025-09-25 13:00", "2025-09-25 13:45",
            "lisa.lewis", "james.hernandez@dropbox.com", ["gabriel.lopez"],
            "What worked and what did not in the first three weeks of the beta.")
    meeting("Technical Workshop with Quantum Titan Nanotech", "2025-10-03 11:00", "2025-10-03 12:30",
            "lucas.ward", "melissa.miller@consulting.com", ["mark.clark", "ella.chen"],
            "Melissa is in town: data model and error handling of the integration, on the whiteboard.", room="Conference Room 3")
    meeting("Olympus Traveltech Union: feedback on the admin portal", "2025-10-09 14:30", "2025-10-09 15:15",
            w.me["email"].split("@")[0], "christopher.martinez@zoom.us", ["richard.bennett"],
            "Christopher's list of what his admins miss in the portal.")
    meeting("Support Review Call: Synergy Fintech Institute", "2025-10-10 09:30", "2025-10-10 10:00",
            "s.wilson", "jane.anderson@accounting.com",
            text="The three open tickets on the data integration suite.")

    # Coming customer meetings.
    meeting("Demo: Synergy Fintech Institute Enterprise License", "2025-10-16 13:00", "2025-10-16 14:00",
            "cameron.bryant", "william.miller@outlook.com", ["lucas.ward"])
    meeting("Onboarding Check-in: Quantum Titan Nanotech", "2025-10-21 09:00", "2025-10-21 09:45",
            "jacob.levy", "melissa.miller@consulting.com",
            text="Six weeks after signing: where the rollout stands, open questions.")
    meeting("Demo: Olympus Traveltech Union Annual Contract", "2025-10-23 15:00", "2025-10-23 16:00",
            "mason.hamilton", "william.lopez@slack.com", ["richard.bennett"])

    # ---- 2. what the request needs -------------------------------------------------------------
    request = w.mail.add_mail(
        "Titan Agtech: roadmap session before they sign",
        "Hi Deborah,\n\n"
        "David Davis at Titan Agtech came back to me after the contract review. Before they sign, he wants to hear "
        "from Product what is planned for reporting over the next two quarters. You are the right person for that.\n\n"
        "Could you set up a roadmap session with him for Tuesday 21 October? 45 minutes are enough. He can do any "
        "time between 13:00 and 16:00 UTC that day, and I have kept the afternoon free as well.\n\n"
        "From our side, please invite the same people who were in the contract review on 22 September, plus "
        "yourself of course. They have all told me that the afternoon of the 21st works for them.\n\n"
        "Thanks,\nEthan",
        sender="ethan.coleman" + D, to=[w.me["email"]], sent="2025-10-13 16:20")
    return {"request": request}
