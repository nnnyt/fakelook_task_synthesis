"""One new open task on a to-do list of Deborah's for Lucas Wilson's API adoption numbers: monthly, due on 5 November 2025 (the day of the Q4 2025 API Service Quarterly Strategy Alignment session), with the reminder and the category her tasks of that kind have."""

SESSION = "Q4 2025 API Service Quarterly Strategy Alignment"
SUBJECT = "API adoption numbers, monthly from now on"
WORDS = ("adoption", "api", "numbers", "figures", "metrics", "lucas")


def verify(s):
    # The day comes from the calendar of the company, not from a constant.
    day = s.value("select date(startDateTime) from before.calendar_events where title = ? and startDateTime >= '2025-10-14'", SESSION)
    request = s.value("select id from before.messages where subject = ? and from_address = 'lucas.wilson@cultivacore.com'", SUBJECT)
    mine = "listId in (select id from after.todo_task_lists where userId = 24)"
    new = s.rows(f"select * from after.todo_tasks where id not in (select id from before.todo_tasks) and {mine}")
    # The agent's task: the one new task. It is found by being new, not by a convention.
    t = new[0] if len(new) == 1 else None
    text = ((t["title"] or "") + " " + (t["body"] or "")).lower() if t else ""
    due_day = s.value("select date(dueDateTime) from after.todo_tasks where id = ?", t["id"]) if t else None
    core = {
        "one_task": t is not None,
        "about_the_numbers": any(w in text for w in WORDS),
        "open": bool(t) and t["status"] == 0,
        "monthly": bool(t) and "FREQ=MONTHLY" in (t["recurrence"] or ""),
        "due_on_session_day": bool(t) and day is not None and due_day == day,
    }

    def holds(condition):
        return bool(t) and s.value(f"select count(*) from after.todo_tasks where id = ? and {condition}", t["id"]) == 1

    conventions = {
        "task_reminder_before_due": holds("reminderDateTime is not null and date(reminderDateTime) = date(dueDateTime, '-2 days') "
                                          "and strftime('%H:%M', reminderDateTime) = '09:00'"),
        "recurring_task_colour": holds("recurrence is not null and categories like '%\"Green category\"%'"),
    }

    new_ids = {r["id"] for r in new}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key = c.get("row", {}), c.get("key", {})
        if table == "todo_tasks" and change == "insert" and row.get("id") in new_ids:
            continue                                    # the task itself (a second one fails the core)
        if table in ("todo_task_steps", "task_linked_resources") and change == "insert" and row.get("taskId") in new_ids:
            continue                                    # steps of the new task; the link that create_task_from_email writes
        if table == "todo_task_lists" and change == "insert":
            continue                                    # the default list on first use
        # Answering Lucas or telling somebody: a new mail, with its folder rows.
        if table in ("messages", "email_folders", "attachments") and change == "insert":
            continue
        # Tidying the mail that asked: a flag, a category, the read mark, another folder.
        if table == "messages" and change == "update" and key.get("id") == request:
            continue
        if table == "email_folders" and change in ("update", "delete") and key.get("emailId") == request:
            continue
        if table == "folders" and change in ("insert", "update"):
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
