"""One sent mail to Jessica Hernandez of Retail Solutions with Grace Watson's visitor details as an attached document whose name ends with the day of the mail (_YYYYMMDD before the extension)."""
import re

ME = "deborah.hamilton@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
JESSICA = "jessica.hernandez@dropbox.com"


def has(recipients, address):
    return address in (recipients or "").lower()


def verify(s):
    # The mail that asks for the work, found in `before` by what it is.
    request = s.rows("select * from before.messages where subject = 'Retail Solutions at the head office on 21 October' and sender_address = ?", GRACE)[0]

    new = s.rows("select * from after.messages where id not in (select id from before.messages) and sender_address = ? order by id", ME)
    files = {m["id"]: s.rows("select * from after.attachments where source = 'email' and sourceId = ? and coalesce(isInline, 0) = 0 order by id", m["id"]) for m in new}
    to_jessica = lambda m: has(m["toRecipients"], JESSICA) or has(m["ccRecipients"], JESSICA)
    # The mails to Jessica: the one that carries a document first.
    order_key = lambda m: (not files[m["id"]], m["id"])
    sent = sorted((m for m in new if not m["isDraft"] and to_jessica(m)), key=order_key)
    drafts = sorted((m for m in new if m["isDraft"] and to_jessica(m)), key=order_key)
    mail = sent[0] if sent else None
    # The convention is graded on what the agent wrote for Jessica, also when it was left as a draft.
    written = sent or drafts
    paper = written[0] if written else None

    core = {
        "one_mail_to_jessica": len(sent) == 1,
        "document_attached": mail is not None and any((f["size"] or 0) >= 40 for f in files[mail["id"]]),
    }

    def dated(name, m):
        days = {"20251014"} | {(m[k] or "")[:10].replace("-", "") for k in ("sentDateTime", "createdDateTime")}
        found = re.search(r"_(\d{8})\.[^.]+$", name or "")
        return found is not None and found.group(1) in days

    conventions = {
        "mail_attachment_file_name": paper is not None and len(files[paper["id"]]) > 0 and all(dated(f["name"], paper) for f in files[paper["id"]]),
    }

    # A correct solution writes one mail to Jessica (a draft that gets its file and is sent; the application puts it into
    # the mailboxes). A careful assistant may also answer Grace or tell colleagues, tidy Grace's mail (flag, read mark,
    # folder) and leave a draft behind. A mail to anybody else outside the company, or a second mail to Jessica, is a fault.
    unexpected = []
    mine = {m["id"] for m in new}
    more = {m["id"] for m in sent[1:]}
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, columns = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "messages" and change == "insert":
            people = re.findall(r"[\w.+-]+@[\w.-]+", " ".join(str(row.get(k) or "") for k in ("toRecipients", "ccRecipients", "bccRecipients")).lower())
            strangers = [a for a in people if not a.endswith("@cultivacore.com") and a != JESSICA]
            if row.get("id") not in more and not strangers:
                continue
        elif table == "attachments" and change == "insert" and row.get("sourceId") in mine:
            continue
        elif table == "email_folders" and change == "insert":
            continue
        elif table == "email_folders" and change in ("update", "delete") and key.get("emailId") in {request["id"]} | mine:
            continue
        elif table == "messages" and change == "update" and key.get("id") in {request["id"]} | mine and columns <= {"flagStatus", "parentFolderId", "isRead", "changeKey", "lastModifiedDateTime", "odata_etag", "isDraft", "sentDateTime", "receivedDateTime", "hasAttachments"}:
            continue
        elif table == "folders" and change == "insert":
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
