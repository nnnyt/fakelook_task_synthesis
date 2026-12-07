"""A new list 'Campus Hiring 2026' with Olivia's four items (job description due 22 Oct, panel due 31 Oct, headcount case due 5 Nov - the day of the Q4 2025 API Service Quarterly Strategy Alignment -, the pipeline numbers once a week), each dated task with its reminder two days earlier at 09:00, every repeating task in orange, and the monthly 'Monthly status report' task that her project lists start with; nothing else touched."""
import re

# What Olivia's mail asks for: a loose pattern for the title, and the due day (None: the one that repeats).
ITEMS = {
    "job_description": (r"description|\bjd\b", "2025-10-22"),
    "panel": (r"panel", "2025-10-31"),
    "headcount_case": (r"business case|headcount", "2025-11-05"),      # calendar_events: 'Q4 2025 API Service Quarterly Strategy Alignment'
    "pipeline_numbers": (r"pipeline|candidate", None),
}
REMINDER = ("reminderDateTime is not null and date(reminderDateTime) = date(dueDateTime, '-2 days') "
            "and strftime('%H:%M', reminderDateTime) = '09:00'")
READ_MARKS = {"isRead", "lastModifiedDateTime", "changeKey", "odata_etag"}


def verify(s):
    # The agent's list, found by the name the request gives. (Inserted lists are not in s.changes.)
    new_lists = s.rows("select * from after.todo_task_lists where id not in (select id from before.todo_task_lists)")
    mine = [l for l in new_lists if "campus hiring" in l["displayName"].lower()]
    lst = mine[0] if len(mine) == 1 else None
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []

    found = {}
    for name, (pattern, _) in ITEMS.items():
        hits = [t for t in tasks if re.search(pattern, t["title"], re.I) and not t["title"].lower().startswith("monthly status")]
        found[name] = hits[0] if len(hits) == 1 else None

    def day(t):
        return s.value("select date(?)", t["dueDateTime"]) if t and t["dueDateTime"] else None

    def reminded(t):
        return bool(s.value(f"select 1 from after.todo_tasks where id = ? and {REMINDER}", t["id"]))

    def orange(t):
        return bool(s.value("select 1 from after.todo_tasks where id = ? and recurrence is not null and categories like '%\"Orange category\"%'", t["id"]))

    weekly = found["pipeline_numbers"]
    rule = (weekly["recurrence"] or "") if weekly else ""
    core = {
        "one_list": len(new_lists) == 1 and lst is not None,
        "four_items": all(found.values()),
        "due_days": all(day(found[n]) == d for n, (_, d) in ITEMS.items() if d),
        "repeats_weekly": "FREQ=WEEKLY" in rule and "MO,TU,WE,TH,FR" not in rule,
    }

    dated = [t for t in tasks if t["dueDateTime"]]
    repeating = [t for t in tasks if t["recurrence"]]
    conventions = {
        # every task of the new list that has a due time, and at least the three dated items
        "task_reminder_before_due": all(found[n] is not None and found[n]["dueDateTime"] for n, (_, d) in ITEMS.items() if d)
                                    and all(reminded(t) for t in dated),
        # every task of the new list that repeats, and at least the weekly item
        "recurring_task_colour": bool(weekly) and bool(weekly["recurrence"]) and all(orange(t) for t in repeating),
        "project_list_standing_review": bool(lst) and bool(s.value(
            "select exists (select 1 from after.todo_tasks t join after.todo_task_lists l on l.id = t.listId "
            "where l.id = ? and l.displayName like '%Campus Hiring%' and t.title like 'Monthly status report%' "
            "and t.recurrence like '%FREQ=MONTHLY%')", lst["id"])),
    }

    # A correct solution adds the list (hidden from s.changes) and five tasks on it. Steps on those tasks, a reply
    # to Olivia and read marks are harmless. Any other task, and any change to what was there, is not.
    wanted = {t["id"] for t in found.values() if t}
    standing = [t["id"] for t in tasks if t["title"].lower().startswith("monthly status report")]
    wanted |= set(standing[:1])
    mine_ids = {t["id"] for t in tasks}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "todo_tasks" and change == "insert" and c["row"]["id"] in wanted:
            continue
        if table == "todo_task_steps" and change == "insert" and c["row"].get("taskId") in mine_ids:
            continue
        if table == "messages" and change == "insert":
            continue
        if table == "messages" and change == "update" and set(c["columns"]) <= READ_MARKS:
            continue
        if table == "email_folders" and change in ("insert", "update"):
            continue
        if table == "folders" and change == "update":
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
