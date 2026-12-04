"""World w03: Deborah Hamilton's own to-do lists.

The base data has no to-do data at all, so everything here is added. Three conventions, all
of scope `user`:
  task_reminder_before_due   every task with a due date has its reminder two calendar days
                             before the due day at 09:00
  recurring_task_colour      a task with a recurrence carries 'Orange category'; a one-off task
                             carries no category
  project_list_name_prefix   a list for one project is named '<quarter>-<yy> <project>'; her
                             standing lists have a plain name
"""
from datetime import datetime, timedelta


def apply(w):
    def task(lst, title, created, due=None, done=None, rec=None, **more):
        # task_reminder_before_due: any due date gets the reminder two days earlier at 09:00.
        # recurring_task_colour: any recurrence gets the one colour; nothing else gets a category.
        reminder = None
        if due:
            day = datetime.strptime(due[:10], "%Y-%m-%d") - timedelta(days=2)
            reminder = day.strftime("%Y-%m-%d") + " 09:00"
        return w.todo.add_task(title, list=lst, created=created, due=due, completed=done, reminder=reminder,
                               recurrence=rec, categories=["Orange category"] if rec else (), **more)

    # ---- the lists, in the order she opened them (list_todo_lists returns them by id) ----------
    # Standing lists (not covered by project_list_name_prefix): plain names.
    # Project lists (kind "project list", project_list_name_prefix): the quarter in which the
    # project started, then the project's name. The first tasks of each list are from that quarter.
    w.todo.add_list("Tasks", created="2024-11-04 08:30", default=True)
    w.todo.add_list("Reading", created="2024-11-18 17:40")
    w.todo.add_list("Q4-24 Annual roadmap planning", created="2024-11-25 09:10")
    w.todo.add_list("Errands", created="2025-01-06 12:15")
    w.todo.add_list("Q1-25 Pricing page redesign", created="2025-01-20 10:00")
    w.todo.add_list("Q2-25 Partner portal launch", created="2025-04-08 14:20")
    w.todo.add_list("Someday", created="2025-05-12 16:05")
    w.todo.add_list("Q2-25 Billing migration", created="2025-06-02 09:45")
    w.todo.add_list("Q3-25 Mobile onboarding revamp", created="2025-07-14 11:30")
    w.todo.add_list("Q3-25 Northwind rollout", created="2025-09-03 13:00")
    w.todo.add_list("Q4-25 Usage analytics beta", created="2025-10-02 10:20")

    # ---- Tasks, the default list ---------------------------------------------------------------
    # Recurring tasks (recurring_task_colour; with a due date also task_reminder_before_due). All open.
    L = "Tasks"
    task(L, "Submit monthly expense report", "2025-03-28 15:10", due="2025-10-31 17:00", rec="monthly")
    task(L, "Send weekly product update to leadership", "2025-06-06 09:20", due="2025-10-17 15:00", rec="weekly", important=True,
         body="Shipped, slipped, next. Keep it to one screen.")
    task(L, "Review support ticket trends", "2025-07-21 10:05", rec="weekly")
    task(L, "Clear the feature-request inbox", "2025-08-04 08:50", rec="weekdays")
    task(L, "Update roadmap board before staff meeting", "2025-09-01 13:30", due="2025-10-20 12:00", rec="weekly")
    task(L, "Plan tomorrow's top three", "2025-09-15 17:45", rec="daily")
    # One-off tasks with a due date (task_reminder_before_due); no category.
    task(L, "Reply to Legal about data-retention wording", "2025-09-18 11:00", due="2025-09-26 16:30", done="2025-09-25 14:12")
    task(L, "Draft Q4 OKR proposal", "2025-09-22 09:40", due="2025-10-03 17:00", done="2025-10-02 18:03", important=True,
         steps=[("Collect team inputs", True), ("Write draft", True), ("Review with Engineering lead", True)])
    task(L, "Send feedback on design-system RFC", "2025-10-01 14:25", due="2025-10-10 00:00", done="2025-10-09 10:31")
    task(L, "Prepare slides for product all-hands", "2025-10-07 10:15", due="2025-10-16 14:00", important=True)
    task(L, "Collect interview feedback for PM candidate", "2025-10-08 16:00", due="2025-10-14 17:00")
    task(L, "Book travel for customer summit", "2025-10-09 12:40", due="2025-10-22 18:00")
    task(L, "Write performance review self-assessment", "2025-10-13 09:05", due="2025-11-07 17:00")
    # One-off tasks without a due date: no reminder, no category.
    task(L, "Look into roadmap tool alternatives", "2025-09-11 15:20", important=True)
    task(L, "Thank the support team for the escalation notes", "2025-09-30 09:00", done="2025-10-01 08:47")
    task(L, "Ask Finance about tooling budget", "2025-10-06 11:35")

    # ---- standing lists --------------------------------------------------------------------------
    L = "Errands"
    task(L, "Pay credit card bill", "2025-01-06 12:20", due="2025-10-28 00:00", rec="monthly")
    task(L, "Water the office plants", "2025-02-03 08:40", rec="weekly")
    task(L, "Order groceries", "2025-03-10 19:15", due="2025-10-18 12:00", rec="weekly")
    task(L, "Renew passport", "2025-09-20 10:30", due="2025-11-14 17:00", important=True)
    task(L, "Return library books", "2025-09-27 09:10", done="2025-10-04 11:20")
    task(L, "Book dentist appointment", "2025-10-03 12:05", due="2025-10-15 15:00")
    task(L, "Pick up dry cleaning", "2025-10-10 18:30")
    L = "Reading"
    task(L, "Inspired, chapters 5 to 8", "2025-08-12 20:10")
    task(L, "Article on continuous discovery habits", "2025-09-05 07:55", done="2025-09-14 21:00")
    task(L, "State of Product report 2025", "2025-10-02 08:15", due="2025-10-24 17:00")
    task(L, "Pricing strategy teardown from the newsletter", "2025-10-08 07:40")
    L = "Someday"
    task(L, "Learn enough SQL to pull my own numbers", "2025-05-12 16:10")
    task(L, "Write a talk about beta programmes", "2025-07-02 13:25")
    task(L, "Visit the Lisbon office", "2025-08-28 10:00")

    # ---- finished project lists: one-off tasks with due dates, all done --------------------------
    # (task_reminder_before_due; no recurrence, no category)
    L = "Q4-24 Annual roadmap planning"
    task(L, "Gather 2025 themes from each team lead", "2024-11-25 09:30", due="2024-12-04 17:00", done="2024-12-04 15:20")
    task(L, "Size the top ten roadmap candidates", "2024-12-02 10:10", due="2024-12-11 12:00", done="2024-12-10 16:45")
    task(L, "Present draft roadmap to leadership", "2024-12-05 14:00", due="2024-12-16 15:00", done="2024-12-16 16:05", important=True)
    task(L, "Publish final 2025 roadmap", "2024-12-12 11:20", due="2024-12-19 00:00", done="2024-12-19 09:50")
    L = "Q1-25 Pricing page redesign"
    task(L, "Interview five customers about plan names", "2025-01-20 10:15", due="2025-02-05 17:00", done="2025-02-04 17:30")
    task(L, "Agree plan comparison table with Sales", "2025-01-29 09:00", due="2025-02-12 16:00", done="2025-02-12 11:15")
    task(L, "Review first design round", "2025-02-10 13:45", due="2025-02-20 12:00", done="2025-02-19 15:00")
    task(L, "Sign off copy with Legal", "2025-02-24 10:30", due="2025-03-07 17:00", done="2025-03-06 12:10", important=True)
    task(L, "Go-live check of the new pricing page", "2025-03-10 09:20", due="2025-03-18 14:30", done="2025-03-18 14:55")
    L = "Q2-25 Partner portal launch"
    task(L, "Write partner portal launch brief", "2025-04-08 14:30", due="2025-04-18 17:00", done="2025-04-17 16:20")
    task(L, "Pick three pilot partners", "2025-04-15 11:00", due="2025-04-28 12:00", done="2025-04-25 10:05")
    task(L, "Review partner onboarding guide", "2025-05-06 09:50", due="2025-05-16 15:30", done="2025-05-16 13:40")
    task(L, "Launch readiness review", "2025-05-20 10:00", due="2025-06-03 14:00", done="2025-06-03 15:10", important=True)
    task(L, "Collect pilot partner feedback", "2025-06-05 16:15", due="2025-06-20 00:00", done="2025-06-19 17:25")
    L = "Q2-25 Billing migration"
    task(L, "Map old invoice fields to the new billing system", "2025-06-02 10:00", due="2025-06-13 17:00", done="2025-06-12 18:00")
    task(L, "Agree cut-over date with Finance", "2025-06-10 15:30", due="2025-06-24 12:00", done="2025-06-23 09:35", important=True)
    task(L, "Review dry-run results", "2025-07-08 09:10", due="2025-07-18 16:00", done="2025-07-18 16:40")
    task(L, "Write customer notice about new invoices", "2025-07-22 11:45", due="2025-08-01 17:00", done="2025-07-31 14:00")
    task(L, "Confirm legacy billing is switched off", "2025-08-19 10:20", due="2025-09-02 15:00", done="2025-09-02 11:30")
    task(L, "Write migration retrospective", "2025-09-04 13:15", due="2025-10-24 17:00")

    # ---- running project lists: recurring tasks and one-off tasks side by side --------------------
    L = "Q3-25 Mobile onboarding revamp"
    task(L, "Check onboarding funnel dashboard", "2025-07-16 09:00", rec="weekly")
    task(L, "Send onboarding experiment readout", "2025-08-07 10:30", due="2025-10-16 16:00", rec="weekly", important=True)
    task(L, "Review app-store ratings", "2025-08-01 14:10", due="2025-11-03 12:00", rec="monthly")
    task(L, "Write problem statement for mobile onboarding", "2025-07-14 11:40", due="2025-07-23 17:00", done="2025-07-22 17:10")
    task(L, "Run five usability sessions on the sign-up flow", "2025-07-28 09:30", due="2025-08-15 15:00", done="2025-08-14 16:30")
    task(L, "Decide on the shortened sign-up form", "2025-08-25 13:00", due="2025-09-05 12:00", done="2025-09-05 10:20", important=True)
    task(L, "Review welcome-screen copy", "2025-09-24 10:45", due="2025-10-09 17:00", done="2025-10-08 15:15")
    task(L, "Plan rollout of the new onboarding to 50 percent", "2025-10-06 14:20", due="2025-10-23 14:00")
    task(L, "Ask Design about tablet layouts", "2025-10-09 16:50")
    L = "Q3-25 Northwind rollout"
    task(L, "Send Northwind status mail", "2025-09-05 09:15", due="2025-10-17 12:00", rec="weekly")
    task(L, "Sync with Northwind success manager", "2025-09-08 11:00", rec="weekly")
    task(L, "Check rollout error log", "2025-09-22 08:45", rec="weekdays", important=True)
    task(L, "Review Northwind usage numbers", "2025-09-30 15:00", due="2025-10-30 17:00", rec="monthly")
    task(L, "Kick-off call with Northwind", "2025-09-03 13:10", due="2025-09-10 15:00", done="2025-09-10 16:00")
    task(L, "Agree rollout phases with Northwind IT", "2025-09-11 10:20", due="2025-09-19 17:00", done="2025-09-18 12:45", important=True)
    task(L, "Train Northwind admins", "2025-09-23 09:30", due="2025-10-07 14:00", done="2025-10-07 15:30")
    task(L, "Phase 2: switch on the reporting module", "2025-10-03 11:15", due="2025-10-21 12:00")
    task(L, "Send Northwind the adoption survey", "2025-10-10 14:40", due="2025-10-27 00:00")
    task(L, "Note down Northwind's feature wishes", "2025-10-08 17:05")
    L = "Q4-25 Usage analytics beta"
    task(L, "Review beta sign-up list", "2025-10-03 09:00", rec="weekdays")
    task(L, "Post beta feedback digest", "2025-10-06 10:10", due="2025-10-20 17:00", rec="weekly")
    task(L, "Update beta metrics sheet", "2025-10-07 15:25", due="2025-10-22 00:00", rec="weekly", important=True)
    task(L, "Write beta invitation mail", "2025-10-02 10:30", due="2025-10-08 17:00", done="2025-10-08 11:40")
    task(L, "Pick the first 20 beta accounts", "2025-10-02 10:35", due="2025-10-10 12:00", done="2025-10-09 16:20", important=True)
    task(L, "Set up beta feedback form", "2025-10-08 13:50", due="2025-10-15 16:00")
    task(L, "Define beta exit criteria", "2025-10-09 09:45", due="2025-10-29 15:00")
    task(L, "Mid-beta review with Engineering", "2025-10-13 11:20", due="2025-11-05 14:30")
    task(L, "Think about a name for the dashboard", "2025-10-13 16:30")
