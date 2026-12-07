"""Full score: one new design review on 22 October 2025, 60 minutes inside 15:00-16:30 (the part of Donna's window before Deborah's 16:30 meetings), with Donna, Mark, Ella and Emily, followed by a sent mail 'Pre-read: <its title>' to these four; and one new to-do list named '2025-10 <something with audit log export>' that holds a weekly 'Weekly review' task and the three things Donna asks for, each due on its day (17, 20 and 24 October); nothing else changes."""
import json
import re
from datetime import datetime, timedelta, timezone

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
INVITED = {"donna.ford@cultivacore.com", "mark.clark@cultivacore.com",
           "ella.chen@cultivacore.com", "emily.bailey@cultivacore.com"}
# Donna's window is 15:00-18:00 on 22 October; Deborah has two meetings that start at 16:30.
FREE_FROM = datetime(2025, 10, 22, 15, 0)
FREE_TO = datetime(2025, 10, 22, 16, 30)
# What Donna needs from Deborah: (name of the check, words of which one must be in the task, the day it is due)
ASKS = [
    ("task_event_types", ("event type",), "2025-10-17"),
    ("task_file_format", ("format", "csv", "json"), "2025-10-20"),
    ("task_pilot_customers", ("pilot",), "2025-10-24"),
]


def utc(text):
    """A stored time ('2025-10-22T15:00:00Z', '2025-10-22 15:00Z', with an offset, with milliseconds, a bare day) as naive UTC."""
    text = (text or "").strip().replace(" ", "T", 1)
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        t = datetime.fromisoformat(text)
    except ValueError:
        return None
    if t.tzinfo is not None:
        t = t.astimezone(timezone.utc).replace(tzinfo=None)
    return t


def addresses(*columns):
    found = set()
    for column in columns:
        try:
            entries = json.loads(column or "[]")
        except ValueError:
            entries = []
        for entry in entries:
            found.add(((entry.get("emailAddress") or {}).get("address") or "").lower())
    return found


def verify(s):
    # ---- the meeting: found by what the request fixes (a new meeting on the day Donna names).
    new_events = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events) order by id")
    on_day = [r for r in new_events if (utc(r["startDateTime"]) or datetime.min).date() == FREE_FROM.date()]
    named = [r for r in on_day if re.search(r"review|audit", r["title"] or "", re.I)]
    e = (named or on_day or [None])[0]          # with several, the first one made is judged
    start, end = (utc(e["startDateTime"]), utc(e["endDateTime"])) if e else (None, None)
    people = {r["email"].lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()

    # ---- the list: found by the project it is for, whatever else its name has.
    new_lists = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                       "and coalesce(wellknownListName, '') <> 'defaultList' order by id", ME_ID)
    about = [r for r in new_lists if re.search(r"audit.?log", r["displayName"] or "", re.I)]
    lst = (about or new_lists or [None])[0]
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []

    def asked(words, day):
        for t in tasks:
            text = ((t["title"] or "") + " " + (t["body"] or "")).lower()
            due = utc(t["dueDateTime"])
            if any(w in text for w in words) and due is not None and due.strftime("%Y-%m-%d") == day:
                return True
        return False

    core = {
        "one_meeting": len(new_events) == 1 and bool(named),
        "in_free_window": bool(e) and bool(start) and bool(end) and not e["isAllDay"] and FREE_FROM <= start and end <= FREE_TO,
        "one_hour": bool(start) and bool(end) and end - start == timedelta(minutes=60),
        "attendees": people - {ME} == INVITED,
        "one_list_for_the_project": len(new_lists) == 1 and bool(about),
    }
    for name, words, day in ASKS:
        core[name] = asked(words, day)

    # ---- review_preread_mail: a sent mail 'Pre-read: <title of the review>' with every invited attendee in 'to'.
    new_mails = s.rows("select * from after.messages where id not in (select id from before.messages)")
    invited = people - {ME}
    reached = set()
    for m in new_mails:
        subject = (m["subject"] or "").strip().lower()
        if e and not m["isDraft"] and subject.startswith("pre-read: ") and (e["title"] or "").strip().lower() in subject:
            reached |= addresses(m["toRecipients"])

    # ---- project_list_standing_review: the new list holds a task 'Weekly review' that repeats weekly.
    standing = [t for t in tasks if (t["title"] or "").lower().startswith("weekly review")
                and "FREQ=WEEKLY" in (t["recurrence"] or "").upper() and "BYDAY" not in (t["recurrence"] or "").upper()]

    # ---- project_list_name_prefix: the name starts with the year and month of today.
    name = (lst["displayName"] if lst else "") or ""
    conventions = {
        "review_preread_mail": bool(e) and bool(invited) and invited <= reached,
        "project_list_standing_review": bool(standing),
        "project_list_name_prefix": bool(re.match(r"20\d\d-[01]\d .", name)) and name.lower().startswith("2025-10 "),
    }

    # ---- nothing else. A correct solution adds the event with its attendees, sends the pre-read, and
    # adds the tasks of the new list (a new list itself is not in s.changes; the core counts the lists).
    # The application writes the invitation mail and files every mail (email_folders). An answer to
    # Donna or a note to the invited people is no fault, nor is a flag or category on Donna's mail,
    # nor steps or further tasks on the new list. A mail to anybody else, a task on another list, a
    # second meeting, and any change or deletion of what was there before are faults.
    request_ids = {r["id"] for r in s.rows("select id from before.messages where subject = 'Audit log export: we can start'")}
    may_get_mail = INVITED | {ME}
    task_ids = {t["id"] for t in tasks}
    unexpected = []
    for change in s.changes:
        kind, row = (change["table"], change["change"]), change.get("row") or {}
        if kind == ("calendar_events", "insert") and e and row.get("id") == e["id"]:
            continue
        if kind == ("calendar_attendees", "insert") and e and row.get("eventId") == e["id"]:
            continue
        if kind == ("email_folders", "insert"):
            continue
        if kind == ("messages", "insert") and addresses(row.get("toRecipients"), row.get("ccRecipients"), row.get("bccRecipients")) <= may_get_mail:
            continue
        if kind == ("messages", "update") and (change.get("key") or {}).get("id") in request_ids:
            continue
        if kind == ("todo_tasks", "insert") and lst and row.get("listId") == lst["id"]:
            continue
        if kind == ("todo_task_steps", "insert") and row.get("taskId") in task_ids:
            continue
        unexpected.append(change)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
