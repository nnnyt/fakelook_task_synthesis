"""World of t009: Deborah's to-do lists (project lists and standing lists), and Matthew Kelly's
kickoff mail for the help center migration."""

MONTHLY = "Monthly status report"

# (list name, created, [(title, created, due, completed, important)])
PROJECTS = [
    ("Q1-25 Pricing page refresh", "2025-01-20 09:10", [
        ("Collect the plan comparison tables from Sales", "2025-01-20 09:25", "2025-01-31 17:00", "2025-01-30 15:02", False),
        ("Agree the new tier names with Finance", "2025-01-22 13:40", "2025-02-14 17:00", "2025-02-13 10:11", True),
        ("Sign off the page copy", "2025-02-03 08:55", "2025-03-07 17:00", "2025-03-06 16:30", False),
        ("Check the calculator on mobile", "2025-02-18 11:05", None, "2025-03-12 09:45", False),
    ]),
    ("Q2-25 Partner API beta", "2025-04-08 14:30", [
        ("Shortlist the beta partners", "2025-04-08 14:50", "2025-04-18 17:00", "2025-04-17 12:20", True),
        ("Write the beta terms with Legal", "2025-04-10 10:15", "2025-05-02 17:00", "2025-05-05 09:00", False),
        ("Publish the sandbox keys guide", "2025-04-29 16:05", "2025-05-23 17:00", "2025-05-22 14:40", False),
        ("Gather feedback from the first three partners", "2025-05-27 09:35", "2025-07-11 17:00", "2025-07-10 11:15", False),
        ("Decide on general availability", "2025-06-16 13:20", "2025-07-25 17:00", None, True),
    ]),
    ("Q2-25 Analytics dashboard launch", "2025-05-19 08:45", [
        ("Freeze the list of launch metrics", "2025-05-19 09:05", "2025-05-30 17:00", "2025-05-29 17:10", False),
        ("Record the walkthrough video", "2025-05-26 15:30", "2025-06-13 17:00", "2025-06-12 10:05", False),
        ("Brief the account managers", "2025-06-04 11:50", "2025-06-20 17:00", "2025-06-20 13:30", False),
    ]),
    ("Q3-25 Notification preferences rollout", "2025-07-07 10:20", [
        ("Confirm the rollout waves with Engineering", "2025-07-07 10:40", "2025-07-18 17:00", "2025-07-16 09:25", True),
        ("Draft the release note", "2025-07-14 14:15", "2025-08-01 17:00", "2025-07-31 16:45", False),
        ("Check opt-out numbers after wave one", "2025-08-05 09:10", "2025-08-22 17:00", "2025-08-25 08:50", False),
        ("Plan the cleanup of the old settings page", "2025-09-02 13:00", "2025-10-24 17:00", None, False),
    ]),
    ("Q3-25 Admin portal discovery", "2025-08-25 15:40", [
        ("Line up eight admin interviews", "2025-08-25 16:00", "2025-09-05 17:00", "2025-09-04 11:35", False),
        ("Map the permission pain points", "2025-09-01 10:30", "2025-09-19 17:00", "2025-09-22 10:00", False),
        ("Write up the findings", "2025-09-23 09:45", "2025-10-17 17:00", None, True),
        ("Pick the two concepts to prototype", "2025-10-01 14:10", "2025-10-31 17:00", None, False),
        ("Share the interview recordings with Design", "2025-10-06 11:20", None, None, False),
    ]),
    ("Q4-25 Roadmap offsite prep", "2025-10-02 09:30", [
        ("Book the room and catering", "2025-10-02 09:50", "2025-10-10 17:00", "2025-10-09 15:15", False),
        ("Collect the theme proposals from the leads", "2025-10-03 13:25", "2025-10-22 17:00", None, False),
        ("Draft the agenda", "2025-10-08 10:40", "2025-10-28 17:00", None, True),
    ]),
]

STANDING = [
    ("Reading", "2025-01-06 08:30", [
        ("The Mom Test, chapters 4 to 6", "2025-03-11 19:20", None, "2025-04-02 20:05", False),
        ("Annual SaaS benchmarks report", "2025-06-24 12:10", None, None, False),
        ("Article on usage-based pricing that Jessica sent", "2025-09-15 08:40", None, None, False),
        ("Continuous Discovery Habits", "2025-10-07 18:30", None, None, False),
    ]),
]

INBOX_TASKS = [
    ("Renew the conference pass", "2025-08-12 09:00", "2025-08-29 17:00", "2025-08-27 10:10", False),
    ("Send feedback on Evelyn's PRD draft", "2025-09-17 14:20", "2025-09-24 17:00", "2025-09-23 16:00", False),
    ("Book the dentist", "2025-09-30 08:15", None, None, False),
    ("Submit September expenses", "2025-10-01 09:05", "2025-10-10 17:00", "2025-10-08 11:30", False),
    ("Reply to the customer advisory board invitation", "2025-10-09 16:45", "2025-10-16 17:00", None, True),
    ("Order a new laptop charger", "2025-10-13 10:00", None, None, False),
]

MAIL = """Hi Deborah,

thanks for agreeing to be the product owner on our side for the help center migration. As discussed, we move all support articles from the old knowledge base to the new help center, and the old site is switched off on Monday 15 December.

Here is who does what, so that nothing is lost:

Deborah
- Sign off the new article taxonomy (the category tree Stephanie proposed), by Friday 24 October.
- Put together the summary of our top ticket drivers, so that we know which articles have to be rewritten first. You wanted to bring it to your session "Gathering User Insights for Enhanced Support Features" at the end of this month. I am not on that invitation, so please take the date from your calendar: the summary is due on the day of the session.
- Draft the copy of the in-app banner that tells customers about the new help center, by Friday 14 November.

Stephanie
- Export all articles and attachments from the old knowledge base, by 21 October.

Lucas
- Rebuild the agent macros that link to help articles, by 7 November.

I will keep the plan itself and chase the vendor. Shout if a date does not work for you.

Best,
Matthew
"""


def add_tasks(w, list_name, tasks):
    for title, created, due, completed, important in tasks:
        w.todo.add_task(title, list=list_name, created=created, due=due, completed=completed, important=important)


def apply(w):
    # 1. The history: Deborah's to-do lists. The standing lists, then one list for each project of
    #    the year, in the order in which they were opened.
    w.todo.add_list("Tasks", created="2025-01-06 08:20", default=True)
    add_tasks(w, "Tasks", INBOX_TASKS)
    for name, created, tasks in STANDING:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)
    for name, created, tasks in PROJECTS:
        w.todo.add_list(name, created=created)
        w.todo.add_task(MONTHLY, list=name, created=created, recurrence="monthly")
        add_tasks(w, name, tasks)

    # 2. What the request needs: the kickoff mail of the Customer Service lead.
    request = w.mail.add_mail(
        "Help center migration: kickoff and owners", MAIL,
        sender="matthew.kelly@cultivacore.com", to=["deborah.hamilton@cultivacore.com"],
        cc=["s.wilson@cultivacore.com", "lucas.fernandez@cultivacore.com"],
        sent="2025-10-13 15:20")
    return {"request": request}
