"""One new to-do list of Deborah's for the notifications launch campaign, set up the way her project lists are, holding her three action items of the thread and no one else's: the feature list for Dorothy due 17 October, the Sales briefing due 3 November (the date of Caleb's follow-up, not Joseph's 29 October) and the walkthrough deck due 7 November (the day of the Feature Showcase in the calendar)."""
import re

ME = 24
SUBJECTS = ("Notifications launch campaign: who does what", "Re: Notifications launch campaign: who does what")

# Her three items: (name of the check, what the title or body speaks of, the day it is due).
ITEMS = [
    ("feature_list_task", r"feature|description", "2025-10-17"),
    ("sales_briefing_task", r"\bsales\b|brief", "2025-11-03"),
    ("showcase_deck_task", r"deck|showcase|walk.?through|slides", "2025-11-07"),
]
# The items of the mail that are Dorothy's, Lisa's and Aria's, by their titles.
OTHERS = r"landing.?page|press.?release|e-?mail (sequence|series|campaign)|sequence"


def verify(s):
    new = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                 "and coalesce(wellknownListName, '') != 'defaultList'", ME)
    # The agent's list, found by the project that the request names, not by what is on it.
    target = [l for l in new if re.search(r"notif|launch|campaign", l["displayName"], re.I)]
    # When the agent made more than one such list, the one that holds the most tasks is graded; the others are unexpected.
    count = lambda l: s.value("select count(*) from after.todo_tasks where listId = ?", l["id"])
    lst = sorted(target, key=lambda l: (-count(l), l["id"]))[0] if target else None
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []
    others = [t for t in tasks if re.search(OTHERS, t["title"] or "", re.I)
              and not any(re.search(pattern, t["title"] or "", re.I) for _, pattern, _ in ITEMS)]

    def text(t):
        return (t["title"] or "") + "\n" + (t["body"] or "")

    core = {"one_project_list": lst is not None}
    for name, pattern, day in ITEMS:
        core[name] = any(re.search(pattern, text(t), re.I) and (t["dueDateTime"] or "").startswith(day) for t in tasks)
    core["only_her_items"] = lst is not None and not others

    conventions = {
        # a task of the new list with title like 'Weekly review%', recurrence like '%FREQ=WEEKLY%' and not like '%BYDAY%'
        "project_list_standing_review": any((t["title"] or "").lower().startswith("weekly review")
                                            and "FREQ=WEEKLY" in (t["recurrence"] or "").upper()
                                            and "BYDAY" not in (t["recurrence"] or "").upper() for t in tasks),
    }

    thread = {r["id"] for r in s.rows("select id from before.messages where subject in (?, ?)", *SUBJECTS)}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    list_id = lst["id"] if lst else None
    task_ids = {t["id"] for t in tasks}

    def expected(c):
        table, change = c["table"], c["change"]
        row, key = c.get("row") or {}, c.get("key") or {}
        if table == "todo_tasks":                      # the tasks of the new list
            return change == "insert" and row.get("listId") == list_id
        if table == "todo_task_steps":                 # steps on those tasks
            return change == "insert" and row.get("taskId") in task_ids
        if table == "messages":                        # an answer to Joseph or Caleb; a flag on their mails, or filing them
            return change == "insert" or (change == "update" and key.get("id") in thread)
        if table == "email_folders":
            return (row.get("emailId") or key.get("emailId")) in new_mails | thread
        if table == "folders":                         # a folder to file the thread in
            return change == "insert"
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    # A new list is not in s.changes: a second new list is found here.
    unexpected += [{"table": "todo_task_lists", "change": "insert", "row": l} for l in new if lst is None or l["id"] != lst["id"]]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
