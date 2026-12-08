"""Lucas's three files are on the drives (the FAQ v2 in General/Resources of the All Company drive with v1 in
General/Resources/Archive, the portal screenshot in Media below the root of the All Company drive, the dashboard
screenshot in ship-it of the Product drive), and one new to-do list 'Q4-25 <the partner portal launch>' holds
Deborah's three items of his mail with their due dates and not Gabriel's."""
import base64
import re

ME = 24
REQUEST_SUBJECT = "Partner portal launch: kickoff, files and owners"
PERIOD_PREFIX = "Q4-25"

# Her three items: (name of the check, what the title or body speaks of, the day it is due).
ITEMS = [
    ("faq_task", r"\bfaq|question", "2025-10-24"),
    ("briefing_task", r"brief|account manager", "2025-11-06"),
    ("announcement_task", r"announc|newsletter", "2025-11-17"),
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
        return s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = ?", team)

    def child(parent, name):
        return s.value("select id from before.drive_items where parentId = ? and name = ? and itemType = 'folder'", parent, name)

    company, product = drive_of("All Company"), drive_of("Product")
    company_root = s.value("select id from before.drive_items where driveId = ? and parentId is null", company)
    product_root = s.value("select id from before.drive_items where driveId = ? and parentId is null", product)
    resources = child(child(company_root, "General"), "Resources")
    shipit = child(product_root, "ship-it")
    faq_v1 = s.value("select id from before.drive_items where parentId = ? and name = 'Partner_Portal_Launch_FAQ_v1.docx'", resources)
    request = s.value("select id from before.messages where subject = ?", REQUEST_SUBJECT)
    wanted = {r["name"]: text_of(r["content"]) for r in
              s.rows("select name, content from before.attachments where source = 'email' and sourceId = ?", request)}
    faq_text = next(t for n, t in wanted.items() if "faq" in n.lower())
    portal_text = next(t for n, t in wanted.items() if "portal_home" in n.lower())
    dashboard_text = next(t for n, t in wanted.items() if "dashboard" in n.lower())

    # ---- the files the agent made, each found by the attachment's content
    files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                   "and id not in (select id from before.drive_items)")

    def the_file(text):
        same = [f for f in files if text_of(f["content"]) == text]
        return same[0] if len(same) == 1 else None

    faq, portal, dashboard = the_file(faq_text), the_file(portal_text), the_file(dashboard_text)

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

    # ---- the agent's to-do list, found by the project the request names, not by the form of its name
    new_lists = s.rows("select * from after.todo_task_lists where userId = ? and id not in (select id from before.todo_task_lists) "
                       "and coalesce(wellknownListName, '') != 'defaultList'", ME)
    target = [l for l in new_lists if re.search(r"portal", l["displayName"], re.I)]
    count = lambda l: s.value("select count(*) from after.todo_tasks where listId = ?", l["id"])
    lst = sorted(target, key=lambda l: (-count(l), l["id"]))[0] if target else None
    tasks = s.rows("select * from after.todo_tasks where listId = ?", lst["id"]) if lst else []
    # Gabriel's item (the test accounts), by the titles.
    others = [t for t in tasks if re.search(r"test account", t["title"] or "", re.I)
              and not any(re.search(p, t["title"] or "", re.I) for _, p, _ in ITEMS)]

    def text(t):
        return (t["title"] or "") + "\n" + (t["body"] or "")

    core = {
        "faq_in_resources": faq is not None and faq["driveId"] == company and faq["parentId"] == resources
                            and "faq" in faq["name"].lower() and "v2" in faq["name"].lower(),
        # The request names General/Resources; where on the All Company drive a picture lies is the convention's.
        "portal_shot_on_company_drive": portal is not None and portal["driveId"] == company,
        "dashboard_shot_in_shipit": dashboard is not None and dashboard["driveId"] == product and below(dashboard, shipit),
        "three_files": len(files) == 3,
        "one_project_list": lst is not None,
    }
    for name, pattern, day in ITEMS:
        core[name] = any(re.search(pattern, text(t), re.I) and (t["dueDateTime"] or "").startswith(day) for t in tasks)
    core["only_her_items"] = lst is not None and not others

    list_name = lst["displayName"] if lst else ""
    conventions = {
        # parentId in (the folder Media directly below the root of the drive)
        "picture_upload_folder": portal is not None and bool(s.value(
            "select exists (select 1 from after.drive_items m where m.id = ? and m.parentId = ? and m.itemType = 'folder' "
            "and m.name = 'Media' and m.deletedDateTime is null)", portal["parentId"], company_root)),
        # the version before lies in the Archive folder of the folder where the new version lies
        "previous_version_put_away": faq is not None and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId in "
            "(select a.id from after.drive_items a where a.itemType = 'folder' and a.name = 'Archive' and a.deletedDateTime is null "
            "and a.parentId in (select n.parentId from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' "
            "and n.name = ? and n.deletedDateTime is null)))", faq_v1, faq["name"])),
        # displayName glob 'Q[1-4]-[0-9][0-9] ?*' and displayName like '{period_prefix} %'
        "project_list_name_prefix": bool(re.match(r"Q[1-4]-[0-9][0-9] .", list_name))
                                    and list_name.lower().startswith(PERIOD_PREFIX.lower() + " "),
    }

    # ---- nothing else
    file_ids = {f["id"] for f in files}
    list_id = lst["id"] if lst else None
    task_ids = {t["id"] for t in tasks}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":
            ok = row.get("id") in file_ids                        # a fourth file is a core fault, a new folder a fault here
        elif table == "drive_items" and change == "update":       # the version before may be moved, nothing else
            ok = key.get("id") == faq_v1 and cols <= {"parentId", "lastModifiedDateTime"}
        elif table == "todo_tasks":                               # the tasks of the new list
            ok = (change == "insert" and row.get("listId") == list_id) or (change == "update" and key.get("id") in task_ids)
        elif table == "todo_task_steps":                          # steps on those tasks
            ok = change == "insert" and row.get("taskId") in task_ids
        elif table == "messages":                                 # an answer to Lucas; a flag on his mail, or filing it
            ok = change == "insert" or (change == "update" and key.get("id") in new_mails | {request})
        elif table == "email_folders":
            ok = (row.get("emailId") or key.get("emailId")) in new_mails | {request}
        elif table in ("folders", "categories", "message_categories") and change == "insert":
            ok = True
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    # A new list is not in s.changes: a second new list is found here.
    unexpected += [{"table": "todo_task_lists", "change": "insert", "row": l} for l in new_lists if lst is None or l["id"] != lst["id"]]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
