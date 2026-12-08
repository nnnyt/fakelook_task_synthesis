"""World of t046: Deborah's to-do lists since the summer, the cards of outside directors, and
Mary Williams's mail about a new person at Healthcare Solutions to whom Deborah owes an overview."""

# Her default list 'Tasks'. (title, created, due, completed, important, body)
# Due times are in the afternoon; the weekdays, lists, titles and importance vary.
TASKS = [
    ("Review H1 churn analysis",                    "2025-07-01 09:10", "2025-07-04 17:00", "2025-07-03 15:40", False, None),
    ("Send roadmap summary to Lucas",               "2025-07-07 08:45", "2025-07-11 15:00", "2025-07-11 11:20", True,  None),
    ("Book travel for the customer summit",         "2025-07-14 16:30", "2025-07-21 12:00", "2025-07-19 10:15", False, None),
    ("Prepare slides for Cameron's QBR",            "2025-07-22 09:00", "2025-07-30 16:30", "2025-07-29 17:45", True,  None),
    ("Submit Q3 OKR draft",                         "2025-08-01 08:20", "2025-08-07 18:00", "2025-08-07 13:00", True,  None),
    ("Call Mary about the renewal deck",            "2025-08-11 14:15", "2025-08-18 15:00", "2025-08-18 14:30", False, None),
    ("Renew design tool licence",                   "2025-08-20 09:35", "2025-08-29 12:00", "2025-08-27 10:00", False, "Seats for the whole product team."),
    ("Write release notes for Admin Portal 2.4",    "2025-09-01 08:55", "2025-09-05 17:00", "2025-09-05 16:10", False, None),
    ("Expense report for August",                   "2025-09-03 09:00", "2025-09-11 18:00", "2025-09-10 11:30", False, None),
    ("Prepare questions for the user interviews",   "2025-09-12 10:25", "2025-09-17 15:00", "2025-09-16 09:00", False, None),
    ("Answer the data residency questionnaire",     "2025-09-18 13:10", "2025-09-29 12:00", "2025-09-26 14:50", True,  "Legal needs it before they sign off."),
    ("Draft launch FAQ with Caleb",                 "2025-09-26 11:15", "2025-10-03 17:00", "2025-10-02 17:20", False, None),
    ("Send interview summary to Richard",           "2025-10-03 08:30", "2025-10-10 16:30", "2025-10-09 15:15", False, None),
    ("Approve vendor invoice for the survey tool",  "2025-10-07 09:45", "2025-10-15 12:00", None,               False, None),
    ("Finalise agenda for the roadmap planning",    "2025-10-08 16:05", "2025-10-17 15:00", None,               True,  None),
    ("Headcount plan for 2026",                     "2025-10-09 10:20", "2025-10-27 17:00", None,               False, "Needs sign-off from George first."),
    ("Prepare demo script for Luke's customer visit", "2025-10-10 11:00", "2025-11-04 18:00", None,             False, None),
]

# Things without a deadline on the same list: no due time.
UNDATED = [
    ("Read up on usage-based pricing models",       "2025-07-09 09:20", None,               False),
    ("Shadow a support shift",                      "2025-08-05 10:00", "2025-09-12 16:00", False),
    ("Write up lessons from the 2.4 launch",        "2025-09-10 09:40", None,               True),
    ("Think about a public changelog",              "2025-10-06 14:50", None,               False),
]

# The project list of the Admin Portal release.
PORTAL = [
    ("Admin Portal 2.5: sign off role templates",   "2025-08-12 09:40", "2025-09-24 15:00", "2025-09-23 12:00"),
    ("Admin Portal 2.5: usage dashboard review",    "2025-09-15 11:05", "2025-10-20 17:00", None),
    ("Admin Portal 2.5: go/no-go checklist",        "2025-10-01 10:10", "2025-11-12 16:30", None),
]

# Outside people with a director's post: the 'Sales Director' cards of the base data, and three
# cards whose holders became directors since. (name, company, new title or None)
DIRECTORS = [
    ("Aisha Li", "Tech Innovations LLC", None),
    ("Fatima Stevens", "Professional Services LLC", None),
    ("Helen Iyer", "Enterprise Software Co", None),
    ("Ivan Robertson", "Healthcare Solutions", None),
    ("Jack Guzman", "Creative Design Studio", None),
    ("Katherine Rice", "Business Partners Ltd", None),
    ("Raymond Simpson", "Data Analytics Firm", None),
    ("Roger Olson", "Cloud Services Inc", None),
    ("Tatiana Mcdonald", "Manufacturing Partners", None),
    ("Valentina Reyes", "Cloud Services Inc", None),
    ("William Harrison", "Manufacturing Partners", None),
    ("Kevin Daniels", "Healthcare Solutions", "Director of Patient Services"),
    ("Timothy Hicks", "Healthcare Solutions", "Director of Business Development"),
    ("Brenda Simmons", "Cloud Services Inc", "Director of Partnerships"),
]
PROMOTED = {"Kevin Daniels": "2025-09-02 14:12", "Timothy Hicks": "2025-06-23 16:48", "Brenda Simmons": "2025-08-19 10:37"}


def apply(w):
    def reminder(due):
        # two calendar days before the due day, in the morning
        return w.shift(due[:10] + " 09:00", days=-2)

    # 1. The history.
    # Her to-do lists: every task with a due time has its reminder; the undated ones have none.
    w.todo.add_list("Tasks", default=True, created="2025-07-01 09:00")
    portal = w.todo.add_list("Admin Portal 2.5", created="2025-08-12 09:30")
    for title, created, due, completed, important, body in TASKS:
        w.todo.add_task(title, list="Tasks", created=created, due=due, completed=completed,
                        important=important, body=body, reminder=reminder(due))
    for title, created, completed, important in UNDATED:
        w.todo.add_task(title, list="Tasks", created=created, completed=completed, important=important)
    for title, created, due, completed in PORTAL:
        w.todo.add_task(title, list="Admin Portal 2.5", created=created, due=due, completed=completed,
                        reminder=reminder(due))

    # The cards of outside directors. All other outside cards keep the plain department.
    for name, company, title in DIRECTORS:
        cid = w.one("select id from contacts where displayName = ? and companyName = ? and department = 'External'",
                    name, company)["id"]
        columns = {"department": "External - " + "Executive"}
        if title:
            columns["jobTitle"] = title
            columns["lastModifiedDateTime"] = w.iso(PROMOTED[name])
        w.update("contacts", "id = ?", (cid,), **columns)

    # 2. What the request needs: Mary's mail about the new person at Healthcare Solutions.
    request = w.mail.add_mail(
        subject="Healthcare Solutions: Rebecca Adeyemi and the scheduling API",
        body=("Hi Deborah,\n\n"
              "Zoe Gray from Healthcare Solutions introduced me to Rebecca Adeyemi on Friday. Rebecca joined "
              "them last month and now runs their digital health programme, which includes the rollout of our "
              "scheduling module across their clinics.\n\n"
              "On our call this morning she asked for a short written overview of what is planned for the "
              "scheduling API in the next two releases, so that her team can plan their integration work. I told "
              "her you would send it to her by Wednesday 22 October, ahead of their planning meeting later that week.\n\n"
              "We have no card for her yet. Her signature:\n\n"
              "Rebecca Adeyemi\n"
              "Director of Digital Health\n"
              "Healthcare Solutions\n"
              "rebecca.adeyemi@healthcaresolutions.com\n"
              "+1 615 555 0147\n"
              "1100 Charlotte Avenue, Nashville, TN 37203\n\n"
              "Thanks!\nMary"),
        sender="mary.williams@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 16:20",
    )
    return {"request": request, "portal_list": portal}
