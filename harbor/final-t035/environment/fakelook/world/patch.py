"""World of t035: Deborah's to-do lists (one for each project she ran this year, and her standing
lists), and the mail thread with Marketing about the notifications launch campaign."""

CHECK = "Weekly review"

# (list name, created, [(title, created, due, completed, important)])
PROJECTS = [
    ("Onboarding checklist redesign", "2025-02-03 10:15", [
        ("Collect the drop-off numbers per onboarding step", "2025-02-03 10:40", "2025-02-14 17:00", "2025-02-13 11:20", False),
        ("Run five usability sessions on the new checklist", "2025-02-17 09:05", "2025-03-07 12:00", "2025-03-06 15:45", True),
        ("Agree the empty-state texts with Design", "2025-03-04 14:30", None, "2025-03-18 10:10", False),
        ("Write the rollout note for Customer Service", "2025-03-20 08:50", "2025-04-04 17:00", "2025-04-03 16:05", False),
    ]),
    ("Mobile SDK partner pilot", "2025-03-24 13:20", [
        ("Pick the three pilot partners", "2025-03-24 13:45", "2025-04-04 16:00", "2025-04-02 09:30", True),
        ("Set up the shared feedback form", "2025-04-07 11:10", "2025-04-11 17:00", "2025-04-10 14:15", False),
        ("Summarise the integration problems of the first month", "2025-05-12 10:00", "2025-05-23 12:00", "2025-05-26 09:40", False),
        ("Decide whether the pilot goes on after June", "2025-06-02 15:35", "2025-06-20 17:00", "2025-06-19 13:00", False),
        ("Send the thank-you notes to the pilot contacts", "2025-06-23 09:15", None, None, False),
    ]),
    ("Customer advisory board", "2025-05-06 09:40", [
        ("Draw up the list of invited customers", "2025-05-06 10:05", "2025-05-16 17:00", "2025-05-15 12:25", False),
        ("Agree the agenda of the first session with Sales", "2025-05-21 14:50", "2025-06-06 15:00", "2025-06-05 10:35", False),
        ("Write up the takeaways of the June session", "2025-06-27 08:45", "2025-07-04 17:00", "2025-07-07 09:10", True),
    ]),
    ("Search relevance tuning", "2025-06-30 15:05", [
        ("Get the top 200 failed queries from Engineering", "2025-06-30 15:30", "2025-07-11 17:00", "2025-07-09 16:20", False),
        ("Define the success measure for the experiment", "2025-07-08 10:20", "2025-07-18 12:00", "2025-07-17 11:00", True),
        ("Go through the synonym list with Customer Service", "2025-07-28 13:15", "2025-08-08 17:00", "2025-08-08 15:30", False),
        ("Read out the experiment results", "2025-08-19 09:55", "2025-09-05 16:00", "2025-09-04 14:45", False),
    ]),
    ("Billing settings revamp", "2025-08-18 11:30", [
        ("List the invoice fields Finance needs", "2025-08-18 11:55", "2025-08-29 17:00", "2025-08-28 10:15", False),
        ("Walk through the wireframes with two admins", "2025-09-03 14:05", "2025-09-19 12:00", "2025-09-18 16:40", False),
        ("Clear the tax wording with Legal", "2025-09-22 09:25", "2025-10-17 17:00", None, True),
        ("Plan the migration of saved payment methods", "2025-10-02 10:45", "2025-10-31 17:00", None, False),
        ("Ask Support for the top billing complaints", "2025-10-07 15:10", None, None, False),
    ]),
    ("Usage analytics export", "2025-09-29 08:55", [
        ("Collect the export formats customers ask for", "2025-09-29 09:20", "2025-10-10 17:00", "2025-10-09 11:50", False),
        ("Size the work with the data team", "2025-10-06 13:40", "2025-10-24 12:00", None, False),
        ("Draft the one-pager for the steering group", "2025-10-10 10:30", "2025-11-07 17:00", None, True),
    ]),
]

STANDING = [
    ("Errands", "2025-01-08 08:10", [
        ("Renew the parking permit", "2025-02-11 08:30", "2025-02-28 17:00", "2025-02-25 12:40", False),
        ("Pick up the framed prints", "2025-05-30 17:45", None, "2025-06-03 18:10", False),
        ("Book the car inspection", "2025-09-08 07:55", "2025-10-20 09:00", None, False),
        ("Return the library books", "2025-10-11 10:20", None, None, False),
    ]),
    ("Reading", "2025-01-08 08:15", [
        ("Inspired, part three", "2025-02-19 19:40", None, "2025-03-22 21:00", False),
        ("The pricing teardown that Jessica sent", "2025-06-12 12:30", None, None, False),
        ("State of product analytics report", "2025-08-26 08:20", None, None, False),
        ("Escaping the Build Trap", "2025-10-05 18:15", None, None, False),
    ]),
]

INBOX_TASKS = [
    ("Renew the conference pass", "2025-07-15 09:00", "2025-07-31 17:00", "2025-07-29 10:10", False),
    ("Send feedback on Evelyn's PRD draft", "2025-09-16 14:20", "2025-09-23 17:00", "2025-09-22 16:00", False),
    ("Submit September expenses", "2025-10-01 09:05", "2025-10-10 17:00", "2025-10-08 11:30", False),
    ("Fill in the engagement survey", "2025-10-08 16:45", "2025-10-17 17:00", None, False),
    ("Order a second monitor cable", "2025-10-13 10:00", None, None, False),
]

KICKOFF = """Hi Deborah,

good to have you on board for the notifications launch campaign. We go live with the campaign on Monday 10 November, and everything below works back from that date.

Who does what:

Deborah
- Send Dorothy the final list of the new notification features, each with a one-line description, by Friday 17 October.
- Brief the Sales team on the new notification settings, by Wednesday 29 October.
- Have the walkthrough deck ready for the "Feature Showcase: New User Notification Capabilities" in the first week of November. It is due on the day of the showcase. I am not on that invitation, so please take the day from your calendar.

Dorothy
- Build the campaign landing page, by 31 October.

Lisa
- Write the press release, by 24 October.

Aria
- Set up the customer email sequence, by 5 November.

Caleb keeps the campaign plan and will chase all of us.

Thanks,
Joseph
"""

FOLLOW_UP = """Hi Deborah,

one change to Joseph's list: Sales has moved its enablement slot, so your briefing of the Sales team is now due on Monday 3 November instead of 29 October. Everything else stays as Joseph wrote it.

Best,
Caleb
"""


def add_tasks(w, list_name, tasks):
    for title, created, due, completed, important in tasks:
        w.todo.add_task(title, list=list_name, created=created, due=due, completed=completed, important=important)


def apply(w):
    # 1. The history: Deborah's to-do lists. The default list and her standing lists, then one list
    #    for each project of the year, in the order in which she opened them.
    w.todo.add_list("Tasks", created="2025-01-08 08:05", default=True)
    add_tasks(w, "Tasks", INBOX_TASKS)
    for name, created, tasks in STANDING:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)
    for name, created, tasks in PROJECTS:
        w.todo.add_list(name, created=created)
        w.todo.add_task(CHECK, list=name, created=created, recurrence="weekly")
        add_tasks(w, name, tasks)

    # 2. What the request needs: the mail of the VP of Marketing with the owners of the campaign's
    #    items, and the Marketing Manager's follow-up that moves one of Deborah's dates.
    kickoff = w.mail.add_mail(
        "Notifications launch campaign: who does what", KICKOFF,
        sender="joseph.moore@cultivacore.com", to=["deborah.hamilton@cultivacore.com"],
        cc=["caleb.cooper@cultivacore.com", "dorothy.bryant@cultivacore.com", "lisa.white@cultivacore.com",
            "aria.cooper@cultivacore.com"],
        sent="2025-10-09 15:35")
    follow_up = w.mail.add_mail(
        "Re: Notifications launch campaign: who does what", FOLLOW_UP,
        sender="caleb.cooper@cultivacore.com", to=["deborah.hamilton@cultivacore.com"],
        cc=["joseph.moore@cultivacore.com"], reply_to=kickoff,
        sent="2025-10-13 11:05")
    return {"request": kickoff, "follow_up": follow_up}
