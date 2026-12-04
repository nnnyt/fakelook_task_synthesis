"""Full score: the two attachments of Grace Watson's mail are on the All Company drive, the plan (version 3) in Announcements and the notes in General/Meetings under a name that ends in _20251010 before the extension; Office_Relocation_Plan_v2.docx has gone from Announcements into the folder Superseded below the root; and one new to-do list named '2025-10 <something with relocation>' holds Deborah's three points, each due on its day (17, 22 and 31 October); nothing else changes."""
import base64
import json
import re
from datetime import datetime, timezone

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
DRIVE = 9
REQUEST_SUBJECT = "Relocation kickoff: notes and the revised plan"
# A line that only the one attachment has: the uploaded files are found by what is in them, not by their names.
PLAN_MARK = "office relocation plan (v3)"
NOTES_MARK = "office relocation kickoff: meeting notes"
MEETING_DAY = "20251010"
PERIOD = "2025-10"
# Deborah's three points: (name of the check, words of which one must be in the task, the day it is due)
POINTS = [
    ("task_seating_wishes", ("seating", "seat"), "2025-10-17"),
    ("task_demo_room", ("demo room", "demo-room", "demo"), "2025-10-22"),
    ("task_cutover_contact", ("contact", "cut-over", "cutover", "cut over"), "2025-10-31"),
]


def utc(text):
    """A stored time ('2025-10-22T15:00:00Z', with an offset, with milliseconds, a bare day) as naive UTC."""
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


def text_of(content):
    try:
        raw = (content or "").strip()
        return base64.b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8", "replace").lower()
    except (ValueError, TypeError):
        return ""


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
    # ---- the places and the version that is there, found in `before` by what they are.
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", DRIVE)
    folder = lambda parent, name: s.value("select id from before.drive_items where driveId = ? and parentId = ? and name = ? and itemType = 'folder'", DRIVE, parent, name)
    announcements, superseded = folder(root, "Announcements"), folder(root, "Superseded")
    meetings = folder(folder(root, "General"), "Meetings")
    old = s.value("select id from before.drive_items where parentId = ? and name = 'Office_Relocation_Plan_v2.docx'", announcements)

    # ---- the uploads: new files that are not deleted, told apart by their content.
    new_files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                       "and id not in (select id from before.drive_items) order by id")
    plans = [f for f in new_files if PLAN_MARK in text_of(f["content"])]
    notes = [f for f in new_files if NOTES_MARK in text_of(f["content"]) and f not in plans]
    plan, note = (plans or [None])[0], (notes or [None])[0]
    plan_name = re.sub(r"[^a-z0-9]", "", (plan["name"] if plan else "").lower())

    # ---- the list: found by the project it is for, whatever else its name has.
    new_lists = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                       "and coalesce(wellknownListName, '') <> 'defaultList' order by id", ME_ID)
    about = [r for r in new_lists if re.search(r"relocat|office", r["displayName"] or "", re.I)]
    lst = (about or new_lists or [None])[0]
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []

    def point(words, day):
        for t in tasks:
            text = ((t["title"] or "") + " " + (t["body"] or "")).lower()
            due = utc(t["dueDateTime"])
            if any(w in text for w in words) and due is not None and due.strftime("%Y-%m-%d") == day:
                return True
        return False

    core = {
        "plan_in_announcements": len(plans) == 1 and plan["driveId"] == DRIVE and plan["parentId"] == announcements
                                 and "plan" in plan_name and "v3" in plan_name,
        "notes_in_meetings": len(notes) == 1 and note["driveId"] == DRIVE and note["parentId"] == meetings,
        "one_list_for_the_project": len(new_lists) == 1 and bool(about),
    }
    for name, words, day in POINTS:
        core[name] = point(words, day)

    # ---- previous_version_put_away: version 2 lies in the drive's folder for the versions before, and version 3 is in the drive.
    was = s.rows("select parentId, deletedDateTime from after.drive_items where id = ?", old)
    put_away = bool(was) and not was[0]["deletedDateTime"] and was[0]["parentId"] == superseded and bool(plan) and plan["driveId"] == DRIVE
    # ---- project_list_name_prefix: the name starts with the year and month of today.
    list_name = (lst["displayName"] if lst else "") or ""
    # ---- meeting_notes_file_name: the name ends, before the extension, with _ and the day of the kickoff.
    note_name = (note["name"] if note else "") or ""
    conventions = {
        "previous_version_put_away": put_away,
        "project_list_name_prefix": bool(re.match(r"20\d\d-[01]\d .", list_name)) and list_name.startswith(PERIOD + " "),
        "meeting_notes_file_name": bool(re.match(r"^.+_" + MEETING_DAY + r"\.[^.]+$", note_name)),
    }

    # ---- nothing else. A correct solution uploads the two files, gives version 2 another folder and
    # adds the tasks of the new list (a new list itself is not in s.changes; the core counts the lists).
    # No fault: an answer to Grace (the application files every mail), a flag, a category or another
    # folder for her mail, steps and further tasks on the new list. A fault: a third file or a folder,
    # a change to any other item of the drive, a deletion (also of version 2), a task on another list.
    request_ids = {r["id"] for r in s.rows("select id from before.messages where subject = ?", REQUEST_SUBJECT)}
    uploaded = {f["id"] for f in (plan, note) if f}
    task_ids = {t["id"] for t in tasks}
    unexpected = []
    for change in s.changes:
        kind, row, key = (change["table"], change["change"]), change.get("row") or {}, change.get("key") or {}
        if kind == ("drive_items", "insert") and row.get("id") in uploaded:
            continue
        if kind == ("drive_items", "update") and key.get("id") == old and set(change["columns"]) <= {"parentId", "name", "lastModifiedDateTime"}:
            continue
        if kind == ("messages", "insert") and addresses(row.get("toRecipients"), row.get("ccRecipients"), row.get("bccRecipients")) <= {GRACE, ME}:
            continue
        if kind == ("messages", "update") and key.get("id") in request_ids:
            continue
        if change["table"] == "email_folders" and (change["change"] == "insert" or (row or key).get("emailId") in request_ids):
            continue
        if kind == ("todo_tasks", "insert") and lst and row.get("listId") == lst["id"]:
            continue
        if kind == ("todo_task_steps", "insert") and row.get("taskId") in task_ids:
            continue
        unexpected.append(change)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
