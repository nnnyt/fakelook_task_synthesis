"""w03-t4: one new open task on the default list 'Tasks' for confirming the absence record, repeating monthly, due on 20 October 2025 (the cut-off of Product in Olivia Anderson's mail), with its reminder two days earlier at 09:00 and 'Orange category'; nothing else changes."""

ME = 24
WORDS = ("absence", "leave record", "hr portal", "hr record")


def verify(s):
    # The agent's task: what is new on any list of Deborah. Found by what the request fixes
    # (a new task about the absence record), not by a convention.
    new = s.rows("select t.*, l.wellknownListName as listKind, date(t.dueDateTime) as dueDay, "
                 "date(t.reminderDateTime) as remDay, date(t.dueDateTime, '-2 days') as wantDay, "
                 "strftime('%H:%M', t.reminderDateTime) as remTime "
                 "from after.todo_tasks t join after.todo_task_lists l on l.id = t.listId "
                 "where l.userId = ? and t.id not in (select id from before.todo_tasks)", ME)
    about = [t for t in new if any(w in ((t["title"] or "") + " " + (t["body"] or "")).lower() for w in WORDS)]
    # With several candidates the first one made is graded and the others are unexpected changes.
    found = sorted(about or new, key=lambda r: r["id"])
    t = found[0] if found else None
    core = {
        "one_task": len(new) == 1 and len(about) == 1,
        "on_tasks_list": bool(t) and t["listKind"] == "defaultList",
        "open": bool(t) and t["status"] == 0,
        "monthly": bool(t) and "MONTHLY" in (t["recurrence"] or "").upper(),
        "due_on_product_cutoff": bool(t) and t["dueDay"] == "2025-10-20",
    }
    conventions = {
        "task_reminder_before_due": bool(t) and t["reminderDateTime"] is not None
        and t["remDay"] is not None and t["remDay"] == t["wantDay"] and t["remTime"] == "09:00",
        "recurring_task_colour": bool(t) and t["recurrence"] is not None
        and '"Orange category"' in (t["categories"] or ""),
    }
    tid = t["id"] if t else None

    def allowed(c):
        # The work itself: the one new task (steps on it are no fault).
        if c["table"] == "todo_tasks" and c["change"] == "insert":
            return c["row"].get("id") == tid
        if c["table"] == "todo_task_steps" and c["change"] == "insert":
            return c["row"].get("taskId") == tid
        # An answer to Olivia is no fault: a sent mail and its folder rows.
        return (c["table"], c["change"]) in {("messages", "insert"), ("email_folders", "insert")}

    unexpected = [c for c in s.changes if not allowed(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
