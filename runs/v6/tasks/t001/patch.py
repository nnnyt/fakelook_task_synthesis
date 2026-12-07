"""t001: Deborah's to-do lists (the base data has none), and Lucas Wilson's mail that asks for a monthly set of numbers."""

LUCAS = "lucas.wilson@cultivacore.com"

# (list, title, created, due, completed, important, recurrence, body)
# Every task with a due time gets its reminder below; every task with a recurrence gets its category below.
TASKS = [
    ("Tasks", "Review Q3 feature adoption dashboard", "2025-08-18 08:40", "2025-08-22 16:00", "2025-08-22 14:10", False, None, None),
    ("Tasks", "Send weekly status note to Richard Wilson", "2025-08-19 09:15", "2025-10-17 15:00", None, False, "weekly",
     "Three bullets: shipped, slipped, next."),
    ("Home", "Water the plants", "2025-08-23 10:05", None, None, False, "weekly", None),
    ("Tasks", "Book flights for the customer summit", "2025-08-27 11:30", "2025-09-08 17:00", "2025-09-05 10:20", False, None, None),
    ("Tasks", "Clear the inbox down to zero", "2025-09-01 08:05", None, None, False, "weekdays", None),
    ("Hiring", "Screen Associate PM applications", "2025-09-02 13:20", "2025-10-16 16:00", None, False, "weekly",
     "New applications land in the shared hiring folder on Wednesdays."),
    ("Tasks", "Give feedback on the pricing page copy", "2025-09-04 15:45", None, None, True, None, None),
    ("Home", "Pay the electricity bill", "2025-09-06 18:30", "2025-10-24 18:00", None, False, "monthly", None),
    ("Tasks", "Submit expense report", "2025-09-09 09:50", "2025-10-31 17:00", None, False, "monthly", None),
    ("Hiring", "Thank the panel for the September interviews", "2025-09-12 16:10", None, "2025-09-15 09:30", False, None, None),
    ("Tasks", "Collect launch checklist sign-offs", "2025-09-15 10:25", "2025-09-29 13:30", "2025-09-29 11:45", True, None,
     "Engineering, Support and Marketing each sign their part."),
    ("Tasks", "Read competitor release notes", "2025-09-16 14:00", None, None, False, "weekly", None),
    ("Hiring", "Sync with the recruiter on the pipeline", "2025-09-18 11:15", "2025-11-03 15:00", None, True, "monthly", None),
    ("Tasks", "Reply to Emily on the notification specs", "2025-09-22 09:35", None, "2025-09-23 16:40", False, None, None),
    ("Home", "Order a birthday present for Mum", "2025-09-25 19:20", None, None, False, None, None),
    ("Tasks", "Check the support escalations queue", "2025-09-29 08:20", None, None, True, "daily", None),
    ("Hiring", "Send the offer paperwork to HR", "2025-10-01 12:40", None, None, True, None, None),
    ("Tasks", "Renew the design tool licence", "2025-10-02 10:10", "2025-10-28 14:00", None, False, None, None),
    ("Home", "Dentist check-up", "2025-10-03 17:55", "2025-11-14 15:30", None, False, None, None),
    ("Hiring", "Write the scorecard for the final interview round", "2025-10-06 14:30", "2025-10-22 13:00", None, False, None,
     "One page; the criteria are in the role brief."),
    ("Tasks", "Prepare notes for the Q4 roadmap planning", "2025-10-08 09:05", "2025-10-20 12:00", None, True, None, None),
    ("Tasks", "Update backlog priorities before grooming", "2025-10-09 15:15", "2025-11-06 11:00", None, False, None, None),
    ("Tasks", "Ask Gabriel for the interview recordings", "2025-10-10 11:50", None, None, False, None, None),
]


def apply(w):
    # 1. The history: Deborah's three to-do lists with what she put on them since August.
    w.todo.add_list("Tasks", created="2025-08-18 08:30", default=True)
    w.todo.add_list("Home", created="2025-08-23 10:00")
    hiring = w.todo.add_list("Hiring", created="2025-09-02 13:10")
    for lst, title, created, due, completed, important, recurrence, body in TASKS:
        reminder = w.shift(due, days=-2)[:10] + " 09:00" if due else None
        w.todo.add_task(title, list=lst, created=created, due=due, completed=completed, important=important,
                        body=body, reminder=reminder, recurrence=recurrence,
                        categories=("Green category",) if recurrence else ())

    # 2. What the request needs: the mail from Lucas Wilson. The day comes from the calendar.
    w.one("select id from calendar_events where title = 'Q4 2025 API Service Quarterly Strategy Alignment' "
          "and startDateTime like '2025-11-05%'")
    request = w.mail.add_mail(
        "API adoption numbers, monthly from now on",
        "Hi Deborah,\n\n"
        "I would like to have the API adoption numbers from you every month from now on: active keys, call volume "
        "and the five biggest integrations. One page is enough.\n\n"
        "The first set is due on the day of our Q4 2025 API Service Quarterly Strategy Alignment session in the "
        "first week of November, so that I can take it in with me. After that once a month.\n\n"
        "Thanks,\nLucas",
        sender=LUCAS, to=[w.me["email"]], sent="2025-10-13 15:20")
    licence = w.one("select id from todo_tasks where title = 'Renew the design tool licence'")["id"]
    return {"request": request, "hiring": hiring, "licence": licence}
