"""The world of t006: Deborah's to-do lists (the base data has none), and Olivia Anderson's mail about campus hiring."""
from datetime import datetime, timedelta

ORANGE = ("Orange category",)


def _early(due):
    d = datetime.strptime(due, "%Y-%m-%d %H:%M") - timedelta(days=2)
    return d.strftime("%Y-%m-%d") + " 09:00"


# (list, created). The first three are her standing lists; the other four each hold one project.
LISTS = [
    ("Tasks", "2025-06-02 08:10"),
    ("Errands", "2025-06-02 08:12"),
    ("Reading", "2025-06-16 17:40"),
    ("Admin Portal Launch", "2025-08-04 09:15"),
    ("Recommendation Engine Release", "2025-08-19 14:30"),
    ("Notification Service Rollout", "2025-09-08 10:05"),
    ("Pricing Page Redesign", "2025-09-24 16:20"),
]

# (list, title, created, due, completed, important, recurrence, body)
TASKS = [
    # Tasks
    ("Tasks", "Submit expense claims", "2025-06-02 08:20", "2025-10-31 15:00", None, False, "monthly", None),
    ("Tasks", "Clear the support escalations queue", "2025-06-03 09:00", None, None, False, "weekdays", None),
    ("Tasks", "Update the roadmap slide for the leadership sync", "2025-08-11 11:25", "2025-10-17 16:00", None, True, "weekly", None),
    ("Tasks", "Send Q3 customer interview notes to Gavin", "2025-09-22 10:40", "2025-09-26 17:00", "2025-09-25 15:12", False, None, None),
    ("Tasks", "Book travel for the partner summit", "2025-09-29 13:05", "2025-10-06 14:00", "2025-10-03 11:48", False, None, "Flights and two nights; summit is 20-21 November."),
    ("Tasks", "Renew the analytics tool licence", "2025-10-01 09:30", "2025-10-20 17:00", None, True, None, None),
    ("Tasks", "Draft the Q4 objectives for the team", "2025-10-06 08:50", "2025-10-16 15:30", None, True, None, None),
    ("Tasks", "Ask Finance about the research budget line", "2025-10-07 16:10", None, None, False, None, None),
    ("Tasks", "Collect feedback on the onboarding checklist", "2025-10-09 10:15", "2025-10-28 12:00", None, False, None, None),
    ("Tasks", "Tidy up the shared product drive", "2025-10-10 14:45", None, None, False, None, None),
    # Errands
    ("Errands", "Water the plants by the window", "2025-06-02 08:14", None, None, False, "weekly", None),
    ("Errands", "Pick up the new badge from reception", "2025-09-30 12:20", "2025-10-03 13:00", "2025-10-02 12:31", False, None, None),
    ("Errands", "Return the loan monitor to IT", "2025-10-08 09:05", "2025-10-22 16:00", None, False, None, None),
    ("Errands", "Order a second laptop charger", "2025-10-10 11:30", None, None, False, None, None),
    # Reading
    ("Reading", "Skim the industry newsletter", "2025-06-16 17:45", None, None, False, "daily", None),
    ("Reading", "Continuous Discovery Habits, chapters 5-8", "2025-09-15 18:00", "2025-10-27 18:00", None, False, None, None),
    ("Reading", "Competitor pricing teardown from Marketing", "2025-10-02 15:20", None, None, True, None, None),
    ("Reading", "Analyst report on self-serve admin tools", "2025-10-09 17:10", "2025-10-21 17:30", None, False, None, None),
    # Admin Portal Launch
    ("Admin Portal Launch", "Monthly status report", "2025-08-04 09:15", None, None, False, "monthly", None),
    ("Admin Portal Launch", "Agree the launch scope with Engineering", "2025-08-04 09:40", "2025-08-15 16:00", "2025-08-14 17:02", True, None, None),
    ("Admin Portal Launch", "Write the release notes", "2025-08-25 10:10", "2025-09-12 15:00", "2025-09-11 16:20", False, None, None),
    ("Admin Portal Launch", "Post open bug counts to the launch channel", "2025-09-01 09:00", None, None, False, "weekdays", None),
    ("Admin Portal Launch", "Sign off the permissions matrix", "2025-09-18 14:35", "2025-10-15 17:00", None, True, None, "Matrix is in the launch folder; Security has commented."),
    ("Admin Portal Launch", "Usability test round two", "2025-10-01 11:00", "2025-10-24 14:00", None, False, None, None),
    ("Admin Portal Launch", "Brief Customer Service on the new roles", "2025-10-07 13:15", "2025-11-03 15:00", None, False, None, None),
    ("Admin Portal Launch", "Decide on the beta customer list", "2025-10-09 09:20", None, None, False, None, None),
    # Recommendation Engine Release
    ("Recommendation Engine Release", "Monthly status report", "2025-08-19 14:30", None, None, False, "monthly", None),
    ("Recommendation Engine Release", "Define the success metrics", "2025-08-19 15:00", "2025-08-29 12:00", "2025-08-28 10:44", False, None, None),
    ("Recommendation Engine Release", "Go-to-market one-pager", "2025-09-09 10:30", "2025-10-21 13:00", None, True, None, None),
    ("Recommendation Engine Release", "Check the A/B test dashboard", "2025-09-10 09:10", "2025-10-17 12:00", None, False, "weekly", None),
    ("Recommendation Engine Release", "Legal check of the data usage wording", "2025-09-26 16:00", "2025-10-13 17:00", "2025-10-10 15:30", False, None, None),
    ("Recommendation Engine Release", "Pick the pilot accounts with Sales", "2025-10-06 11:45", "2025-10-30 16:30", None, False, None, None),
    ("Recommendation Engine Release", "Collect open questions from the data team", "2025-10-08 14:00", None, None, False, None, None),
    # Notification Service Rollout
    ("Notification Service Rollout", "Monthly status report", "2025-09-08 10:05", None, None, False, "monthly", None),
    ("Notification Service Rollout", "Map the notification types per plan", "2025-09-08 10:30", "2025-09-19 14:00", "2025-09-19 09:50", False, None, None),
    ("Notification Service Rollout", "Rollout plan to Operations", "2025-09-16 13:20", "2025-10-08 15:00", "2025-10-07 14:05", True, None, None),
    ("Notification Service Rollout", "Send the rollout numbers to Operations", "2025-09-22 09:00", None, None, True, "weekly", None),
    ("Notification Service Rollout", "Write the opt-out help article", "2025-10-02 10:00", "2025-10-23 17:00", None, False, None, None),
    ("Notification Service Rollout", "Showcase demo script", "2025-10-10 15:10", "2025-11-06 12:00", None, False, None, None),
    ("Notification Service Rollout", "Ask Engineering about the retry limits", "2025-10-13 09:35", None, None, False, None, None),
    # Pricing Page Redesign
    ("Pricing Page Redesign", "Monthly status report", "2025-09-24 16:20", None, None, False, "monthly", None),
    ("Pricing Page Redesign", "Collect the current conversion numbers", "2025-09-24 16:45", "2025-10-02 13:00", "2025-10-01 16:15", False, None, None),
    ("Pricing Page Redesign", "First wireframes with Design", "2025-09-30 11:20", "2025-10-16 14:00", None, False, None, None),
    ("Pricing Page Redesign", "Plan comparison table copy", "2025-10-06 15:30", "2025-10-29 16:00", None, True, None, None),
    ("Pricing Page Redesign", "Share the test results with Marketing", "2025-10-08 10:00", "2025-10-20 15:00", None, False, "weekly", None),
    ("Pricing Page Redesign", "Check the legal footnotes", "2025-10-13 14:10", None, None, False, None, None),
]


def apply(w):
    # 1. The history: her to-do lists and what is on them.
    for name, created in LISTS:
        if name == "Tasks":
            w.todo.add_list(name, created=created, default=True)
        else:
            w.todo.add_list(name, created=created)
    for lst, title, created, due, completed, important, recurrence, body in TASKS:
        w.todo.add_task(
            title, list=lst, created=created, due=due, completed=completed, important=important, body=body,
            reminder=_early(due) if due else None,
            recurrence=recurrence, categories=ORANGE if recurrence else (),
            lastModifiedDateTime=w.iso(completed or created),
        )

    # 2. What the request needs: Olivia's mail with what HR wants from Deborah.
    mail = w.mail.add_mail(
        subject="Campus hiring 2026 - what we need from Product",
        body=(
            "Hi Deborah,\n\n"
            "thanks for taking on the Product side of this year's campus hiring. Here is everything we need from you, "
            "so you can plan it:\n\n"
            "1. The final job description for the Associate Product Manager role, by Wednesday 22 October.\n"
            "2. The interview panel confirmed, names to Caleb, by Friday 31 October.\n"
            "3. The headcount business case. It has to be ready on the day of your Q4 2025 API Service Quarterly "
            "Strategy Alignment in the first week of November, because Mark wants to take it from there to Finance. "
            "I don't have the exact day, it is in your calendar.\n"
            "4. And from now until the offers are out, once a week: send Caleb the candidate pipeline numbers. "
            "No fixed day for that one.\n\n"
            "Shout if any of the dates is a problem.\n\n"
            "Olivia"
        ),
        sender="olivia.anderson@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 15:20",
    )
    return {"request": mail}
