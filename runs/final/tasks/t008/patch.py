"""The world of t008: customer meetings of the Sales team, meetings Deborah set up herself with and without
guests from outside, meetings of several teams that were cancelled; then Mary Williams's mail about the
Healthcare Solutions prep meeting and the call with their team."""
import json

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
CALL = "Microsoft Teams Meeting"


def _a(names):
    return [n if "@" in n else n + D for n in names]


SALES_PEOPLE = ("matthew.taylor", "stephanie.wilson", "mason.hamilton", "mary.williams", "luke.thompson", "ethan.coleman",
                "elizabeth.foster", "cameron.bryant")

# Customer meetings that Sales people set up, added: (title, start, end, organizer, people, online, text)
SALES = [
    ("Demo: Titan Agtech Reporting Add-on", "2025-10-15 12:00", "2025-10-15 12:45", "stephanie.wilson",
     ["david.davis@apple.com", "mason.hamilton"], 1,
     "Short demo of the reporting add-on for David, who asked about it in the contract review."),
    ("Contract Review: Olympus Traveltech Annual Contract", "2025-09-25 14:00", "2025-09-25 15:00", "mason.hamilton",
     ["michael.williams@yahoo.com", "cameron.bryant"], 0,
     "Last open points of the annual contract: payment terms and the notice period."),
]

# Meetings that Deborah set up herself: (title, start, end, people, online, text, minutes, categories)
OWN = [
    # customer meetings she set up with Sales people
    ("Customer Workshop: Reporting Needs at Central Apex", "2025-09-23 09:30", "2025-09-23 10:45",
     ["james.brown770@hubspot.com", "stephanie.wilson", "gabriel.lopez", "ella.chen"], 0,
     "Their reports today and what is missing, with Stephanie, who owns the account.", 60, ["Client"]),
    ("Customer Feedback Session: Momentum Cosmos", "2025-10-09 11:00", "2025-10-09 11:45",
     ["william.davis@accounting.com", "luke.thompson"], 1,
     "Luke asked for this one: William's feedback after the first month on the Data Integration Suite.", 60, ["Client"]),
    ("Customer Roadmap Preview: Olympus Traveltech", "2025-10-20 10:00", "2025-10-20 10:45",
     ["william.lopez@slack.com", "mason.hamilton", "lucas.wilson"], 1,
     "Roadmap items that matter for their annual contract. Mason leads, I show the admin portal.", 60, ["Client"]),
    # vendors, an analyst, a candidate
    ("Analyst Briefing: Admin Portal", "2025-09-30 15:00", "2025-09-30 16:00",
     ["hannah.price@analystview.com", "joseph.moore"], 1,
     "Preview of the admin portal for the analyst's autumn report.", 60, None),
    ("Interview: Product Analyst Candidate Priya Shah", "2025-10-10 10:00", "2025-10-10 10:45",
     ["priya.shah@protonmail.com", "olivia.anderson"], 0,
     "First interview, with the case study on churn data.", 60, None),
    ("Vendor Call: Survey Tool Renewal", "2025-10-17 11:00", "2025-10-17 11:30",
     ["nicole.adams@surveyspark.io"], 1,
     "Renewal terms for the survey tool; we want the panel add-on in the same price.", 60, None),
    # with colleagues only
    ("Q4 Priorities Prep", "2025-10-02 15:00", "2025-10-02 16:00", ["lucas.wilson", "oliver.baker", "michelle.garcia"], 0,
     "Prepare the Q4 priorities for the leadership review.", 15, None),
    ("Launch Checklist Review", "2025-10-13 16:00", "2025-10-13 16:30", ["emily.bailey", "caleb.cooper"], 1,
     "Open points of the admin portal launch checklist.", 15, None),
    ("Admin Portal Pricing Sync", "2025-10-20 11:30", "2025-10-20 12:00", ["stephanie.wilson", "joseph.moore"], 1,
     "Which of the three price points we take into the customer conversations.", 15, None),
]

# Customer meetings that other teams set up (Customer Service, Marketing): (title, start, end, organizer, people, online, text)
OTHERS = [
    ("Customer Onboarding Review: Acme Corp", "2025-10-01 14:00", "2025-10-01 14:30", "matthew.kelly",
     ["walter.garcia@linkedin.com", "jacob.levy", "deborah.hamilton"], 1,
     "How the first month went for Acme's admins, and what support still owes them."),
    ("Customer Case Study Interview: Data Analytics Firm", "2025-10-07 10:30", "2025-10-07 11:15", "joseph.moore",
     ["marie.garza@linkedin.com", "aria.cooper", "deborah.hamilton"], 1,
     "Interview for the case study on the recommendation engine pilot."),
    ("Customer Escalation Call: Professional Services LLC", "2025-10-16 15:00", "2025-10-16 15:30", "matthew.kelly",
     ["fatima.stevens@adobe.com", "s.wilson", "deborah.hamilton"], 1,
     "The export timeouts they reported last week: status of the fix and the workaround."),
]

# Meetings that were cancelled, in several teams: (title, start, end, organizer, people, online, reason, old text)
CANCELLED = [
    ("Vendor Onboarding Walkthrough", "2025-09-26 10:00", "2025-09-26 11:00", "owen.walker",
     ["deborah.hamilton", "logan.foster", "daniel.hall"], 0,
     "the new vendor portal is delayed by two weeks, so there is nothing to walk through yet.",
     "The new onboarding steps for vendors, end to end."),
    ("Sales Deal Desk: Q4 Discounts", "2025-10-08 15:00", "2025-10-08 15:30", "luke.thompson",
     ["deborah.hamilton", "cameron.bryant", "ethan.coleman"], 1,
     "Cameron approved the three discounts by mail on Monday, nothing left to decide.",
     "The three Q4 discount requests and how far we can go."),
    ("Release Notes Review", "2025-10-15 09:00", "2025-10-15 09:30", "caleb.cooper",
     ["deborah.hamilton", "lisa.white"], 1,
     "Lisa is out sick this week; we pick a new date when she is back.",
     "Go through the release notes of the October release before they go out."),
    ("Q4 Budget Check-in: Product Tools", "2025-10-17 09:30", "2025-10-17 10:00", "david.washington",
     ["deborah.hamilton", "william.fernandez"], 1,
     "William and I settled the open figures by mail.", ""),
    ("Onboarding Checklist Review", "2025-10-21 09:00", "2025-10-21 09:30", "olivia.anderson",
     ["deborah.hamilton", "caleb.murphy"], 1,
     "the checklist stays as it is until the new HR system is live in January.",
     "The onboarding checklist for new hires in Product, step by step."),
]

REQUEST = """Hi Deborah,

good news from Healthcare Solutions: Rachel Owens told me this afternoon that they accept our proposal as it stands, so the prep meeting you put in for Thursday has nothing left to prepare. Please cancel it.

What Rachel wants now is a rollout planning call with us. Could you set it up from your calendar? Tuesday 21 October, 45 minutes, any time between 13:00 and 16:00 UTC that is free for you. Please invite Rachel (rachel.owens@healthcaresolutions.com, she runs clinical operations there), Luke and me.

Thanks,
Mary"""


def apply(w):
    cal = w.calendar.add_event

    # ---- 1. The history -------------------------------------------------------------------------
    # The customer meetings of the Sales team, in the base data and added.
    # In the base data: every event that a Sales person organized with a person from outside the company.
    for person in SALES_PEOPLE:
        w.run("update calendar_events set categories = ? where organizer like ? and exists (select 1 from calendar_attendees a "
              "where a.eventId = calendar_events.id and a.email not like '%@cultivacore.com')",
              json.dumps(["Client"]), f"%{person}{D}%")
    for title, start, end, organizer, people, online, text in SALES:
        people = _a(people)
        cal(title, start, end, people, organizer=organizer + D, responses={p: "accepted" for p in people},
            description=text, bodyHtml=f"<p>{text}</p>", isOnlineMeeting=online, location=CALL if online else None,
            responseRequested=1, categories=["Client"])

    # The meetings that Deborah set up herself, with and without guests from outside.
    for title, start, end, people, online, text, minutes, categories in OWN:
        people = _a(people)
        columns = dict(description=text, bodyHtml=f"<p>{text}</p>", isOnlineMeeting=online, reminderMinutes=minutes,
                       responseRequested=1)
        if online:
            columns["location"] = CALL
        if categories:
            columns["categories"] = categories
        future = start > "2025-10-14"
        event = cal(title, start, end, people, responses={p: ("needsAction" if future else "accepted") for p in people},
                    **columns)
        # She typed the guests' addresses; the application stores an address it does not know as the name.
        w.run("update calendar_attendees set name = email where eventId = ? and email not like '%@cultivacore.com'", event)

    # Customer meetings of other teams.
    for title, start, end, organizer, people, online, text in OTHERS:
        people = _a(people)
        cal(title, start, end, people, organizer=organizer + D, responses={p: "accepted" for p in people},
            description=text, bodyHtml=f"<p>{text}</p>", isOnlineMeeting=online, location=CALL if online else None,
            responseRequested=1)

    # Meetings that were cancelled, with the reason in the first line of their text.
    for title, start, end, organizer, people, online, reason, old in CANCELLED:
        text = f"Called off: {reason}" + (f"\n\n{old}" if old else "")
        html = f"<p>Called off: {reason}</p>" + (f"<p>{old}</p>" if old else "")
        people = _a(people)
        cal("Canceled: " + title, start, end, people, organizer=organizer + D,
            responses={p: "accepted" for p in people[::2]}, description=text, bodyHtml=html,
            isOnlineMeeting=online, location=CALL if online else None, showAs="free", responseRequested=1)

    # ---- 2. What the request needs --------------------------------------------------------------
    old = "Prepare the answers to Healthcare Solutions' questions on the proposal: rollout phases, training days and the price of the second site."
    people = _a(["mary.williams", "luke.thompson"])
    prep = cal("Healthcare Solutions: Proposal Prep", "2025-10-16 13:00", "2025-10-16 13:45", people,
               created="2025-10-09 10:20", responses={p: "accepted" for p in people}, description=old,
               bodyHtml=f"<p>{old}</p>", isOnlineMeeting=0, responseRequested=1)
    request = w.mail.add_mail("Healthcare Solutions: Thursday's prep and a call with Rachel", REQUEST,
                              "mary.williams" + D, [ME], sent="2025-10-13 17:05")
    return {"request": request, "prep": prep}
