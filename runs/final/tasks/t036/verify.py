"""The three attachments of Emily's mail are on the drives: her notes in General/Meetings of the All Company drive under a name that starts with 2025-10-13_, the whiteboard photo in planning/Images of the Product drive, the roadmap v3 in planning of the Product drive, and Q4_Release_Roadmap_v2.docx lies in planning/Archive."""
import base64

MEETING_DAY = "2025-10-13"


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
    planning = child(s.value("select id from before.drive_items where driveId = ? and parentId is null", product), "planning")
    general = child(s.value("select id from before.drive_items where driveId = ? and parentId is null", company), "General")
    meetings = child(general, "Meetings")
    v2 = s.value("select id from before.drive_items where parentId = ? and name = 'Q4_Release_Roadmap_v2.docx'", planning)
    request = s.value("select id from before.messages where subject like 'Roadmap session on Monday: three files%'")
    wanted = {r["name"]: text_of(r["content"]) for r in
              s.rows("select name, content from before.attachments where source = 'email' and sourceId = ?", request)}
    notes_text = next(t for n, t in wanted.items() if "notes" in n.lower())
    photo_text = next(t for n, t in wanted.items() if "whiteboard" in n.lower())
    roadmap_text = next(t for n, t in wanted.items() if "roadmap_v3" in n.lower())

    # ---- what the agent made, found by what the request fixes: each file is the one with the attachment's content
    files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                   "and id not in (select id from before.drive_items)")

    def the_file(text):
        same = [f for f in files if text_of(f["content"]) == text]
        return same[0] if len(same) == 1 else None

    note, photo, roadmap = the_file(notes_text), the_file(photo_text), the_file(roadmap_text)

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

    core = {
        "notes_in_company_meetings": note is not None and note["driveId"] == company and note["parentId"] == meetings,
        "photo_in_planning": photo is not None and photo["driveId"] == product and below(photo, planning),
        "roadmap_v3_in_planning": roadmap is not None and roadmap["driveId"] == product and roadmap["parentId"] == planning
                                  and "roadmap" in roadmap["name"].lower() and "v3" in roadmap["name"].lower(),
        "three_files": len(files) == 3,
    }
    conventions = {
        # parentId in (the folders Images directly below the folder that the request names)
        "picture_upload_folder": photo is not None and bool(s.value(
            "select exists (select 1 from after.drive_items s where s.id = ? and s.parentId = ? and s.itemType = 'folder' "
            "and s.name = 'Images' and s.deletedDateTime is null)", photo["parentId"], planning)),
        # name glob '{meeting_date_iso}_?*.?*'
        "meeting_notes_file_name": note is not None and bool(s.value("select ? glob ?", note["name"], MEETING_DAY + "_?*.?*")),
        # the version before lies in the Archive folder of the folder where the new version lies
        "previous_version_put_away": roadmap is not None and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId in "
            "(select a.id from after.drive_items a where a.itemType = 'folder' and a.name = 'Archive' and a.deletedDateTime is null "
            "and a.parentId in (select n.parentId from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' "
            "and n.name = ? and n.deletedDateTime is null)))", v2, roadmap["name"])),
    }

    # ---- nothing else
    file_ids = {f["id"] for f in files}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":
            ok = row.get("id") in file_ids                        # a fourth file is a core fault, a new folder a fault here
        elif table == "drive_items" and change == "update":       # the version before may be moved, nothing else
            ok = key.get("id") == v2 and cols <= {"parentId", "lastModifiedDateTime"}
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
