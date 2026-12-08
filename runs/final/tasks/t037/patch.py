"""The world of t037: Deborah's answers to the invitations of her colleagues since the middle of September, and the launch week of Marketing."""
import json

D = "@cultivacore.com"


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Invitations from colleagues that Deborah answered. Those she declined are all on the default calendar:
# list_calendar_events leaves out an event of another calendar once her answer is "declined".
# (title, day, start, end, organizer, calendar, other attendees, her type, {other attendee: (type, response)}, text, in person)
INVITATIONS = [
    ("Campaign Retro: Summer Webinar Series", "2025-09-15", "14:30", "15:15", "caleb.cooper", "Calendar",
     ["lisa.white", "aria.cooper", "emily.bailey"], "optional", {"emily.bailey": ("optional", "accepted")},
     "What worked in the summer webinars and what we drop.", 1),
    ("Engineering Demo Hour", "2025-09-15", "11:45", "12:45", "cameron.wang", "Calendar",
     ["mark.clark", "ella.chen", "mary.ford", "oliver.baker", "lisa.lewis"], "optional",
     {"oliver.baker": ("optional", "accepted"), "lisa.lewis": ("optional", "accepted")},
     "Three short demos from the platform squads.", 0),
    ("Launch Messaging Workshop", "2025-09-17", "10:00", "11:00", "joseph.moore", "Team Calendar",
     ["caleb.cooper", "lisa.white", "lucas.wilson"], "required", {},
     "Headline and three proof points for the recommendation engine.", 1),
    ("Office Hours: Data Platform Migration", "2025-09-19", "15:00", "15:30", "richard.foster", "Calendar",
     ["andrew.torres", "susan.adams"], "optional", {},
     "Drop in with questions about the migration plan.", 0),
    ("Vendor Onboarding Walkthrough", "2025-09-19", "10:00", "11:00", "owen.walker", "Calendar",
     ["logan.foster", "daniel.hall", "grace.watson", "michelle.garcia"], "optional",
     {"michelle.garcia": ("optional", "accepted"), "daniel.hall": ("required", "declined")},
     "The new onboarding steps for vendors, end to end.", 1),
    ("Brand Refresh Preview", "2025-09-22", "10:00", "10:45", "joseph.moore", "Calendar",
     ["dorothy.bryant", "penelope.alexander", "lucas.wilson"], "optional", {"lucas.wilson": ("optional", "accepted")},
     "First look at the new logo and colours.", 1),
    ("Support Ticket Trends: August Readout", "2025-09-23", "14:00", "14:30", "matthew.kelly", "Calendar",
     ["jacob.levy", "lucas.fernandez"], "optional", {},
     "August numbers by product area.", 0),
    ("Engineering Demo Hour", "2025-09-24", "11:00", "12:00", "cameron.wang", "Work Calendar",
     ["mark.clark", "andrew.torres", "gabriel.lopez"], "required", {"gabriel.lopez": ("optional", "accepted")},
     "Notification service: delivery receipts and the retry queue.", 0),
    ("Quarter-End Forecast Call", "2025-09-25", "16:00", "16:30", "stephanie.wilson", "Calendar",
     ["cameron.bryant", "mary.williams", "david.washington"], "optional", {"david.washington": ("optional", "accepted")},
     "Last forecast of the quarter.", 0),
    ("Webinar Topics Brainstorm", "2025-09-26", "13:30", "14:15", "lisa.white", "Calendar",
     ["aria.cooper", "penelope.alexander", "evelyn.bailey"], "optional", {"evelyn.bailey": ("optional", "tentative")},
     "Topics for the winter webinars.", 0),
    ("New Hire Welcome Coffee", "2025-09-29", "11:00", "11:30", "olivia.anderson", "Calendar",
     ["caleb.murphy", "madison.gomez", "ethan.bryant"], "optional", {},
     "Say hello to the people who joined in September.", 1),
    ("Customer Newsletter: October Topics", "2025-09-30", "13:00", "13:30", "caleb.cooper", "Calendar",
     ["dorothy.bryant", "lisa.white"], "required", {},
     "Product news for the October issue.", 0),
    ("Deal Desk: October Renewals", "2025-10-01", "14:00", "14:45", "luke.thompson", "Calendar",
     ["ethan.coleman", "matthew.taylor", "william.fernandez"], "optional", {"william.fernandez": ("optional", "accepted")},
     "Renewals that close in October and their discounts.", 0),
    ("Engineering Demo Hour", "2025-10-02", "15:00", "16:00", "cameron.wang", "Calendar",
     ["mark.clark", "dorothy.bell", "lily.lopez", "evelyn.bailey"], "optional", {"evelyn.bailey": ("optional", "accepted")},
     "Demos: search indexing, the new audit log.", 0),
    ("Trade Show Booth Planning", "2025-10-03", "11:00", "11:45", "penelope.alexander", "Calendar",
     ["aria.cooper", "joseph.moore", "mason.hamilton"], "optional", {"mason.hamilton": ("optional", "accepted")},
     "Booth layout and the demo stations for November.", 1),
    ("Budget Planning Q&A", "2025-10-06", "14:00", "14:30", "david.washington", "Calendar",
     ["george.nelson", "lucas.wilson", "richard.bennett"], "optional", {"richard.bennett": ("optional", "accepted")},
     "Questions on the Q4 budget template.", 0),
    ("Case Study Kickoff: Admin Portal", "2025-10-07", "11:00", "11:45", "lisa.white", "Team Calendar",
     ["caleb.cooper", "gabriel.lopez"], "required", {},
     "Which customers we ask and what the story is.", 0),
    ("Enablement Brown Bag: Objection Handling", "2025-10-08", "11:00", "11:45", "stephanie.wilson", "Calendar",
     ["matthew.taylor", "daniel.anderson", "emily.bailey"], "optional", {"emily.bailey": ("optional", "accepted")},
     "Bring your hardest customer objection.", 1),
    ("Design Critique: Settings Redesign", "2025-10-09", "11:00", "12:00", "oliver.baker", "Calendar",
     ["lisa.lewis", "gabriel.lopez", "mary.ford"], "optional", {},
     "Second round on the settings pages.", 0),
    ("Launch Week Planning", "2025-10-10", "10:00", "10:45", "joseph.moore", "Calendar",
     ["caleb.cooper", "lisa.white", "thomas.mitchell"], "required", {},
     "Who runs which session in the week of 20 October.", 1),
    ("Launch Assets Review: Email Templates", "2025-10-10", "11:30", "12:00", "caleb.cooper", "Calendar",
     ["dorothy.bryant", "aria.cooper", "madison.gomez"], "optional", {"madison.gomez": ("optional", "accepted")},
     "Last look at the three launch mails.", 0),
    ("Budget Planning: Product Headcount", "2025-10-13", "10:00", "10:45", "david.washington", "Calendar",
     ["lucas.wilson"], "required", {},
     "Headcount lines of the product budget.", 0),
    ("Architecture Guild: Event Bus Options", "2025-10-13", "16:00", "17:00", "amelia.brown", "Calendar",
     ["cameron.wang", "aria.hamilton", "karen.robinson", "mark.peterson"], "optional", {},
     "Comparison of the three candidates for the event bus.", 0),
    ("Support Escalations Review", "2025-10-15", "10:00", "10:30", "matthew.kelly", "Calendar",
     ["s.wilson", "jacob.levy"], "optional", {},
     "Open escalations of the week.", 0),
    ("Analyst Day Prep", "2025-10-16", "13:00", "13:30", "joseph.moore", "Calendar",
     ["thomas.mitchell", "caleb.cooper", "richard.bennett"], "optional", {"richard.bennett": ("optional", "accepted")},
     "Run of show for the analyst day in November.", 0),
    ("Launch Readiness Check", "2025-10-17", "11:00", "11:30", "caleb.cooper", "Team Calendar",
     ["joseph.moore", "lisa.white", "lucas.wilson"], "required", {},
     "Open points before the launch week starts.", 0),
]

# A session of the launch week that she has answered already.
ANSWERED = ("Launch Day Go/No-Go", "2025-10-24", "14:00", "14:30", "joseph.moore", "Calendar",
            ["thomas.mitchell", "caleb.cooper", "lucas.wilson"], "required", {},
            "Final decision on the launch.", 0)

# The sessions of the launch week (20 to 24 October) that she has not answered.
OPEN = [
    ("Launch Week Kickoff: Recommendation Engine", "2025-10-20", "09:30", "10:00", "joseph.moore", "Team Calendar",
     ["caleb.cooper", "lisa.white", "thomas.mitchell", "lucas.wilson"], "required",
     {"lucas.wilson": ("required", "needsAction")},
     "The plan of the week, day by day.", 1),
    ("Press Briefing Dry Run", "2025-10-22", "13:00", "13:45", "caleb.cooper", "Calendar",
     ["penelope.alexander", "dorothy.bryant", "joseph.moore", "emily.bailey"], "optional",
     {"emily.bailey": ("optional", "accepted"), "dorothy.bryant": ("required", "needsAction")},
     "Run-through of the briefing for the trade press.", 1),
    ("Social Media War Room Walkthrough", "2025-10-23", "14:00", "14:30", "lisa.white", "Calendar",
     ["aria.cooper", "dorothy.bryant", "gabriel.lopez"], "optional",
     {"gabriel.lopez": ("optional", "needsAction")},
     "How we watch and answer the channels on launch day.", 0),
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
    past = {row[0]: _invitation(w, row, "declined" if row[7] == "optional" else "accepted") for row in INVITATIONS}
    # The one invitation of the base data of that sort that she had answered (All Hands, February).
    w.update("calendar_attendees", "eventId = 213 and email = ?", (me,), status="declined")

    # 2. What the request needs.
    # The launch week: one session she has answered, three new ones she has not.
    answered = _invitation(w, ANSWERED, "accepted")
    opened = [_invitation(w, row, "needsAction") for row in OPEN]
    # The go-to-market review of 21 October is in the base data (event 637); here it is Lisa White's meeting,
    # and Deborah has not answered it yet.
    review = w.one("select id from calendar_events where title = 'Final Go-to-Market Review Before Product Launch' "
                   "and startDateTime like '2025-10-21%'")["id"]
    w.update("calendar_events", "id = ?", (review,),
             organizer=json.dumps({"name": "Lisa White", "address": "lisa.white" + D}))
    w.update("calendar_attendees", "eventId = ? and email = ?", (review, "lisa.white" + D), type="required", status="accepted")
    w.update("calendar_attendees", "eventId = ? and email = ?", (review, me), status="needsAction")
    # Caleb's mail.
    request = w.mail.add_mail(
        "Launch week: your answers to the invitations",
        "Hi Deborah,\n\n"
        "next week is launch week for the recommendation engine, and the invitations are all out: Joseph's kickoff on "
        "Monday, Lisa's go-to-market review on Tuesday, and the sessions that the three of us set up around them, up to "
        "the go/no-go on Friday.\n\n"
        "I have your answer for the go/no-go, but four of the others for 20 to 24 October still show nothing from you. "
        "Could you respond to them by Wednesday? I am fixing the rooms on Thursday and want to know who is in each "
        "session.\n\n"
        "Thanks,\nCaleb",
        "caleb.cooper" + D, [me], sent="2025-10-13 15:40")
    return {"request": request, "open_required_1": opened[0], "open_required_2": review, "open_optional_1": opened[1],
            "open_optional_2": opened[2], "answered": answered, "past_answer": past["Analyst Day Prep"]}
