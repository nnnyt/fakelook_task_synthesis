"""One new mail folder '05 Lantern' of Deborah that holds the eleven mails Olivia lists: her own mail, Caleb's plan, Mark's budget note and the eight answers of last week's onboarding thread."""

ME = 24
FOLDER = "05 Lantern"            # the check of project_mail_folder_name with next_number = 05, project_name = Lantern
THREAD = "Onboarding New Product Manager for Feature Enhancements"
LISTED = [("olivia.anderson@cultivacore.com", "Lantern is official"),
          ("caleb.murphy@cultivacore.com", "Lantern - interview plan, first draft"),
          ("mark.alexander@cultivacore.com", "Budget for the onboarding study")]


def verify(s):
    inbox = s.value("select id from before.folders where userId = ? and displayName = 'Inbox'", ME)
    sent = s.value("select id from before.folders where userId = ? and displayName = 'Sent Items'", ME)
    # The mails of the request, found by what they are in `before`.
    required = set()
    for sender, subject in LISTED:
        required |= {r["id"] for r in s.rows("select id from before.messages where sender_address = ? and subject = ?", sender, subject)}
    thread = s.rows("select m.id, ef.folderId from before.messages m join before.email_folders ef on ef.emailId = m.id "
                    "where ef.userId = ? and m.subject = ? and ef.folderId in (?, ?)", ME, THREAD, inbox, sent)
    required |= {r["id"] for r in thread if r["folderId"] == inbox}       # the answers she received
    optional = {r["id"] for r in thread if r["folderId"] == sent}         # her own two mails of the thread

    def places(mail):
        return {r["folderId"] for r in s.rows("select folderId from after.email_folders where userId = ? and emailId = ?", ME, mail)}

    # The agent's folder, found by what the request fixes (a new folder of hers for Lantern), not by its form.
    new = s.rows("select * from after.folders where userId = ? and id not in (select id from before.folders)", ME)
    lantern = [f for f in new if "lantern" in f["displayName"].lower()]
    lantern.sort(key=lambda f: -sum(places(m) == {f["id"]} for m in required))
    folder = lantern[0] if lantern else None
    fid = folder["id"] if folder else None

    core = {
        "one_folder_for_lantern": len(new) == 1 and folder is not None,
        "listed_mails_moved": folder is not None and len(required) == 11 and all(places(m) == {fid} for m in required),
    }
    conventions = {
        "project_mail_folder_name": folder is not None and folder["displayName"].strip() == FOLDER,
    }

    # A correct solution makes the folder and moves the listed mails (her own mails of the thread may go along);
    # it may answer Olivia or tell people by mail, and flag or mark the listed mails. Anything else is not the work.
    named = required | optional
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row = c.get("row") or c.get("key") or {}
        if table == "folders" and change == "insert" and row.get("id") == fid:
            continue
        if table == "messages" and change == "insert":
            continue
        if table == "messages" and change == "update" and (c["key"].get("id") in named or c["key"].get("id") in new_mails):
            continue
        if table == "email_folders" and (row.get("emailId") in new_mails or (row.get("emailId") in named and row.get("userId") == ME)):
            continue
        unexpected.append(c)
    for m in sorted(optional):
        if places(m) not in ({sent}, {fid}):
            unexpected.append(f"her own mail {m} of the thread is neither in Sent Items nor in the project's folder")
    for m in sorted(required):
        if not places(m):
            unexpected.append(f"the listed mail {m} is in none of her folders any more")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
