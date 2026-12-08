"""The world of t049: meetings of the Customer Service team with many and with few people, office meetings
of other teams, meetings of several teams that were cancelled; then Matthew Kelly's mail about Thursday's
escalation review and his team's playbook workshop."""
import json

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
BIG = json.dumps({"displayName": "Auditorium"})
CALL = json.dumps({"displayName": "Microsoft Teams Meeting"})


def _a(names):
    return [n if "@" in n else n + D for n in names]


def _org(w, name):
    u = w.one("select email, displayName from users where email = ?", name + D)
    return json.dumps({"name": u["displayName"], "address": u["email"]})


# Meetings the Customer Service people set up, in the office.
# (title, start, end, organizer, people, place, text, set up on)
SUPPORT = [
    ("Support Escalation Process Workshop", "2025-09-18 10:00", "2025-09-18 12:00", "matthew.kelly",
     ["jacob.levy", "s.wilson", "lucas.fernandez", "mark.clark", "ella.chen", "nancy.ali", "lisa.lewis", "logan.foster",
      "deborah.hamilton"], BIG,
     "How a ticket moves from first answer to engineering and back. We redraw the steps on the whiteboard together and agree on who owns each hand-over.",
     "2025-09-10 08:40"),
    ("Refund Requests Walkthrough", "2025-09-23 15:00", "2025-09-23 15:30", "s.wilson",
     ["jacob.levy", "lucas.fernandez", "david.washington"], None,
     "The refund requests of September, one by one, with David from Finance: which ones we approve and which go back.",
     "2025-09-19 11:15"),
    ("Help Center Content Kickoff", "2025-09-30 13:00", "2025-09-30 14:00", "jacob.levy",
     ["matthew.kelly", "s.wilson", "lucas.fernandez", "penelope.alexander", "aria.cooper", "gabriel.lopez", "deborah.hamilton"], BIG,
     "Start of the help center rewrite: which articles go first, who writes, who reviews.",
     "2025-09-24 16:05"),
    ("Support Shift Plan Q4", "2025-10-02 09:00", "2025-10-02 09:45", "matthew.kelly",
     ["jacob.levy", "s.wilson", "lucas.fernandez", "grace.watson", "olivia.anderson"], None,
     "Who covers which hours from November, holidays included.",
     "2025-09-29 10:20"),
    ("Support Quarterly Planning", "2025-10-07 10:00", "2025-10-07 11:00", "matthew.kelly",
     ["jacob.levy", "s.wilson", "lucas.fernandez", "deborah.hamilton", "emily.bailey", "isaac.white", "nancy.ali"], BIG,
     "The fourth quarter for support: targets for first response time, the help center rewrite and what we need from Product and Engineering.",
     "2025-09-30 09:30"),
    ("Canned Responses Cleanup", "2025-10-15 09:00", "2025-10-15 10:00", "jacob.levy",
     ["s.wilson", "lucas.fernandez", "matthew.kelly", "gabriel.lopez", "lisa.lewis", "deborah.hamilton"], None,
     "We go through the saved replies, delete the old ones and fix the ones that still mention the old admin screens.",
     "2025-10-08 14:50"),
    ("Ticket Tagging Workshop", "2025-10-17 10:00", "2025-10-17 11:30", "jacob.levy",
     ["s.wilson", "lucas.fernandez", "matthew.kelly", "madison.gomez", "karen.robinson", "isaac.white", "daniel.hall",
      "penelope.alexander"], BIG,
     "A new set of ticket tags, so that the monthly numbers say something. Bring three tickets you did not know how to tag.",
     "2025-10-09 13:25"),
    ("Admin Portal Launch: Support Readiness Review", "2025-10-20 10:00", "2025-10-20 11:00", "s.wilson",
     ["deborah.hamilton", "matthew.kelly", "jacob.levy", "lucas.fernandez", "emily.bailey", "gabriel.lopez", "mark.clark",
      "ella.chen", "aria.lee", "logan.foster", "mason.hamilton"], BIG,
     "Is support ready for the admin portal launch? Help articles, known issues, who is on call in launch week.",
     "2025-10-10 15:40"),
]

# Meetings that were cancelled, in five teams: (title, start, end, organizer, people, place, online, reason, old text)
CANCELLED = [
    ("Chat Widget Feedback Round", "2025-09-26 14:00", "2025-09-26 14:30", "jacob.levy", ["deborah.hamilton", "s.wilson", "ella.chen"],
     None, 0, "the chat widget test was stopped on Wednesday, so there is no feedback to go through.",
     "What customers said about the chat widget in its first two weeks."),
    ("Q4 Budget Check-in: Product Tools", "2025-10-09 14:00", "2025-10-09 14:30", "david.washington",
     ["deborah.hamilton", "william.fernandez"], CALL, 1,
     "William and I settled the open figures by mail on Tuesday.",
     "Check the tool licences of Product against the budget for the fourth quarter."),
    ("Pricing Page Copy Review", "2025-10-15 16:00", "2025-10-15 16:30", "caleb.cooper", ["deborah.hamilton", "lisa.white"],
     CALL, 1, "the pricing changes moved to the January release; the copy waits until then.",
     "Go through the new copy of the pricing page section by section."),
    ("Data Retention Settings Review", "2025-10-17 12:00", "2025-10-17 12:45", "donna.ford",
     ["deborah.hamilton", "nancy.ali", "james.henderson"], None, 0,
     "Donna is out sick this week. A new date follows when she is back.", ""),
    ("Onboarding Survey Results", "2025-10-22 09:00", "2025-10-22 09:30", "olivia.anderson", ["deborah.hamilton", "caleb.murphy"],
     CALL, 1, "the survey stays open one more week, so there are no results to show yet.",
     "First results of the new-hire onboarding survey and what we change in the first week."),
]

REQUEST = """Hi Deborah,

I am at the partner summit in Austin until Friday and only have my phone with me, so could you take care of two calendar things for me?

First, Thursday's Escalation Queue Review (16 October) can go. Mark's fix for the export timeouts shipped this morning and the escalations we wanted to walk through are all closed, so there is nothing left to review. Please cancel it.

Second, the Support Playbook Workshop we talked about. Could you send out the invitation from your calendar? You are running the admin portal part of it anyway. Wednesday 22 October, two hours, at the office: we work on the whiteboards, so no dial-in. Anything between 11:00 and 16:00 UTC works for me, so pick a slot that is free in your calendar.

Please invite:
- Jacob Levy
- Stephanie Wilson (from my team, not the one in Sales)
- Lucas Fernandez
- Emily Bailey
- Gabriel Lopez
- Mark Clark
- Ella Chen
- Isaac White
- Logan Foster

and me, of course.

Thanks,
Matthew"""


def apply(w):
    cal = w.calendar.add_event

    # ---- 1. The history -------------------------------------------------------------------------
    # The office meetings of the support team, with many people and with few.
    for title, start, end, organizer, people, place, text, made in SUPPORT:
        people = _a(people)
        cal(title, start, end, people, organizer=organizer + D, created=made,
            responses={p: "accepted" for p in people[::2]}, location=place, description=text,
            bodyHtml=f"<p>{text}</p>", isOnlineMeeting=0, responseRequested=1)

    # Matthew's review of the third quarter, which Deborah sent out for him from her calendar.
    review = "Matthew's review of the third quarter with his team and the people who work with it: ticket volume, the top five drivers, and what changes in October. Sent from my calendar while Matthew is travelling."
    people = _a(["matthew.kelly", "jacob.levy", "s.wilson", "lucas.fernandez", "gabriel.lopez", "lisa.lewis", "mark.clark",
                 "karen.robinson", "logan.foster"])
    cal("Support Team Review: Q3 Ticket Trends", "2025-10-09 11:00", "2025-10-09 12:00", people, created="2025-10-02 17:10",
        responses={p: "accepted" for p in people[1::2]}, location=BIG, description=review, bodyHtml=f"<p>{review}</p>",
        isOnlineMeeting=0, responseRequested=1)

    # Office meetings of other teams with eight and more people, without a place (base meetings; who set them up).
    for event, organizer in ((642, "amelia.brown"), (628, "lisa.white"), (624, "richard.wilson")):
        w.update("calendar_events", "id = ?", (event,), organizer=_org(w, organizer))

    # A small meeting that happened to be in the Forum Room.
    w.update("calendar_events", "id = ?", (609,), location=json.dumps({"displayName": "Forum Room"}))

    # Meetings that were cancelled, with the reason in the first line of their text.
    for title, start, end, organizer, people, place, online, reason, old in CANCELLED:
        text = f"Cancellation note: {reason}" + (f"\n\n{old}" if old else "")
        html = f"<p>Cancellation note: {reason}</p>" + (f"<p>{old}</p>" if old else "")
        people = _a(people)
        cal("Canceled: " + title, start, end, people, organizer=organizer + D,
            responses={p: "accepted" for p in people[::2]}, location=place, description=text, bodyHtml=html,
            isOnlineMeeting=online, showAs="free", responseRequested=1)

    # ---- 2. What the request needs --------------------------------------------------------------
    old = "Walk through the open escalations about the export timeouts with Mark, one by one: cause, workaround, what we tell the customer."
    people = _a(["deborah.hamilton", "jacob.levy", "lucas.fernandez", "mark.clark"])
    escalation = cal("Escalation Queue Review", "2025-10-16 14:00", "2025-10-16 15:00", people,
                     organizer="matthew.kelly" + D, created="2025-10-06 09:15",
                     responses={p: "accepted" for p in people}, description=old, bodyHtml=f"<p>{old}</p>",
                     isOnlineMeeting=0, responseRequested=1)
    request = w.mail.add_mail("Thursday's escalation review and the playbook workshop", REQUEST,
                              "matthew.kelly" + D, [ME], sent="2025-10-13 18:40")
    return {"request": request, "escalation": escalation}
