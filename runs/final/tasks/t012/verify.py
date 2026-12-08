"""One new folder for the Website Relaunch in General of the All Company drive, and the old Website_Revamp_Project_Plan.pdf moved from wins/Documents into wins/Archive; the folder's name starts with 07_ and the file is now called ARCHIVED_Website_Revamp_Project_Plan.pdf."""
import re

PLAN = "Website_Revamp_Project_Plan.pdf"
NEXT_NO = "07"


def verify(s):
    # ---- what the world holds, found by what it is
    drive = s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = 'All Company'")
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", drive)
    general = s.value("select id from before.drive_items where parentId = ? and name = 'General'", root)
    wins = s.value("select id from before.drive_items where parentId = ? and name = 'wins'", root)
    documents = s.value("select id from before.drive_items where parentId = ? and name = 'Documents'", wins)
    archive = s.value("select id from before.drive_items where parentId = ? and name = 'Archive'", wins)
    plan_id = s.value("select id from before.drive_items where parentId = ? and name = ?", documents, PLAN)
    request = s.value("select id from before.messages where subject like 'Website Relaunch: project folder%'")

    # ---- what the agent made, found by what the request fixes
    new = s.rows("select * from after.drive_items where deletedDateTime is null and id not in (select id from before.drive_items)")
    about = [f for f in new if f["itemType"] == "folder"
             and all(word in re.sub(r"[^a-z]", "", f["name"].lower()) for word in ("website", "relaunch"))]
    folder = about[0] if len(about) == 1 else None
    plan = s.rows("select * from after.drive_items where id = ?", plan_id)
    plan = plan[0] if plan else None

    core = {
        "one_project_folder": folder is not None,
        "folder_in_general": folder is not None and folder["driveId"] == drive and folder["parentId"] == general,
        "plan_in_wins_archive": plan is not None and plan["deletedDateTime"] is None and plan["parentId"] == archive,
    }
    conventions = {
        # name glob '{next_no}_?*'
        "project_folder_running_number": folder is not None and bool(s.value("select ? glob ?", folder["name"], NEXT_NO + "_?*")),
        # name = 'ARCHIVED_' || '{item_name}'
        "archived_file_mark": plan is not None and plan["deletedDateTime"] is None and plan["name"] == "ARCHIVED_" + PLAN,
    }

    # ---- nothing else
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":         # the project folder and nothing beside it
            ok = folder is not None and row.get("id") == folder["id"]
        elif table == "drive_items" and change == "update":       # the old plan may be moved and get another name
            ok = key.get("id") == plan_id and cols <= {"parentId", "name", "lastModifiedDateTime"}
        elif table in ("messages", "email_folders") and change == "insert":   # an answer to Caleb
            ok = True
        elif table == "messages" and change == "update":          # tidying the mail that asked
            ok = key.get("id") == request or key.get("id") in new_mails
        elif table == "email_folders" and change in ("update", "delete"):
            ok = key.get("messageId", request) == request or key.get("messageId") in new_mails
        elif table in ("folders", "categories", "message_categories") and change == "insert":
            ok = True
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
