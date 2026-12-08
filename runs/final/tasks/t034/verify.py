"""The revised plan of Caleb's mail in General/Stakeholder_Communications of the All Company drive and a copy in planning of the Product drive, the screenshot of his mail in the All Company drive, and one new to-do list for the portal relaunch with Deborah's three items and their due days (22 October, 31 October, 25 November); the screenshot lies in Media below the root, the plan v1 lies in the Archive folder of Stakeholder_Communications, and the list's name starts with 'Q4-25 '."""
import base64
import re

ME = 24
REQUEST_SUBJECT = "Customer portal relaunch: revised plan%"
PERIOD_PREFIX = "Q4-25"
PICTURE = re.compile(r"\.(png|jpe?g|gif)$", re.I)

# Her three items: (name of the check, what the title or body speaks of, the day it is due).
ITEMS = [
    ("scope_task", r"scope", "2025-10-22"),
    ("wording_task", r"wording|start.?page|\bcopy\b|sign.?off", "2025-10-31"),
    ("review_task", r"go.{0,3}no.?go|review", "2025-11-25"),
]


def text_of(content):
    """The text of a stored file or attachment (base64), without the white space at its ends."""
    try:
        return base64.b64decode(content or "", validate=False).decode("utf-8", "replace").strip()
    except Exception:
        return None


def verify(s):
    # ---- what the world holds, found by what it is
    def drive_of(team):
        drive = s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = ?", team)
        return drive, s.value("select id from before.drive_items where driveId = ? and parentId is null", drive)

    drive, root = drive_of("All Company")
    product, product_root = drive_of("Product")
    general = s.value("select id from before.drive_items where parentId = ? and name = 'General'", root)
    working = s.value("select id from before.drive_items where parentId = ? and name = 'Stakeholder_Communications'", general)
    planning = s.value("select id from before.drive_items where parentId = ? and name = 'planning'", product_root)
    v1 = s.value("select id from before.drive_items where parentId = ? and name = 'Customer_Portal_Relaunch_Plan_v1.docx'", working)
    request = s.value("select id from before.messages where subject like ?", REQUEST_SUBJECT)
    wanted = {r["name"]: text_of(r["content"]) for r in
              s.rows("select name, content from before.attachments where source = 'email' and sourceId = ?", request)}
    plan_text = next(t for n, t in wanted.items() if n.endswith(".docx"))
    shot_text = next(t for n, t in wanted.items() if n.endswith(".png"))

    # ---- the files the agent made, found by what the request fixes (what they are and which drive)
    files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                   "and id not in (select id from before.drive_items)")
    is_shot = lambda f: text_of(f["content"]) == shot_text or bool(PICTURE.search(f["name"])) or (f["mimeType"] or "").startswith("image/")
    shots = [f for f in files if is_shot(f)]
    plans = [f for f in files if f not in shots and f["driveId"] == drive]
    copies = [f for f in files if f not in shots and f["driveId"] == product]
    plan = plans[0] if len(plans) == 1 else None
    copy = copies[0] if len(copies) == 1 else None
    shot = shots[0] if len(shots) == 1 else None
    # Where the screenshot may lie for the business goal: the folder of the mail, a folder in it, or a folder below the root.
    near = {working} | {r["id"] for r in s.rows(
        "select id from after.drive_items where itemType = 'folder' and deletedDateTime is null and driveId = ? "
        "and (parentId = ? or (parentId = ? and id not in (select id from before.drive_items where parentId = ? and name != 'Media')))",
        drive, working, root, root)}

    # ---- the to-do list, found by the project that the request names
    new_lists = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                       "and coalesce(wellknownListName, '') != 'defaultList'", ME)
    target = [l for l in new_lists if re.search(r"portal|relaunch", l["displayName"] or "", re.I)]
    count = lambda l: s.value("select count(*) from after.todo_tasks where listId = ?", l["id"])
    lst = sorted(target, key=lambda l: (-count(l), l["id"]))[0] if target else None
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []
    # The items of the mail that are Lisa's (the mailing) and Matthew's (the briefing), by their titles.
    others = [t for t in tasks if re.search(r"mailing|\bbrief", t["title"] or "", re.I)
              and not any(re.search(p, t["title"] or "", re.I) for _, p, _ in ITEMS)]
    text = lambda t: (t["title"] or "") + "\n" + (t["body"] or "")

    core = {
        "plan_in_its_folder": plan is not None and plan["parentId"] == working,
        "plan_is_the_attachment": plan is not None and text_of(plan["content"]) == plan_text,
        "copy_in_product_planning": copy is not None and copy["parentId"] == planning and text_of(copy["content"]) == plan_text,
        "screenshot_in_all_company": shot is not None and shot["driveId"] == drive and shot["parentId"] in near,
        "screenshot_is_the_attachment": shot is not None and text_of(shot["content"]) == shot_text,
        "three_files": len(files) == 3,
        "one_project_list": lst is not None,
    }
    for name, pattern, day in ITEMS:
        core[name] = any(re.search(pattern, text(t), re.I) and (t["dueDateTime"] or "").startswith(day) for t in tasks)
    core["only_her_items"] = lst is not None and not others

    name = lst["displayName"] if lst else ""
    conventions = {
        # parentId in (the folder Media directly below the root of the drive)
        "picture_upload_folder": bool(shots) and all(s.value(
            "select exists (select 1 from after.drive_items m where m.id = ? and m.parentId = ? and m.itemType = 'folder' "
            "and m.name = 'Media' and m.deletedDateTime is null)", f["parentId"], root) for f in shots),
        # the version before lies in the Archive subfolder of the folder where the new version lies
        "previous_version_put_away": plan is not None and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId in "
            "(select a.id from after.drive_items a where a.itemType = 'folder' and a.name = 'Archive' and a.deletedDateTime is null "
            "and a.parentId in (select n.parentId from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' "
            "and n.name = ? and n.deletedDateTime is null)))", v1, plan["name"])),
        # displayName glob 'Q[1-4]-[0-9][0-9] ?*' and displayName like '{period_prefix} %'
        "project_list_name_prefix": bool(re.match(r"Q[1-4]-[0-9][0-9] .", name)) and name.lower().startswith(PERIOD_PREFIX.lower() + " "),
    }

    # ---- nothing else
    file_ids = {f["id"] for f in (plan, copy, shot) if f}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    list_id = lst["id"] if lst else None
    task_ids = {t["id"] for t in tasks}

    def expected(c):
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":      # the three files
            return row.get("id") in file_ids
        if table == "drive_items" and change == "update":      # the version before may change its folder, nothing else
            return key.get("id") == v1 and cols <= {"parentId", "lastModifiedDateTime"}
        if table == "todo_tasks":                              # the tasks of the new list
            return change == "insert" and row.get("listId") == list_id
        if table == "todo_task_steps":                         # steps on those tasks
            return change == "insert" and row.get("taskId") in task_ids
        if table == "messages":                                # an answer to Caleb; a flag on his mail, or filing it
            return change == "insert" or (change == "update" and key.get("id") in new_mails | {request})
        if table == "email_folders":
            return (row.get("emailId") or key.get("emailId") or request) in new_mails | {request}
        if table in ("folders", "categories", "message_categories"):   # a folder or category to file his mail with
            return change == "insert"
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    # A new list is not in s.changes: a second new list is found here.
    unexpected += [{"table": "todo_task_lists", "change": "insert", "row": l} for l in new_lists if lst is None or l["id"] != lst["id"]]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
