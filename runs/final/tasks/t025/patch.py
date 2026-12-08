"""t025: Aria Cooper asks Deborah to add items to her prep task for the Q4 roadmap planning
session of Monday 20 October (base event 635): one per other invitee, and one for the projector."""


def apply(w):
    t = w.todo

    # 1. The history: Deborah's to-do lists, with tasks that have steps on several lists,
    #    open and completed, checked and unchecked steps. Every step of hers carries its place
    #    among the steps of its task in front of the text.
    t.add_list("Product planning", created="2025-08-04 08:10")
    t.add_list("Customer research", created="2025-08-11 13:40")
    t.add_list("Personal", created="2025-08-18 19:05")

    def task(title, lst, created, steps, **kw):
        tid = t.add_task(title, list=lst, created=created, **kw)
        for i, s in enumerate(steps):
            name, checked = s if isinstance(s, tuple) else (s, False)
            t.add_step(tid, f"{i + 1}) {name}", checked=checked, created=created)
        return tid

    # Default list 'Tasks'
    task("Renew conference badge for ProductCon", "Tasks", "2025-08-06 09:20",
         [("Find last year's registration mail", True), ("Ask Finance for the card", True),
          ("Submit the renewal form", True)],
         completed="2025-08-12 15:00")
    task("Expense report for the Denver trip", "Tasks", "2025-09-24 17:45",
         [("Scan the hotel and taxi receipts", True), ("Fill in the expense template", False)],
         due="2025-10-17 17:00")
    t.add_task("Reply to the analyst survey", list="Tasks", created="2025-10-06 08:30",
               due="2025-10-16 12:00")

    # Product planning
    task("Write the admin portal release notes", "Product planning", "2025-08-19 10:00",
         [("Collect the merged changes from Engineering", True), ("Group them by area", True),
          ("Draft the customer-facing wording", True), ("Get legal sign-off", True)],
         completed="2025-09-02 16:30")
    task("Clean up the recommendation engine backlog", "Product planning", "2025-09-15 14:10",
         [("Close tickets older than two quarters", True), ("Merge the duplicate requests", False),
          ("Tag the items for the Q4 review", False), ("Share the trimmed list with Michelle", False),
          ("Archive the old epic", False)],
         important=True)
    prep = task("Prep for the Q4 roadmap planning session", "Product planning", "2025-10-08 11:25",
                [("Draft the agenda", True), ("Pull adoption figures for the recommendation engine", False),
                 ("Send the agenda to the invitees", False)],
                due="2025-10-20 09:00")
    t.add_task("Decide on the pricing page experiment", list="Product planning",
               created="2025-10-09 15:00", important=True)
    task("Sprint planning follow-ups", "Product planning", "2025-10-10 16:40",
         [("Move the export feature to the next sprint", True), ("Update the capacity sheet", False)])

    # Customer research
    task("Interview guide for the admin portal study", "Customer research", "2025-08-27 09:50",
         [("List the open questions from support", True), ("Write the warm-up questions", True),
          ("Review the guide with Logan", True)],
         completed="2025-09-05 11:10")
    task("Recruit participants for the mobile app interviews", "Customer research", "2025-09-29 13:15",
         [("Pull the list of active accounts from the CRM", True), ("Draft the invitation", True),
          ("Send the invitations", False), ("Book the interview slots", False),
          ("Prepare the consent forms", False), ("Order the gift cards", False)],
         due="2025-10-22 17:00")
    task("Summarise the usability feedback", "Customer research", "2025-10-02 10:30",
         [("Transcribe the session notes", False), ("Cluster the findings", False)])

    # Personal
    task("Book the car service", "Personal", "2025-09-08 20:10",
         [("Check the warranty dates", True), ("Call the garage", True)],
         completed="2025-09-11 08:45")
    task("Plan Mom's birthday dinner", "Personal", "2025-10-05 21:00",
         [("Reserve a table", True), ("Order the cake", False), ("Invite the cousins", False)],
         due="2025-10-25 18:00")
    t.add_task("Renew the passport", list="Personal", created="2025-09-30 19:30")

    # 2. What the request needs: Aria's mail about Monday's session. The invitees come from
    #    base event 635 (Stephanie Wilson, Michelle Garcia besides Deborah and Aria).
    mail = w.mail.add_mail(
        "Monday's roadmap planning - prep",
        "Hi Deborah,\n\n"
        "Ahead of Monday's Strategic Roadmap Planning for Q4 2025, could you add two things to your "
        "prep task for the session?\n\n"
        "- I'd like everyone on the invite apart from you and me to send you their input on the "
        "recommendation engine before we meet. Please put in a separate item for each of them, so "
        "you can tick them off one by one as it comes in.\n"
        "- Reserving the projector for the room. The one we had last time didn't work, so let's "
        "make sure we get it early.\n\n"
        "I'll send my own input together with the slides.\n\n"
        "Thanks!\nAria",
        sender="aria.cooper@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 16:20",
    )
    agenda = w.one("select id from todo_task_steps where taskId = ? and displayOrder = 2", prep)["id"]
    return {"request": mail, "task": prep, "agenda_step": agenda}
