"""The world of t037: Deborah's answers to the invitations of colleagues since September, and the Marketing team's
invitations for the launch week of 27-31 October."""
import json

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
    ("Campaign Calendar Review: Q4", "2025-09-29", "14:00", "14:45", "lisa.white", "Calendar",
     ["caleb.cooper", "dorothy.bryant", "aria.cooper"], "optional", {"aria.cooper": ("optional", "accepted")},
     "Which campaigns run in which week of the quarter, and who owns each.", 0),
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
    ("Webinar Planning: Admin Portal", "2025-10-07", "15:00", "15:45", "penelope.alexander", "Work Calendar",
     ["lisa.white", "joseph.moore"], "required", {},
     "Speakers, demo flow and the registration page for the admin portal webinar.", 0),
    ("Sales Enablement Brown Bag: Roadmap Preview", "2025-10-08", "11:00", "11:45", "stephanie.wilson", "Team Calendar",
     ["matthew.taylor", "ethan.coleman", "luke.thompson"], "required", {},
     "What the sales team can say about Q4.", 1),
    ("Design Critique: Settings Redesign", "2025-10-09", "11:00", "12:00", "oliver.baker", "Calendar",
     ["lisa.lewis", "gabriel.lopez", "mary.ford"], "optional", {},
     "Second round on the settings pages.", 0),
    ("Customer Story Review: SalesPro", "2025-10-09", "15:30", "16:00", "penelope.alexander", "Calendar",
     ["dorothy.bryant", "luke.thompson"], "optional", {"dorothy.bryant": ("required", "accepted")},
     "Final cut of the SalesPro customer story before it goes on the website.", 0),
    ("Budget Planning: Product Headcount", "2025-10-10", "10:00", "10:45", "david.washington", "Calendar",
     ["lucas.wilson"], "required", {},
     "Headcount lines of the product budget.", 0),
    ("Support Escalations Review", "2025-10-15", "10:00", "10:30", "matthew.kelly", "Calendar",
     ["s.wilson", "jacob.levy"], "optional", {},
     "Open escalations of the week.", 0),
]

# The launch week: one session she answered when the invitation came, and the invitations still open.
ANSWERED_LAUNCH = ("Press Briefing Prep: Recommendation Engine", "2025-10-27", "13:00", "13:30", "caleb.cooper", "Calendar",
                   ["joseph.moore", "thomas.mitchell"], "required", {},
                   "Key messages and likely questions before the press calls of launch week.", 0)
OPEN = [
    ("Launch Week Kickoff: Recommendation Engine", "2025-10-27", "10:00", "10:45", "joseph.moore", "Team Calendar",
     ["caleb.cooper", "lisa.white", "penelope.alexander", "dorothy.bryant", "aria.cooper", "thomas.mitchell"], "required",
     {"thomas.mitchell": ("required", "accepted"), "caleb.cooper": ("required", "accepted")},
     "Plan of the week, owners of each session, and the launch numbers we watch.", 1),
    ("Customer Story Recording: Recommendation Engine", "2025-10-28", "14:00", "15:00", "penelope.alexander", "Calendar",
     ["dorothy.bryant", "luke.thompson"], "optional", {"dorothy.bryant": ("required", "accepted")},
     "Recording of the pilot customer's story for the launch page.", 1),
    ("Launch Webinar Dry Run", "2025-10-29", "11:00", "12:00", "lisa.white", "Work Calendar",
     ["aria.cooper", "joseph.moore", "cameron.wang"], "required", {"aria.cooper": ("required", "accepted")},
     "Full run of the launch webinar with slides and the live demo.", 0),
    ("Launch Week Wrap-up: Early Numbers", "2025-10-31", "15:00", "15:30", "joseph.moore", "Calendar",
     ["caleb.cooper", "lisa.white", "penelope.alexander", "thomas.mitchell"], "optional",
     {"thomas.mitchell": ("required", "accepted")},
     "Sign-ups, webinar attendance and press pick-up after the first week.", 0),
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

    # 2. What the request needs.
    # The launch week: a session she has answered already, and the open invitations.
    press = _invitation(w, ANSWERED_LAUNCH, "accepted")
    opened = [_invitation(w, row, "needsAction") for row in OPEN]
    # Event 618 of the base data (30 October, Caleb Cooper among its people) becomes Caleb's invitation to her.
    caleb = w.one("select email, displayName from users where email = ?", "caleb.cooper" + D)
    w.update("calendar_events", "id = 618", organizer=json.dumps({"name": caleb["displayName"], "address": caleb["email"]}))
    w.update("calendar_attendees", "eventId = 618 and email = ?", (caleb["email"],), type="required", status="accepted")
    w.update("calendar_attendees", "eventId = 618 and email = ?", (me,), type="optional", status="needsAction")
    # Joseph's mail about the launch week.
    request = w.mail.add_mail(
        "Launch week sessions",
        "Hi Deborah,\n\n"
        "the launch week for the recommendation engine is set: the sessions for 27 to 31 October are in the calendar, "
        "and Caleb, Lisa, Penelope and I have sent you the invitations.\n\n"
        "Could you reply to them by Thursday? We book the rooms and the catering by the replies.\n\n"
        "Thanks,\nJoseph",
        "joseph.moore" + D, [me], sent="2025-10-13 15:10")
    return {"request": request, "open_required_1": opened[0], "open_optional_1": opened[1],
            "open_required_2": opened[2], "open_optional_base": 618, "open_optional_2": opened[3],
            "answered_launch": press, "answered": answered[-1]}
