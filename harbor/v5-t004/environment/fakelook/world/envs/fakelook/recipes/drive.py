"""Recipes of the drive area: past files and folders, written the way the application stores them.

Every team has one drive (all nine are named "Documents"), so a drive is named here by its
team: "Product", "All Company". A folder is named by its path from the root of the drive:
"General/Meetings"; "" is the root.
"""
import base64
import mimetypes

_MIME = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".csv": "text/csv",
    ".json": "application/json",
    ".py": "text/x-python",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".txt": "text/plain",
    ".md": "text/markdown",
}


def _drive(w, drive):
    rows = w.q("select d.id, t.displayName team from drives d join teams t on t.id = d.teamId")
    for r in rows:
        if str(drive) == r["team"] or str(drive) == str(r["id"]):
            return r["id"]
    raise ValueError(f"no drive of a team named {drive!r}; the drives belong to the teams {sorted(r['team'] for r in rows)}")


def _folder(w, drive_id, path):
    """The id of the folder at `path` ('General/Meetings', '' for the root) in the drive."""
    cur = w.one("select id from drive_items where driveId = ? and parentId is null and itemType = 'folder'", drive_id)["id"]
    done = []
    for part in [p for p in str(path or "").strip("/").split("/") if p]:
        rows = w.q("select id, name, itemType, deletedDateTime from drive_items where driveId = ? and parentId = ?", drive_id, cur)
        hit = [r for r in rows if r["name"] == part and r["itemType"] == "folder" and r["deletedDateTime"] is None]
        if not hit:
            here = "/".join(done) or "the root"
            raise ValueError(f"no folder {part!r} in {here} of this drive; the folders there are "
                             f"{sorted(r['name'] for r in rows if r['itemType'] == 'folder' and r['deletedDateTime'] is None)}")
        cur = hit[0]["id"]
        done.append(part)
    return cur


def _author(w, author):
    if author is None:
        return str(w.me["id"]), w.me["name"]
    rows = w.q("select id, displayName from users where lower(email) = lower(?)", author)
    if not rows:
        raise ValueError(f"no user with the mail address {author!r}; e.g. {w.me['email']}")
    return str(rows[0]["id"]), rows[0]["displayName"]


def _item(w, drive, folder, name, item_type, author, created, modified, columns):
    if not name or "/" in name:
        raise ValueError(f"the name {name!r} must not be empty or contain '/'")
    drive_id = _drive(w, drive)
    parent = _folder(w, drive_id, folder)
    if w.q("select 1 from drive_items where driveId = ? and parentId = ? and name = ?", drive_id, parent, name):
        raise ValueError(f"{folder or 'the root'!r} of the drive {drive!r} already has an item named {name!r} "
                         f"(a deleted item keeps its name too); names are unique in a folder")
    uid, display = _author(w, author)
    created = w.iso(created or w.today)
    modified = w.iso(modified) if modified else created
    row = dict(name=name, driveId=drive_id, parentId=parent, itemType=item_type, size=0,
               createdDateTime=created, lastModifiedDateTime=modified,
               createdByUserId=uid, createdByDisplayName=display)
    row.update(columns)
    return w.insert("drive_items", **row)


def add_folder(w, drive, folder, name, author=None, created=None, modified=None, **columns):
    """A folder in a team's drive: one row of drive_items with itemType 'folder'.

    drive: the name of the team that owns the drive ('Product', 'All Company'; every drive
    itself is named 'Documents'). folder: the path of the parent folder from the root of the
    drive, 'General/Meetings'; '' is the root. It must exist (make it with add_folder first).
    name: the name of the new folder; no other item of the parent may have it.
    author: the mail address of an existing user; the default is the logged-in user.
    get_drive_item shows the author as createdBy and as lastModifiedBy.
    created, modified: UTC, '2025-09-30 14:05'; created defaults to the application's date,
    modified to created.
    columns: any column of drive_items (deletedDateTime, ...).
    The tools show the folder when the logged-in user is a member of the drive's team
    (Product and All Company in the base database) and deletedDateTime is empty:
    list_drive_items on the parent folder lists it, folders first and then by name.
    Returns the id of the folder.
    """
    return _item(w, drive, folder, name, "folder", author, created, modified, columns)


def add_file(w, drive, folder, name, content="", mime=None, author=None, created=None, modified=None, **columns):
    """A file in a team's drive: one row of drive_items with itemType 'file'.

    drive: the name of the team that owns the drive ('Product', 'All Company'). folder: the
    path of the folder from the root of the drive, 'General/Meetings'; '' is the root. It
    must exist. name: the file name with its extension; no other item of the folder may
    have it. content: the text (or bytes) of the file; it is stored base64-encoded and its
    length in bytes becomes the size. No tool returns the content of a file, so a solving
    agent sees only the name, size, type, times, author and folder.
    mime: the MIME type; the default is taken from the extension of the name
    ('application/octet-stream' when unknown, as the upload tool stores without contentType).
    author: the mail address of an existing user; the default is the logged-in user.
    get_drive_item shows the author as createdBy and as lastModifiedBy.
    created, modified: UTC, '2025-09-30 14:05'; created defaults to the application's date,
    modified to created.
    columns: any column of drive_items (size, deletedDateTime, ...).
    The tools show the file when the logged-in user is a member of the drive's team
    (Product and All Company in the base database) and deletedDateTime is empty:
    list_drive_items on its folder lists it (folders first, then by name), get_drive_item
    returns it by id.
    Returns the id of the file.
    """
    data = content if isinstance(content, bytes) else str(content).encode("utf-8")
    if mime is None:
        ext = name[name.rfind("."):].lower() if "." in name else ""
        mime = _MIME.get(ext) or mimetypes.guess_type(name)[0] or "application/octet-stream"
    row = dict(mimeType=mime, size=len(data), content=base64.b64encode(data).decode("ascii"))
    row.update(columns)
    return _item(w, drive, folder, name, "file", author, created, modified, row)
