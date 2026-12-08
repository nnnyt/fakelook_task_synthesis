"""Caleb's two files are on the All Company drive (the login screenshot in the folder Media below the root, the rollout plan v3 in Announcements, with v2 moved into Announcements/Archive), and one new to-do list of Deborah's named 'Q4-25 <brand refresh>' holds her three items of his mail with their due days (24 October, 31 October, 21 November) and no one else's."""
import base64
import re

ME = 24
REQUEST_SUBJECT = "Brand refresh: kickoff, files and owners"
PERIOD_PREFIX = "Q4-25"

# Her three items: (name of the check, what the title or body speaks of, the day it is due).
ITEMS = [
    ("mockup_review_task", r"logo|mock", "2025-10-24"),
    ("screen_list_task", r"screen|list|logo", "2025-10-31"),
    ("help_center_task", r"help|screenshot", "2025-11-21"),
]
# The items of Dorothy (slide template, 22 October) and Daniel (signage, 14 November).
OTHERS = r"template|signage|\bsigns?\b"
OTHER_DAYS = ("2025-10-22", "2025-11-14")


def text_of(content):
    """The text of a stored file or attachment (base64), without the white space at its ends."""
    try:
        return base64.b64decode(content or "", validate=False).decode("utf-8", "replace").strip()
    except Exception:
        return None


def verify(s):
    # ---- what the world holds, found by what it is
    drive = s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = 'All Company'")
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", drive)

    def child(parent, name):
        return s.value("select id from before.drive_items where parentId = ? and name = ? and itemType = 'folder'", parent, name)

    announcements = child(root, "Announcements")
    media = child(root, "Media")
    v2 = s.value("select id from before.drive_items where parentId = ? and name = 'Brand_Refresh_Rollout_Plan_v2.docx'",
                 announcements)
    request = s.value("select id from before.messages where subject = ?", REQUEST_SUBJECT)
    wanted = {r["name"]: text_of(r["content"]) for r in
              s.rows("select name, content from before.attachments where source = 'email' and sourceId = ?", request)}
    shot_text = next(t for n, t in wanted.items() if n.lower().endswith(".png"))
    plan_text = next(t for n, t in wanted.items() if "rollout_plan" in n.lower())

    # ---- the files the agent put on the drive, each found by the attachment's content
    files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                   "and id not in (select id from before.drive_items)")

    def the_file(text):
        same = [f for f in files if text_of(f["content"]) == text]
        return same[0] if len(same) == 1 else None

    shot, plan = the_file(shot_text), the_file(plan_text)

    def below(item, folder):
        """Whether the item lies in the folder or in a folder below it."""
        parent = item["parentId"]
        for _ in range(20):
            if parent is None:
                return False
            if parent == folder:
                return True
            parent = s.value("select parentId from after.drive_items where id = ?", parent)
        return False

    # ---- the to-do list, found by the project that the request names, not by the form of its name
    new_lists = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                       "and coalesce(wellknownListName, '') != 'defaultList'", ME)
    target = [l for l in new_lists if re.search(r"brand|rebrand|logo", l["displayName"] or "", re.I)]
    count = lambda l: s.value("select count(*) from after.todo_tasks where listId = ?", l["id"])
    lst = sorted(target, key=lambda l: (-count(l), l["id"]))[0] if target else None
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []

    def text(t):
        return (t["title"] or "") + "\n" + (t["body"] or "")

    core = {
        # the screenshot in the All Company drive, in Announcements (or below it) or in the drive's picture folder
        "screenshot_on_drive": shot is not None and shot["driveId"] == drive
                               and (below(shot, announcements) or shot["parentId"] == media),
        "plan_v3_in_announcements": plan is not None and plan["driveId"] == drive and plan["parentId"] == announcements
                                    and "v3" in (plan["name"] or "").lower()
                                    and bool(re.search(r"rollout|brand|plan", plan["name"] or "", re.I)),
        "two_files": len(files) == 2,
        "one_project_list": lst is not None,
    }
    for name, pattern, day in ITEMS:
        core[name] = any(re.search(pattern, text(t), re.I) and (t["dueDateTime"] or "").startswith(day) for t in tasks)
    core["only_her_items"] = lst is not None and not any(
        re.search(OTHERS, t["title"] or "", re.I) or (t["dueDateTime"] or "")[:10] in OTHER_DAYS for t in tasks)

    name = lst["displayName"] if lst else ""
    conventions = {
        # parentId in (the folder Media directly below the root of the drive)
        "picture_upload_folder": shot is not None and bool(s.value(
            "select exists (select 1 from after.drive_items m where m.id = ? and m.parentId = ? and m.itemType = 'folder' "
            "and m.name = 'Media' and m.deletedDateTime is null)", shot["parentId"], root)),
        # the version before lies in the Archive folder of the folder where the new version lies
        "previous_version_put_away": plan is not None and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId in "
            "(select a.id from after.drive_items a where a.itemType = 'folder' and a.name = 'Archive' and a.deletedDateTime is null "
            "and a.parentId in (select n.parentId from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' "
            "and n.name = ? and n.deletedDateTime is null)))", v2, plan["name"])),
        # displayName glob 'Q[1-4]-[0-9][0-9] ?*' and displayName like '{period_prefix} %'
        "project_list_name_prefix": bool(re.match(r"Q[1-4]-[0-9][0-9] .", name))
                                    and name.lower().startswith(PERIOD_PREFIX.lower() + " "),
    }

    # ---- nothing else
    file_ids = {f["id"] for f in files}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    list_id = lst["id"] if lst else None
    task_ids = {t["id"] for t in tasks}

    def expected(c):
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items":
            if change == "insert":                       # a third file is a core fault, a new folder a fault here
                return row.get("id") in file_ids
            if change == "update":                       # v2 may be moved, nothing else
                return key.get("id") == v2 and cols <= {"parentId", "lastModifiedDateTime"}
            return False
        if table == "todo_tasks":                        # the tasks of the new list
            return change == "insert" and row.get("listId") == list_id
        if table == "todo_task_steps":                   # steps on those tasks
            return change == "insert" and row.get("taskId") in task_ids
        if table == "messages":                          # an answer to Caleb; a flag on his mail, or filing it
            return change == "insert" or (change == "update" and key.get("id") in new_mails | {request})
        if table == "email_folders":
            return (row.get("emailId") or key.get("emailId")) in new_mails | {request}
        if table in ("folders", "categories", "message_categories"):
            return change == "insert"
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    # A new list is not in s.changes: a second new list is found here.
    unexpected += [{"table": "todo_task_lists", "change": "insert", "row": l} for l in new_lists
                   if lst is None or l["id"] != lst["id"]]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
