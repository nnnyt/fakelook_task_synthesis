"""A channel for Healthcare Solutions in the All Company team, the kickoff notes of Stephanie's mail in General/Meetings and the proposal v3 of her mail in General/Stakeholder_Communications of the All Company drive; the channel is 'shared', the notes' name starts with 2025-10-13_, and the proposal v2 lies in Previous_Versions."""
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
    team = s.value("select id from before.teams where displayName = 'All Company'")
    drive = s.value("select id from before.drives where teamId = ?", team)
    root = s.value("select id from before.drive_items where driveId = ? and parentId is null", drive)
    general = s.value("select id from before.drive_items where driveId = ? and parentId = ? and name = 'General'", drive, root)
    meetings = s.value("select id from before.drive_items where parentId = ? and name = 'Meetings'", general)
    working = s.value("select id from before.drive_items where parentId = ? and name = 'Stakeholder_Communications'", general)
    superseded = s.value("select id from before.drive_items where driveId = ? and parentId = ? and name = 'Previous_Versions'", drive, root)
    v2 = s.value("select id from before.drive_items where parentId = ? and name = 'Healthcare_Solutions_Partnership_Proposal_v2.docx'", working)
    request = s.value("select id from before.messages where subject like 'Healthcare Solutions kickoff: three things%'")
    wanted = {r["name"]: text_of(r["content"]) for r in
              s.rows("select name, content from before.attachments where source = 'email' and sourceId = ?", request)}
    notes_text = next(t for n, t in wanted.items() if "Notes" in n)
    proposal_text = next(t for n, t in wanted.items() if "Proposal" in n)

    # ---- what the agent made, found by what the request fixes
    channels = s.rows("select * from after.channels where id not in (select id from before.channels)")
    about = [c for c in channels if "healthcare" in ((c["displayName"] or "") + " " + (c["description"] or "")).lower()]
    channel = about[0] if len(about) == 1 else None
    files = s.rows("select * from after.drive_items where itemType = 'file' and deletedDateTime is null "
                   "and id not in (select id from before.drive_items)")
    proposals = [f for f in files if "proposal" in f["name"].lower()]
    notes = [f for f in files if f not in proposals]      # the other new file, whatever it is called
    note = notes[0] if len(notes) == 1 else None
    proposal = proposals[0] if len(proposals) == 1 else None

    core = {
        "one_channel_in_all_company": len(channels) == 1 and channel is not None and channel["teamId"] == team,
        "notes_in_meetings_folder": note is not None and note["driveId"] == drive and note["parentId"] == meetings,
        "notes_are_the_attachment": note is not None and text_of(note["content"]) == notes_text,
        "proposal_in_its_folder": proposal is not None and proposal["driveId"] == drive and proposal["parentId"] == working
                                  and "v3" in proposal["name"].lower(),
        "proposal_is_the_attachment": proposal is not None and text_of(proposal["content"]) == proposal_text,
        "two_files": len(files) == 2,
    }
    conventions = {
        # membershipType = 'shared'
        "partner_channel_membership": bool(about) and all(c["membershipType"] == "shared" for c in about),
        # name glob '{meeting_date_iso}_?*.?*'
        "meeting_notes_file_name": note is not None and bool(s.value("select ? glob ?", note["name"], MEETING_DAY + "_?*.?*")),
        # the version before lies in the drive's folder for them, and the new version is there
        "previous_version_put_away": proposal is not None and bool(s.value(
            "select exists (select 1 from after.drive_items o where o.id = ? and o.deletedDateTime is null and o.parentId = ? "
            "and exists (select 1 from after.drive_items n where n.driveId = o.driveId and n.itemType = 'file' "
            "and n.name = ? and n.deletedDateTime is null))", v2, superseded, proposal["name"])),
    }

    # ---- nothing else
    new_channel_ids = {c["id"] for c in channels}
    channel_folders = {c["filesFolderId"] for c in channels}
    file_ids = {f["id"] for f in files}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "channels" and change == "insert":
            ok = True                                             # a second channel is a core fault
        elif table == "drive_items" and change == "insert":
            ok = row.get("id") in file_ids or row.get("id") in channel_folders
        elif table == "drive_items" and change == "update":       # the version before may be moved, nothing else
            ok = key.get("id") == v2 and cols <= {"parentId", "lastModifiedDateTime"}
        elif table == "channel_messages" and change == "insert":  # a first word in the new channel
            ok = row.get("channelId") in new_channel_ids
        elif table == "followed_threads" and change == "insert":
            ok = True
        elif table in ("messages", "email_folders") and change == "insert":   # an answer to Stephanie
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
