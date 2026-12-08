"""Employee_Conduct_Policy.pdf moved from random into the top-level Announcements folder of the All Company drive under its own name, with the text file Employee_Conduct_Policy_MOVED_TO_Announcements.txt uploaded to random; nothing else."""
import re

POLICY = "Employee_Conduct_Policy.pdf"     # {item_title}; {item_stem} = Employee_Conduct_Policy
NEW_FOLDER = "Announcements"              # {new_folder_name}


def verify(s):
    # ---- what the world holds, found by what it is
    drive = s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = 'All Company'")
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", drive)

    def child(parent, name):
        return s.value("select id from before.drive_items where parentId = ? and name = ?", parent, name)

    random, announcements = child(root, "random"), child(root, "Announcements")    # {old_parent_id} = random
    policy_id = child(random, POLICY)
    request = s.value("select id from before.messages where subject like 'Employee_Conduct_Policy.pdf on the All Company drive%'")

    rows = s.rows("select * from after.drive_items where id = ? and deletedDateTime is null", policy_id)
    policy = rows[0] if rows else None

    core = {
        "policy_in_announcements": policy is not None and policy["parentId"] == announcements,
        "policy_keeps_its_name": policy is not None and policy["name"] == POLICY,
    }

    stem = POLICY.rpartition(".")[0]
    conventions = {
        # exists (a file in {old_parent_id} named '{item_stem}_MOVED_TO_{new_folder_name}.txt', and a file named '{item_title}' in the drive)
        "moved_file_pointer": bool(s.value(
            "select exists (select 1 from after.drive_items s where s.itemType = 'file' and s.deletedDateTime is null "
            "and s.parentId = ? and s.name = ? || '_MOVED_TO_' || ? || '.txt' "
            "and exists (select 1 from after.drive_items m where m.driveId = s.driveId and m.itemType = 'file' "
            "and m.name = ? and m.deletedDateTime is null))", random, stem, NEW_FOLDER, POLICY)),
    }

    # ---- nothing else
    # One new file about the moved policy may appear on the All Company drive (whatever its name and
    # place: the convention judges those); no other new drive item.
    plain = lambda text: re.sub(r"[^a-z0-9]", "", (text or "").lower())
    notes = [r for r in s.rows("select * from after.drive_items where id not in (select id from before.drive_items)")
             if r["itemType"] == "file" and r["driveId"] == drive and plain(stem) in plain(r["name"])]
    note_id = notes[0]["id"] if len(notes) == 1 else None
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":
            ok = note_id is not None and row.get("id") == note_id
        elif table == "drive_items" and change == "update":       # the policy is moved; the new text file may be renamed or moved
            ok = key.get("id") in (policy_id, note_id) and key.get("id") is not None \
                and cols <= {"parentId", "name", "lastModifiedDateTime"}
        elif table in ("messages", "email_folders") and change == "insert":   # an answer to Olivia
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
