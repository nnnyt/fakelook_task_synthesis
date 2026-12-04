"""w03-t2: the open task 'Check beta ingestion errors' on the list 'Q4-25 Usage analytics beta' repeats on weekdays (Monday to Friday), as a recurring task of Deborah's is kept, and nothing else changed."""

TITLE = "Check beta ingestion errors"
LIST = "Q4-25 Usage analytics beta"
WEEKDAYS = {"MO", "TU", "WE", "TH", "FR"}


def weekdays(recurrence):
    """True for a weekly rule on exactly Monday to Friday, in whatever order the days stand."""
    rule = (recurrence or "").strip('"').upper()
    if rule.startswith("RRULE:"):
        rule = rule[6:]
    parts = dict(p.split("=", 1) for p in rule.split(";") if "=" in p)
    return parts.get("FREQ") == "WEEKLY" and set(parts.get("BYDAY", "").split(",")) == WEEKDAYS \
        and parts.get("INTERVAL", "1") == "1"


def verify(s):
    # The task that setup.py made, found by what it is: its title and its list before the attempt.
    was = s.rows("select t.* from before.todo_tasks t join before.todo_task_lists l on l.id = t.listId "
                 "where t.title = ? and l.displayName = ?", TITLE, LIST)
    tid = was[0]["id"] if len(was) == 1 else None
    now = s.rows("select * from after.todo_tasks where id = ?", tid) if tid else []
    t = now[0] if now else None
    core = {
        "task_kept": bool(t) and t["listId"] == was[0]["listId"] and "ingestion" in t["title"].lower(),
        "repeats_on_weekdays": bool(t) and weekdays(t["recurrence"]),
        "still_open": bool(t) and t["status"] == 0,
    }
    conventions = {
        "recurring_task_colour": bool(t) and t["recurrence"] is not None
        and '"Orange category"' in (t["categories"] or ""),
    }
    # A correct solution updates the one task. Answering Cameron (a new mail) is no fault.
    unexpected = []
    for c in s.changes:
        if c["table"] == "todo_tasks" and c["change"] == "update" and c["key"].get("id") == tid:
            continue
        if c["table"] in ("messages", "email_folders") and c["change"] == "insert":
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
