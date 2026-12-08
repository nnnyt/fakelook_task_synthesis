"""The world of t006: Deborah's to-do lists since March, and Stephanie Wilson's mail after a call."""


def apply(w):
    # ---- 1. The history: her three to-do lists -------------------------------------------
    w.todo.add_list("Tasks", default=True, created="2025-03-03 08:00")
    someday = w.todo.add_list("Someday", created="2025-03-03 08:05")
    backlog = w.todo.add_list("Backlog", created="2025-04-14 09:30")

    def eve(due):                       # the day before the due day, 16:00
        return w.shift(due[:10] + " 16:00", days=-1)

    # The working list: every task has a due time. (title, created, due, completed, important, body)
    tasks = [
        ("Review H1 churn analysis",                         "2025-06-02 09:10", "2025-06-06 17:00", "2025-06-05 15:40", False, None),
        ("Signed NDA for the Brightwater pilot (from Mary)",  "2025-06-11 13:25", "2025-06-18 12:00", "2025-06-17 09:05", False, None),
        ("Send roadmap summary to Lucas",                     "2025-06-24 08:45", "2025-06-27 15:00", "2025-06-27 11:20", True,  None),
        ("Q2 pipeline numbers by segment (from Cameron)",     "2025-07-01 10:05", "2025-07-08 17:00", "2025-07-08 08:30", False, "For the mid-year roadmap review."),
        ("Book travel for the customer summit",               "2025-07-09 16:30", "2025-07-15 18:00", "2025-07-14 10:15", False, None),
        ("Prepare slides for Cameron's QBR",                  "2025-07-21 09:00", "2025-07-29 12:00", "2025-07-28 17:45", True,  None),
        ("Updated SSO cost estimate (from David)",            "2025-07-30 11:40", "2025-08-05 15:00", "2025-08-06 09:10", False, None),
        ("Submit Q3 OKR draft",                               "2025-08-04 08:20", "2025-08-08 17:00", "2025-08-08 13:00", True,  None),
        ("Call Mary about the renewal deck",                  "2025-08-12 14:15", "2025-08-14 15:00", "2025-08-14 15:30", False, None),
        ("Usability test recordings (from Emily)",            "2025-08-19 10:50", "2025-08-26 18:00", "2025-08-25 16:20", False, "Five sessions, she said the last one is on the 22nd."),
        ("Renew design tool licence",                         "2025-08-27 09:35", "2025-09-01 12:00", "2025-08-29 10:00", False, None),
        ("Write release notes for Admin Portal 2.4",          "2025-09-02 08:55", "2025-09-05 17:00", "2025-09-05 16:10", False, None),
        ("Customer reference list for the launch (from Luke)", "2025-09-08 15:20", "2025-09-12 15:00", "2025-09-12 09:40", True, None),
        ("Expense report for September",                      "2025-09-15 09:00", "2025-09-19 18:00", "2025-09-18 11:30", False, None),
        ("Answer on the data residency question (from Mary)", "2025-09-17 13:10", "2025-09-24 12:00", "2025-09-23 14:50", False, None),
        ("Prepare questions for the user interviews",         "2025-09-22 10:25", "2025-09-26 15:00", "2025-09-26 09:00", False, None),
        ("Draft launch FAQ with Caleb",                       "2025-09-29 11:15", "2025-10-03 17:00", "2025-10-02 17:20", False, None),
        ("Revised campaign timeline (from Caleb)",            "2025-10-01 09:30", "2025-10-07 18:00", "2025-10-07 10:05", False, None),
        ("Review notification service spec",                  "2025-10-02 14:40", "2025-10-09 12:00", "2025-10-09 11:00", True,  None),
        ("Send interview summary to Richard",                 "2025-10-06 08:30", "2025-10-10 17:00", "2025-10-10 15:15", False, None),
        ("Finalise agenda for the roadmap planning",          "2025-10-07 16:05", "2025-10-17 15:00", None,               True,  None),
        ("Headcount plan for 2026 (from David)",              "2025-10-08 10:20", "2025-10-16 17:00", None,               False, "He needs sign-off from George first."),
        ("Approve vendor invoice for the survey tool",        "2025-10-09 09:45", "2025-10-15 12:00", None,               False, None),
        ("Updated competitor matrix (from Emily)",            "2025-10-09 15:30", "2025-10-20 18:00", None,               False, None),
        ("Prepare demo script for Luke's customer visit",     "2025-10-10 11:00", "2025-10-28 15:00", None,               False, None),
        ("Feedback form for the feature showcase",            "2025-10-10 16:20", "2025-11-05 17:00", None,               False, None),
    ]
    for title, created, due, completed, important, body in tasks:
        w.todo.add_task(title, list="Tasks", created=created, due=due, completed=completed,
                        important=important, body=body, reminder=eve(due))

    # The open-ended ones: no due time, no reminder. (title, created, completed, important, body)
    ideas = [
        ("Read up on usage-based pricing models",              "2025-03-10 09:20", None,               False, None),
        ("Try the new roadmap template",                       "2025-03-27 14:05", "2025-05-12 10:30", False, None),
        ("Look into a customer advisory board",                "2025-04-08 11:45", None,               True,  "Came up twice in renewal calls. Who would own it?"),
        ("Tidy up the shared drive for the portal team",       "2025-04-29 16:10", "2025-07-03 09:15", False, None),
        ("Ask Lucas about a product offsite",                  "2025-05-15 08:50", None,               False, None),
        ("Compare survey tools",                               "2025-06-03 13:30", "2025-08-20 14:00", False, "Current contract runs until next spring."),
        ("Shadow a support shift",                             "2025-06-19 10:00", None,               False, None),
        ("Intro to the new analytics vendor (from Richard)",   "2025-07-07 15:25", None,               False, None),
        ("Write up lessons from the 2.4 launch",               "2025-08-11 09:40", None,               True,  None),
        ("Explore a joint webinar with Marketing",             "2025-08-28 12:15", "2025-09-30 16:45", False, None),
        ("Photos from the customer summit (from Luke)",        "2025-09-11 17:00", None,               False, None),
        ("Sit in on a few sales discovery calls",              "2025-09-25 10:35", None,               False, "Mary offered to bring me along."),
        ("Think about a public changelog",                     "2025-10-06 14:50", None,               False, None),
    ]
    for title, created, completed, important, body in ideas:
        w.todo.add_task(title, list="Someday", created=created, completed=completed,
                        important=important, body=body)

    # The project list of the Admin Portal: feature items with their delivery dates.
    portal = [
        ("Admin Portal: bulk user import",        "2025-04-14 09:40", "2025-09-30 17:00", "2025-09-29 12:00"),
        ("Admin Portal: SCIM provisioning",       "2025-04-14 09:42", "2025-08-15 12:00", "2025-08-15 10:20"),
        ("Admin Portal: role templates",          "2025-05-20 11:05", "2025-10-31 17:00", None),
        ("Admin Portal: usage dashboard filters", "2025-08-05 10:10", "2025-11-14 15:00", None),
        ("Admin Portal: dark mode",               "2025-09-16 15:30", "2025-12-05 18:00", None),
    ]
    for title, created, due, completed in portal:
        w.todo.add_task(title, list="Backlog", created=created, due=due, completed=completed, reminder=eve(due))

    # ---- 2. What the request needs: Stephanie's mail after the call -----------------------
    mail = w.mail.add_mail(
        "After our call: three things",
        "Hi Deborah,\n\n"
        "thanks for the call this morning. So that neither of us forgets, this is what we agreed:\n\n"
        "1. You send Northfield Logistics the revised pricing summary for the Admin Portal add-on. "
        "They decide in their board meeting, so it has to be with them by Tuesday 21 October.\n\n"
        "2. I owe you the win/loss notes on last quarter's Admin Portal deals. I am still collecting them from "
        "the account team; you will have them from me on the day of your \"Analyze Competition and Market Position "
        "for Admin Portal\" session, before it starts. I don't have the date in front of me, it is in your calendar.\n\n"
        "3. The idea from the end of the call, a small roundtable with three or four of my accounts: nothing we "
        "have to act on now, but you said you would like to look into it when there is room.\n\n"
        "Best,\nStephanie Wilson",
        sender="stephanie.wilson@cultivacore.com", to=[w.me["email"]], sent="2025-10-13 14:20")
    return {"request": mail, "someday": someday, "backlog": backlog}
