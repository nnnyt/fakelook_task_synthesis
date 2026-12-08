"""The world of t016: Deborah's two to-do lists since the summer, with her weekly and monthly routines."""
from datetime import datetime, timedelta

T = "%Y-%m-%d %H:%M:%S"


def one_period_later(day, recurrence):
    """The date one week or one calendar month after `day` ('2025-09-09')."""
    d = datetime.strptime(day, "%Y-%m-%d")
    if recurrence == "weekly":
        return (d + timedelta(days=7)).strftime("%Y-%m-%d")
    year, month = (d.year, d.month + 1) if d.month < 12 else (d.year + 1, 1)
    return f"{year:04d}-{month:02d}-{d.day:02d}"


def apply(w):
    # ---- 1. The history: her lists, the one-off tasks and the routines ---------------------
    w.todo.add_list("Tasks", default=True, created="2025-05-05 08:10")
    metrics = w.todo.add_list("Product metrics", created="2025-06-16 09:45")

    def routine(title, list, recurrence, created, due, due_time, done):
        """One routine: for every time in `done` a completed task, then the open one. Each task after the
        first was written when the one before it was ticked off."""
        ids = []
        for i, completed in enumerate(done + [None]):
            ids.append(w.todo.add_task(title, list=list, created=created, due=f"{due} {due_time}",
                                       completed=completed, recurrence=recurrence))
            if completed:
                created = (datetime.strptime(completed, T) + timedelta(seconds=25 + 9 * (i % 4))).strftime(T)
                due = one_period_later(completed[:10], recurrence)
        return ids

    walkthrough = routine("Activation check: Guided Walkthrough", "Product metrics", "weekly",
                          "2025-08-25 09:12:00", "2025-09-01", "12:00",
                          ["2025-09-01 11:20:10", "2025-09-09 09:41:35", "2025-09-16 15:02:50",
                           "2025-09-22 16:30:05", "2025-10-01 10:14:40", "2025-10-08 11:47:15"])
    insights = routine("Activation check: Customer Insights Dashboard", "Product metrics", "weekly",
                       "2025-08-26 14:30:00", "2025-09-02", "12:00",
                       ["2025-09-02 10:05:30", "2025-09-10 13:22:10", "2025-09-17 09:15:45",
                        "2025-09-23 17:10:20", "2025-09-30 11:36:00", "2025-10-09 08:52:25"])
    routine("Activation check: SmartBudget", "Product metrics", "weekly",
            "2025-08-21 10:40:00", "2025-08-28", "15:00",
            ["2025-08-28 14:12:40", "2025-09-05 09:30:15", "2025-09-11 16:45:00", "2025-09-18 13:05:55",
             "2025-09-26 10:20:30", "2025-10-03 15:38:10", "2025-10-10 11:02:45"])
    routine("Churn summary for the product review", "Product metrics", "monthly",
            "2025-06-16 09:50:00", "2025-06-30", "17:00",
            ["2025-06-30 16:20:00", "2025-07-30 11:45:30", "2025-09-01 09:10:15", "2025-10-01 14:25:50"])
    routine("Update the roadmap board", "Tasks", "weekly",
            "2025-08-29 16:05:00", "2025-09-05", "16:00",
            ["2025-09-05 15:40:20", "2025-09-12 14:18:00", "2025-09-18 17:05:35",
             "2025-09-25 15:50:10", "2025-10-03 09:25:45", "2025-10-10 16:12:30"])
    routine("Submit expense report", "Tasks", "monthly",
            "2025-06-05 08:30:00", "2025-07-03", "18:00",
            ["2025-07-03 17:20:45", "2025-08-04 09:05:10", "2025-09-03 12:40:30", "2025-10-06 10:15:00"])

    # One-off tasks. (title, created, due, completed, important, body)
    metrics_tasks = [
        ("Ask Finance for the Q3 churn baseline",            "2025-07-08 10:15", "2025-07-11 17:00", "2025-07-10 15:30", False, None),
        ("Fix the funnel definition for SmartBudget",        "2025-08-19 11:05", "2025-08-22 12:00", "2025-08-25 09:40", True,  "Trial accounts are counted twice."),
        ("Share the Q3 activation deck with Michelle",       "2025-09-29 14:20", "2025-10-02 15:00", "2025-10-02 13:10", False, None),
        ("Add RevUp to the activation dashboard",            "2025-10-07 09:35", "2025-10-24 17:00", None,               False, None),
        ("Agree on the retention cohort definition with Andrew", "2025-10-09 16:00", None,           None,               False, "He wants weekly cohorts, Finance reports monthly."),
    ]
    tasks = [
        ("Book travel for the customer summit",              "2025-07-14 09:20", "2025-07-18 18:00", "2025-07-16 10:45", False, None),
        ("Review the pricing page copy",                     "2025-07-29 13:40", "2025-08-01 12:00", "2025-08-01 11:15", False, None),
        ("Send Q3 OKR draft to Lucas",                       "2025-08-06 08:50", "2025-08-08 17:00", "2025-08-08 16:30", True,  None),
        ("Prepare questions for the user interviews",        "2025-08-20 15:10", "2025-08-27 15:00", "2025-08-26 17:20", False, None),
        ("Renew the survey tool licence",                    "2025-09-08 10:00", "2025-09-15 12:00", "2025-09-12 09:05", False, "Contract number is in the Finance folder."),
        ("Write release notes for the notification update",  "2025-09-16 11:30", "2025-09-19 17:00", "2025-09-19 15:55", False, None),
        ("Answer Mark on the acceptance criteria",           "2025-09-24 14:45", None,               "2025-09-25 10:30", False, None),
        ("Draft the launch FAQ for SmartBudget",             "2025-10-01 09:15", "2025-10-07 17:00", "2025-10-07 14:40", True,  None),
        ("Collect feedback on the product vision deck",      "2025-10-06 13:25", "2025-10-17 12:00", None,               False, None),
        ("Prepare the audit documents Jackson asked for",    "2025-10-13 12:40", "2025-10-20 17:00", None,               True,  None),
        ("Read the competitive analysis from Andrew",        "2025-10-13 09:50", None,               None,               False, None),
    ]
    for rows, name in ((metrics_tasks, "Product metrics"), (tasks, "Tasks")):
        for title, created, due, completed, important, body in rows:
            w.todo.add_task(title, list=name, created=created, due=due, completed=completed,
                            important=important, body=body)

    # ---- 2. What the request needs --------------------------------------------------------
    # Nothing new: the request points to Isaac Watson's mail of 13 October in the base data
    # ('Escalation Needed: Product Feature Metrics Review', about the Guided Walkthrough), and the
    # task to tick off is the open one of the first routine above.
    return {"metrics": metrics, "task": walkthrough[-1], "neighbour": insights[-1]}
