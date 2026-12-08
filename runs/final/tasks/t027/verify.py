"""A folder for release 4.3 in ship-it and a folder for the Offline Sync project in projects of the Product drive, and the notes attached to Emily's mail in General/Meetings of the All Company drive; the release folder holds a README.txt, the project folder's name starts with 2025-05_, and the notes' name ends with _20251010 before the extension."""
import base64
import re

START_YEAR, NEXT_NO = "2025", "05"
MEETING_DAY = "20251010"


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

    product, company = drive_of("Product"), drive_of("All Company")
    product_root = s.value("select id from before.drive_items where driveId = ? and parentId is null", product)
    company_root = s.value("select id from before.drive_items where driveId = ? and parentId is null", company)
    ship_it, projects = child(product_root, "ship-it"), child(product_root, "projects")
    meetings = child(child(company_root, "General"), "Meetings")
    request = s.value("select id from before.messages where subject like 'After Friday''s go/no-go for 4.3%'")
    notes_text = text_of(s.value("select content from before.attachments where source = 'email' and sourceId = ?", request))

    # ---- what the agent made, found by what the request fixes
    new = s.rows("select * from after.drive_items where deletedDateTime is null and id not in (select id from before.drive_items)")
    folders = [i for i in new if i["itemType"] == "folder"]
    files = [i for i in new if i["itemType"] == "file"]
    project_folders = [f for f in folders
                       if all(word in re.sub(r"[^a-z]", "", f["name"].lower()) for word in ("offline", "sync"))]
    release_folders = [f for f in folders if f not in project_folders and re.search(r"4[._ -]?3", f["name"])]
    project = project_folders[0] if len(project_folders) == 1 else None
    release = release_folders[0] if len(release_folders) == 1 else None
    # The notes: the new file with the text of the attachment, or the new file in the All Company drive.
    note_files = [f for f in files if f["driveId"] == company or text_of(f["content"]) == notes_text]
    note = note_files[0] if len(note_files) == 1 else None

    core = {
        "release_folder_in_ship_it": release is not None and release["driveId"] == product and release["parentId"] == ship_it,
        "project_folder_in_projects": project is not None and project["driveId"] == product and project["parentId"] == projects,
        "notes_in_meetings_folder": note is not None and note["driveId"] == company and note["parentId"] == meetings,
        "notes_are_the_attachment": note is not None and text_of(note["content"]) == notes_text,
    }
    conventions = {
        # exists (a file named README.txt, not deleted, directly in a folder named {item_title})
        "release_folder_starter_file": release is not None and bool(s.value(
            "select exists (select 1 from after.drive_items f where f.itemType = 'file' and f.deletedDateTime is null "
            "and f.name = 'README.txt' and f.parentId in (select p.id from after.drive_items p where p.itemType = 'folder' "
            "and p.name = ? and p.deletedDateTime is null and p.id = ?))", release["name"], release["id"])),
        # name glob '{start_year}-{next_no}_?*'
        "project_folder_running_number": project is not None and bool(
            s.value("select ? glob ?", project["name"], f"{START_YEAR}-{NEXT_NO}_?*")),
        # name glob '?*_{meeting_date_compact}.?*'
        "meeting_notes_file_name": note is not None and bool(s.value("select ? glob ?", note["name"], f"?*_{MEETING_DAY}.?*")),
    }

    # ---- nothing else
    # The first file of the release folder may be there under any spelling of its name; the convention asks for the exact one.
    allowed = {i["id"] for i in (release, project, note) if i is not None}
    if release is not None:
        allowed |= {f["id"] for f in files if f["parentId"] == release["id"] and f["name"].lower().startswith("readme")}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":
            ok = row.get("id") in allowed
        elif table in ("messages", "email_folders") and change == "insert":   # an answer to Emily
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
