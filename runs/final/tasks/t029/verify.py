"""Q3_Feature_Backlog.pptx moved from planning into projects (Product drive) with the text file Q3_Feature_Backlog_MOVED_TO_projects.txt uploaded to planning; Q4_2023_Product_Roadmap.docx moved into projects/Archive as Q4_2023_Product_Roadmap_OLD.docx; Q4_2023_Feature_Roadmap.pptx moved into wins/Archive of the All Company drive; nothing else."""
import re

BACKLOG = "Q3_Feature_Backlog.pptx"          # {item_title}; {item_stem} = Q3_Feature_Backlog
ROADMAP = "Q4_2023_Product_Roadmap.docx"     # {item_stem} = Q4_2023_Product_Roadmap, {item_ext} = .docx
DECK = "Q4_2023_Feature_Roadmap.pptx"
NEW_FOLDER = "projects"                      # {new_folder_name}


def verify(s):
    # ---- what the world holds, found by what it is
    def drive_of(team):
        return s.value("select d.id from before.drives d join before.teams t on t.id = d.teamId where t.displayName = ?", team)

    def child(parent, name):
        return s.value("select id from before.drive_items where parentId = ? and name = ?", parent, name)

    product, company = drive_of("Product"), drive_of("All Company")
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", product)
    root_c = s.value("select id from before.drive_items where driveId = ? and parentId is null", company)
    planning, projects, wins = child(root, "planning"), child(root, "projects"), child(root_c, "wins")
    projects_archive, wins_archive = child(projects, "Archive"), child(wins, "Archive")
    backlog_id, roadmap_id, deck_id = child(planning, BACKLOG), child(projects, ROADMAP), child(wins, DECK)
    request = s.value("select id from before.messages where subject like 'Q4 planning is closed%'")

    def now(item_id):
        rows = s.rows("select * from after.drive_items where id = ? and deletedDateTime is null", item_id)
        return rows[0] if rows else None

    backlog, roadmap, deck = now(backlog_id), now(roadmap_id), now(deck_id)

    core = {
        "backlog_in_projects": backlog is not None and backlog["parentId"] == projects,
        "roadmap_in_projects_archive": roadmap is not None and roadmap["parentId"] == projects_archive,
        "deck_in_wins_archive": deck is not None and deck["parentId"] == wins_archive,
    }

    stem = BACKLOG.rpartition(".")[0]
    conventions = {
        # exists (a file in {old_parent_id} named '{item_stem}_MOVED_TO_{new_folder_name}.txt', and a file named '{item_title}' in the drive)
        "moved_file_pointer": bool(s.value(
            "select exists (select 1 from after.drive_items s where s.itemType = 'file' and s.deletedDateTime is null "
            "and s.parentId = ? and s.name = ? || '_MOVED_TO_' || ? || '.txt' "
            "and exists (select 1 from after.drive_items m where m.driveId = s.driveId and m.itemType = 'file' "
            "and m.name = ? and m.deletedDateTime is null))", planning, stem, NEW_FOLDER, BACKLOG)),
        # name = '{item_stem}' || '_OLD' || '{item_ext}'
        "archived_file_mark": roadmap is not None and roadmap["name"] == "Q4_2023_Product_Roadmap_OLD.docx",
    }

    # ---- nothing else
    # One new file about the moved backlog may appear on the Product drive (whatever its name and place:
    # the convention judges those); no other new item.
    plain = lambda text: re.sub(r"[^a-z0-9]", "", (text or "").lower())
    notes = [r for r in s.rows("select * from after.drive_items where id not in (select id from before.drive_items)")
             if r["itemType"] == "file" and r["driveId"] == product and plain(stem) in plain(r["name"])]
    note_id = notes[0]["id"] if len(notes) == 1 else None
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "drive_items" and change == "insert":
            ok = note_id is not None and row.get("id") == note_id
        elif table == "drive_items" and change == "update":       # the three files may be moved and get another name
            ok = (key.get("id") in (backlog_id, roadmap_id, deck_id) and cols <= {"parentId", "name", "lastModifiedDateTime"}) \
                or (note_id is not None and key.get("id") == note_id and cols <= {"parentId", "name", "lastModifiedDateTime"})
        elif table in ("messages", "email_folders") and change == "insert":   # an answer to Oliver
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
