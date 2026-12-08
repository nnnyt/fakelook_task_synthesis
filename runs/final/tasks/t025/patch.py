"""The world of t025: Deborah's three to-do lists since August, with the checklists of her meeting preparations and launches."""


def apply(w):
    # ---- 1. The history: her lists, the tasks with their steps, and plain tasks --------------
    w.todo.add_list("Tasks", default=True, created="2025-06-02 08:15")
    prep = w.todo.add_list("Meeting prep", created="2025-08-18 09:30")
    w.todo.add_list("Launches", created="2025-08-11 14:05")

    def task(title, list, created, steps=(), due=None, completed=None, important=False, body=None):
        return w.todo.add_task(title, list=list, created=created, due=due, completed=completed,
                               important=important, body=body, steps=steps)

    # Meeting prep: one task for each meeting she prepares, named after the meeting.
    task("Prep: Launch Planning for Upcoming Recommendation Engine Update", "Meeting prep", "2025-08-19 10:05",
         completed="2025-08-22 15:10",
         steps=[("1) Pull the beta usage figures", True),
                ("2) Draft the milestone slide", True)])
    task("Prep: Q3 2025 Product Roadmap and Resource Allocation", "Meeting prep", "2025-09-01 08:40",
         due="2025-09-05 12:00", completed="2025-09-05 11:20", important=True,
         steps=[("1) Headcount table from Finance", True),
                ("2) Rank the roadmap themes with Ethan", True),
                ("3) One slide per theme", True),
                ("4) Send the deck to the leads the evening before", True),
                ("5) Book the large room", True)])
    task("Prep: Final Go-to-Market Review for Launching File Management Features", "Meeting prep", "2025-09-10 13:25",
         completed="2025-09-15 12:30",
         steps=[("1) Check the launch date against the sprint plan", True),
                ("2) Ask Sales for the target account list", True),
                ("3) Review the support macros", True)])
    task("Prep: Quarterly Planning Session to Define OKRs", "Meeting prep", "2025-09-17 16:10",
         due="2025-09-23 09:00", completed="2025-09-22 18:05")
    task("Prep: Final Review Before Messaging Platform Launch", "Meeting prep", "2025-09-22 09:50",
         completed="2025-09-26 14:45",
         steps=[("1) Go through the open bugs with the QA lead", True),
                ("2) Rollback plan, one page", True),
                ("3) Collect the sign-offs", True),
                ("4) Bring the status board up to date", True)])
    task("Prep: Executive Update: Key Metrics and Roadmap Review", "Meeting prep", "2025-09-25 11:15",
         due="2025-09-29 16:00", completed="2025-09-29 15:30")
    task("Prep: Finalize Launch Strategy for Admin Portal Features", "Meeting prep", "2025-09-29 10:35",
         completed="2025-10-02 09:55",
         steps=[("1) Read the usability findings", True),
                ("2) List the features that can slip", True)])
    planning = task("Prep: Comprehensive Launch Planning for New Product Features", "Meeting prep", "2025-10-07 15:20",
                    due="2025-10-15 13:00",
         steps=[("1) Ask every team lead for their launch dependencies", True),
                ("2) Merge the dependencies into one timeline", True),
                ("3) Mark the risks that need a decision", False),
                ("4) Agenda to all twelve attendees", False),
                ("5) Decide who takes the minutes", False),
                ("6) Test the screen sharing in the room", False)])
    other_review = task("Prep: Final Go-to-Market Review for Upcoming Launch", "Meeting prep", "2025-10-08 09:10",
                        steps=[("1) Look through the marketing collateral from Matthew", True),
                               ("2) Channel plan: who owns which channel", False),
                               ("3) Readiness metrics from Mark", False)])
    target = task("Prep: Final Go-to-Market Review Before Product Launch", "Meeting prep", "2025-10-08 09:14",
                  steps=[("1) Read Aria's launch messaging draft", True),
                         ("2) Update the readiness checklist", True),
                         ("3) Collect the open questions from Dorothy", False),
                         ("4) Print the acquisition metrics one-pager", False)])
    task("Prep: Sprint Planning: Defining Goals and Deliverables", "Meeting prep", "2025-10-13 11:45",
         due="2025-10-22 10:00")

    # Launches: longer pieces of work.
    task("Recommendation engine: launch checklist", "Launches", "2025-08-12 09:20", important=True,
         steps=[("1) Freeze the feature scope", True),
                ("2) Pricing page copy", True),
                ("3) Train the support team", False),
                ("4) Release notes", False),
                ("5) Go/no-go call", False)])
    task("File management update: post-launch follow-up", "Launches", "2025-09-16 14:30",
         completed="2025-09-30 10:10",
         steps=[("1) Collect the first week's tickets", True),
                ("2) Compare adoption with the forecast", True),
                ("3) Write the summary for the executive update", True)])
    task("Admin portal: pick the beta customers", "Launches", "2025-10-03 13:05", due="2025-10-24 17:00",
         body="Karen wants at most eight accounts in the first wave.")
    task("Notification service: rollout plan", "Launches", "2025-10-09 10:40", due="2025-10-31 17:00",
         steps=[("1) Agree on the rollout waves with Engineering", False),
                ("2) Draft the customer notice", False)])

    # Tasks: everyday items.
    task("Renew the analytics tool licence", "Tasks", "2025-08-27 08:55", due="2025-09-01 12:00",
         completed="2025-08-29 16:20")
    task("Onboarding plan for the new associate PM", "Tasks", "2025-09-03 09:35", completed="2025-09-19 17:00",
         steps=[("1) Order the laptop and accounts", True),
                ("2) Schedule the intro meetings", True),
                ("3) Write the 30-day goals", True),
                ("4) Pick a buddy from the team", True)])
    task("Answer Thomas on the partner proposal", "Tasks", "2025-09-18 15:45", completed="2025-09-19 09:30")
    task("Expense report for September", "Tasks", "2025-10-01 08:20", due="2025-10-06 18:00",
         completed="2025-10-06 11:40",
         steps=[("1) Scan the receipts", True),
                ("2) Fill in the form", True),
                ("3) Send it to Finance", True)])
    task("Read the competitive analysis before the next session", "Tasks", "2025-10-09 17:10")
    task("Customer summit: travel", "Tasks", "2025-10-10 12:25", due="2025-10-17 17:00",
         steps=[("1) Flights", True),
                ("2) Hotel near the venue", False),
                ("3) Tell Gabriel which days he covers", False)])
    task("Give feedback on Ethan's discovery plan", "Tasks", "2025-10-13 09:05", due="2025-10-16 12:00")

    # ---- 2. What the request needs ------------------------------------------------------------
    # Lisa White (Marketing) is in the review of 21 October and not in the one of 20 October.
    mail = w.mail.add_mail(
        "Before the go-to-market review on the 21st",
        "Hi Deborah,\n\n"
        "I went through our part for the go-to-market review on the 21st, and there are two things I still "
        "need from your side before we meet. Could you send me the final pricing tiers, so that I can put them "
        "on the launch page? And please confirm with Karen that the recommendation widget is running in the "
        "demo environment, because I would like to show the sign-up flow live.\n\n"
        "The campaign calendar and the press draft are with me, I will bring both.\n\n"
        "Thanks,\nLisa",
        "lisa.white@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-10 14:20")
    return {"request": mail, "prep": prep, "task": target, "other_review": other_review, "planning": planning,
            "old_step": w.one("select id from todo_task_steps where taskId = ? and displayOrder = 2", target)["id"]}
