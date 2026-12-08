"""Three new open tasks from Stephanie's mail: the pricing summary due 21 October, the win/loss notes she owes due 17 October (the day of the session in the calendar) and the roundtable idea."""
import re
from datetime import date, timedelta

ME = "deborah.hamilton@cultivacore.com"


def day(text):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", text or "")
    return date(int(m[1]), int(m[2]), int(m[3])) if m else None


def kind(text):
    t = text.lower()
    if re.search(r"round[ -]?table", t):
        return "idea"
    if re.search(r"win\W*(and|or|&)?\W*loss", t):
        return "notes"
    if "pric" in t:
        return "pricing"
    return None


def reminded(t):
    """The convention's check: a reminder on the day before the due day at 16:00."""
    due, rem = day(t["dueDateTime"]), day(t["reminderDateTime"])
    return bool(due and rem and rem == due - timedelta(days=1) and re.match(r".{10}[T ]16:00", t["reminderDateTime"]))


def verify(s):
    lists = {r["id"]: r["displayName"] for r in s.rows(
        "select l.id, l.displayName from after.todo_task_lists l join after.users u on u.id = l.userId where u.email = ?", ME)}
    new = [t for t in s.rows("select * from after.todo_tasks where id not in (select id from before.todo_tasks)") if t["listId"] in lists]
    # The agent's tasks, found by what the mail says they are about: first by the title, then by the note.
    found = {}
    for t in new:
        k = kind(t["title"]) or kind(t["body"] or "")
        found.setdefault(k, []).append(t)
    one = {k: (found[k][0] if len(found.get(k, [])) == 1 else None) for k in ("pricing", "notes", "idea")}
    pricing, notes, idea = one["pricing"], one["notes"], one["idea"]
    core = {
        "pricing_task": bool(pricing) and pricing["status"] == 0,
        "pricing_due": bool(pricing) and day(pricing["dueDateTime"]) == date(2025, 10, 21),
        "notes_task": bool(notes) and notes["status"] == 0,
        "notes_due": bool(notes) and day(notes["dueDateTime"]) == date(2025, 10, 17),
        "idea_task": bool(idea) and idea["status"] == 0,
    }
    conventions = {
        "waiting_task_title": bool(notes) and re.search(r"^.+ \(from Stephanie\)$", notes["title"].strip(), re.I) is not None,
        "undated_task_list": bool(idea) and idea["dueDateTime"] is None and lists[idea["listId"]] == "Someday",
        "task_reminder_before_due": bool(pricing) and bool(notes) and reminded(pricing) and reminded(notes),
    }
    # A correct solution adds the three tasks. Also allowed: steps on them, an answer to Stephanie,
    # a flag or a category on her mail (create_task_from_email flags it and links the task).
    mine = {t["id"] for t in (pricing, notes, idea) if t}
    allowed = {("todo_task_steps", "insert"), ("task_linked_resources", "insert"), ("messages", "insert"), ("messages", "update"),
               ("email_folders", "insert"), ("email_folders", "update")}
    unexpected = []
    for c in s.changes:
        if c["table"] == "todo_tasks" and c["change"] == "insert" and c["row"]["id"] in mine:
            continue
        if (c["table"], c["change"]) not in allowed:
            unexpected.append(c)
    # A new list is not in s.changes (the application makes the default list by itself), so ask the table.
    for r in s.rows("select id, displayName from after.todo_task_lists where id not in (select id from before.todo_task_lists)"):
        unexpected.append({"table": "todo_task_lists", "change": "insert", "row": r})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
