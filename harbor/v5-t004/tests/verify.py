"""Budget_Forecast_2023.csv and Team_Meeting_Agenda_2023.docx are moved from the top of Announcements (All Company drive) into Announcements/Archive, each under the name zz_<old name>, and nothing else in the drive changes."""

DRIVE = 9
WANTED = {"budget": "Budget_Forecast_2023.csv", "agenda": "Team_Meeting_Agenda_2023.docx"}


def verify(s):
    # The folders and the two files, found in `before` by what they are.
    ann = s.value("select id from before.drive_items where driveId = ? and name = 'Announcements' "
                  "and parentId = (select id from before.drive_items where driveId = ? and parentId is null)", DRIVE, DRIVE)
    archive = s.value("select id from before.drive_items where parentId = ? and name = 'Archive' and itemType = 'folder'", ann)
    core, marked, ids = {}, {}, set()
    for key, old in WANTED.items():
        fid = s.value("select id from before.drive_items where parentId = ? and name = ?", ann, old)
        ids.add(fid)
        rows = s.rows("select name, parentId, deletedDateTime from after.drive_items where id = ?", fid)
        f = rows[0] if rows else None
        stem = old.rsplit(".", 1)[0].lower()
        # The business goal: the file itself, not deleted, is now in the archive of Announcements. Its
        # name is matched loosely here (the old name's stem is still in it); the convention decides the rest.
        core[f"{key}_in_archive"] = bool(f) and f["parentId"] == archive and not f["deletedDateTime"] and stem in f["name"].lower()
        marked[key] = bool(f) and f["parentId"] == archive and f["name"] == "zz_" + old
    conventions = {"archived_file_mark": all(marked.values())}

    def allowed(c):
        # The work itself: the two files get a new folder (and, with the convention, a new name).
        if c["table"] == "drive_items" and c["change"] == "update":
            return c["key"].get("id") in ids and set(c["columns"]) <= {"name", "parentId", "lastModifiedDateTime"}
        # An answer to Owen (sent or left as a draft) is no fault: a mail and its folder rows.
        return (c["table"], c["change"]) in {("messages", "insert"), ("email_folders", "insert")}

    unexpected = [c for c in s.changes if not allowed(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
