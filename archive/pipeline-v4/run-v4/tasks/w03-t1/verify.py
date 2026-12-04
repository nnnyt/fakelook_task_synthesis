"""w03-t1: one new open task about the Product Manager applications on the default list 'Tasks', repeating on weekdays (Caleb's second mail), with 'Orange category'."""
import json


def verify(s):
    new = s.rows("select * from after.todo_tasks where id not in (select id from before.todo_tasks)")
    # The agent's task, found by what the request fixes (its subject), not by a convention.
    words = ("applica", "applicant", "candidate", "product manager", "pm opening", "pm role", "hiring")
    target = [t for t in new if any(x in t["title"].lower() for x in words)]
    # With several such tasks the first is graded, so that a duplicate fails the core and nothing else of the task.
    target.sort(key=lambda x: x["id"])
    t = target[0] if target else None
    default_list = s.value("select id from after.todo_task_lists where wellknownListName = 'defaultList' and id in "
                           "(select id from before.todo_task_lists)")
    recurrence = (t["recurrence"] or "") if t else ""
    days = set()
    if "BYDAY=" in recurrence:
        days = set(recurrence.split("BYDAY=")[1].split(";")[0].strip('"').split(","))
    core = {
        "one_task": len(new) == 1 and t is not None,
        "on_tasks_list": bool(t) and t["listId"] == default_list,
        "every_working_day": "FREQ=WEEKLY" in recurrence and days == {"MO", "TU", "WE", "TH", "FR"},
        "open": bool(t) and t["status"] == 0,
    }
    try:
        categories = json.loads(t["categories"]) if t and t["categories"] else []
    except ValueError:
        categories = []
    conventions = {
        # check: recurrence is not null and categories like '%"Orange category"%'
        "recurring_task_colour": bool(t) and t["recurrence"] is not None and "Orange category" in categories,
    }
    # A correct solution adds the one task. Steps under it, and a mail (an answer to Caleb) are no fault.
    unexpected = []
    for c in s.changes:
        kind = (c["table"], c["change"])
        if kind == ("todo_tasks", "insert") and t and c["row"]["id"] == t["id"]:
            continue
        if kind == ("todo_task_steps", "insert") and t and c["row"]["taskId"] == t["id"]:
            continue
        if kind in (("messages", "insert"), ("email_folders", "insert")):
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
