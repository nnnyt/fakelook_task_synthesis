"""Grace's two attachments are in the All Company drive (the plan v3 in General, the notes of the kickoff in General/Meetings), and Deborah has a new to-do list for the intranet migration with her three action items and nobody else's."""
import base64

MINE = ("freeze", "navigation", "nominate")          # one word of each of Deborah's three action items
OTHERS = ("send round", "announcement", "training")  # the action items of the other people


def text_of(content):
    """The text of an uploaded file; whatever cannot be decoded gives an empty text."""
    try:
        raw = "".join(str(content or "").split())
        return base64.b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8", "replace").lower()
    except Exception:
        return ""


def verify(s):
    folder = lambda parent, name: s.value(
        "select id from before.drive_items where driveId = 9 and itemType = 'folder' and name = ? and parentId is ?", name, parent)
    root = s.value("select id from before.drive_items where driveId = 9 and parentId is null")
    general = folder(root, "General")
    meetings = folder(general, "Meetings")
    old_versions = folder(root, "Old_Versions")
    plan_v2 = s.value("select id from before.drive_items where driveId = 9 and name = 'Intranet_Migration_Plan_v2.docx'")

    # The agent's files, found by what the request fixes: the plan is the new file that is called a plan, the notes are the other one.
    new = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                 "and id not in (select id from before.drive_items)")
    plans = [f for f in new if "plan" in f["name"].lower() and "v3" in f["name"].lower()]
    notes = [f for f in new if f not in plans]
    plan = plans[0] if len(plans) == 1 else None
    note = notes[0] if len(notes) == 1 else None

    # The agent's list, found by the project's name.
    lists = s.rows("select * from after.todo_task_lists where userId = 24 and id not in (select id from before.todo_task_lists) "
                   "and lower(displayName) like '%intranet%'")
    lst = lists[0] if len(lists) == 1 else None
    titles = [(t["title"] or "").lower() + " " + (t["body"] or "").lower()
              for t in s.rows("select title, body from after.todo_tasks where listId = ?", lst["id"])] if lst else []

    core = {
        "plan_in_general": bool(plan) and plan["driveId"] == 9 and plan["parentId"] == general,
        "plan_content": bool(plan) and "cutover" in text_of(plan["content"]),
        "notes_in_meetings": bool(note) and note["driveId"] == 9 and note["parentId"] == meetings,
        "notes_content": bool(note) and "action items" in text_of(note["content"]),
        "one_list_for_the_project": lst is not None,
        "my_three_items": len(titles) == 3 and all(sum(word in t for t in titles) == 1 for word in MINE),
        "nobody_elses_items": bool(titles) and not any(word in t for t in titles for word in OTHERS),
    }
    conventions = {
        # The version before lies in the drive's folder for them, and the new version is in the drive.
        "previous_version_put_away": bool(plan) and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId = ? "
            "and exists (select 1 from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' and n.name = ? "
            "and n.deletedDateTime is null))", plan_v2, old_versions, plan["name"])),
        "project_list_name_prefix": bool(lst) and bool(s.value(
            "select ? glob '20[0-9][0-9]-[01][0-9] ?*' and ? like '2025-10 %'", lst["displayName"], lst["displayName"])),
        "meeting_notes_file_name": bool(note) and bool(s.value("select ? glob '?*_20251013.?*'", note["name"])),
    }

    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "drive_items" and change == "insert" and c["row"]["id"] in [f["id"] for f in (plan, note) if f]:
            continue                                   # the two files
        if table == "drive_items" and change == "update" and c["key"].get("id") == plan_v2 \
                and set(c["columns"]) <= {"parentId", "lastModifiedDateTime"}:
            continue                                   # the version before, put into another folder (which one is the convention's matter)
        if table == "todo_task_lists" and change == "insert" and lst and c["row"]["id"] == lst["id"]:
            continue
        if table in ("todo_tasks", "todo_task_steps") and change == "insert" and lst and \
                (c["row"].get("listId") == lst["id"] or table == "todo_task_steps"):
            continue                                   # the tasks of the new list, and steps below them
        if table == "todo_tasks" and change == "update" and lst and \
                s.value("select listId from after.todo_tasks where id = ?", c["key"].get("id")) == lst["id"]:
            continue                                   # a task of the new list, corrected
        if table in ("messages", "email_folders", "attachments") and change == "insert":
            continue                                   # an answer to Grace
        if table in ("messages", "email_folders") and change == "update" and \
                set(c["columns"]) <= {"isRead", "flagStatus", "flag", "lastModifiedDateTime", "changeKey", "odata_etag"}:
            continue                                   # the request mail read or flagged
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
