"""w03-t3: the task 'Prepare slides for product all-hands' is due on 21 October 2025 (the final date of Lucas Wilson's second mail), still open, and its reminder is two days earlier at 09:00; nothing else changes."""

TITLE = "Prepare slides for product all-hands"
# Columns of the task that moving its deadline (and its reminder) may touch.
TASK_COLUMNS = {"dueDateTime", "reminderDateTime", "isReminderOn", "lastModifiedDateTime"}


def verify(s):
    # The task of the request, found by what it is in `before`: its title on a list of Deborah.
    old = s.rows("select t.id from before.todo_tasks t join before.todo_task_lists l on l.id = t.listId "
                 "where l.userId = 24 and t.title = ?", TITLE)
    tid = old[0]["id"] if len(old) == 1 else None
    now = s.rows("select t.*, date(t.dueDateTime) as dueDay, date(t.reminderDateTime) as remDay, "
                 "date(t.dueDateTime, '-2 days') as wantDay, strftime('%H:%M', t.reminderDateTime) as remTime "
                 "from after.todo_tasks t where t.id = ?", tid)
    t = now[0] if now else None
    core = {
        "task_still_there": bool(t) and "slides" in t["title"].lower() and t["status"] == 0,
        "due_on_final_date": bool(t) and t["dueDay"] == "2025-10-21",
    }
    conventions = {
        "task_reminder_before_due": bool(t) and t["reminderDateTime"] is not None
        and t["remDay"] is not None and t["remDay"] == t["wantDay"] and t["remTime"] == "09:00",
    }

    def allowed(c):
        if c["table"] == "todo_tasks" and c["change"] == "update":
            return c["key"].get("id") == tid and set(c["columns"]) <= TASK_COLUMNS
        # An answer to Lucas is no fault: a sent mail and its folder rows.
        return (c["table"], c["change"]) in {("messages", "insert"), ("email_folders", "insert")}

    unexpected = [c for c in s.changes if not allowed(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
