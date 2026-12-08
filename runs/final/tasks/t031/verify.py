"""Deborah's approval sent to William Fernandez, and Brenda Simmons answered with the payment plan as an attached document and with Lisa Lewis's mail address as the contact for the migration."""
import re

ME = "deborah.hamilton@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"
BRENDA = "brenda.simmons@ibm.com"
LISA = "lisa.lewis@cultivacore.com"
KEEPER = "ethan.bryant@cultivacore.com"


def has(recipients, address):
    return address in (recipients or "").lower()


def own_text(m):
    """What the agent wrote: a reply stores the quoted original after a rule."""
    return re.split(r"<hr", m["body_content"] or "", maxsplit=1)[0].lower()


def verify(s):
    # The two mails that ask for the work, found in `before` by what they are.
    request = s.rows("select * from before.messages where subject = 'For approval: payment plan for the Cloud Services renewal 2026' and sender_address = ?", WILLIAM)[0]
    order = s.rows("select * from before.messages where subject = 'Usability sandbox 2026: two things for the order' and sender_address = ?", BRENDA)[0]

    new = s.rows("select * from after.messages where id not in (select id from before.messages) and sender_address = ? order by id", ME)
    files = {m["id"]: s.rows("select * from after.attachments where source = 'email' and sourceId = ? and coalesce(isInline, 0) = 0 order by id", m["id"]) for m in new}
    sent = [m for m in new if not m["isDraft"]]
    drafts = [m for m in new if m["isDraft"]]

    to_william = sorted((m for m in sent if has(m["toRecipients"], WILLIAM)), key=lambda m: str(m["conversationId"]) != str(request["conversationId"]))
    # The answers to Brenda: the one that carries a document first, then the one in her thread.
    order_key = lambda m: (not files[m["id"]], str(m["conversationId"]) != str(order["conversationId"]), m["id"])
    sent_brenda = sorted((m for m in sent if has(m["toRecipients"], BRENDA)), key=order_key)
    draft_brenda = sorted((m for m in drafts if has(m["toRecipients"], BRENDA)), key=order_key)
    answer = sent_brenda[0] if sent_brenda else None
    # The conventions are graded on what the agent wrote for Brenda, also when it was left as a draft.
    written = sent_brenda or draft_brenda
    paper = written[0] if written else None
    in_thread = [m for m in written if str(m["conversationId"]) == str(order["conversationId"])]
    reply = in_thread[0] if in_thread else paper

    core = {
        "william_answered": bool(to_william) and len(own_text(to_william[0]).strip()) > 0,
        "brenda_answered": answer is not None,
        "plan_attached": answer is not None and any((f["size"] or 0) >= 40 for f in files[answer["id"]]),
        "contact_given": any(LISA in own_text(m) or has(m["toRecipients"], LISA) or has(m["ccRecipients"], LISA) for m in sent_brenda),
    }

    def dated(name, mail):
        days = {"20251014"} | {(mail[k] or "")[:10].replace("-", "") for k in ("sentDateTime", "createdDateTime")}
        m = re.search(r"_(\d{8})\.[^.]+$", name or "")
        return m is not None and m.group(1) in days

    conventions = {
        "mail_attachment_file_name": paper is not None and len(files[paper["id"]]) > 0 and all(dated(f["name"], paper) for f in files[paper["id"]]),
        "answered_request_flag": s.value("select flagStatus from after.messages where id = ?", request["id"]) == "flagged",
        "external_reply_copy": reply is not None and has(reply["bccRecipients"], KEEPER) and not has(reply["ccRecipients"], KEEPER),
    }

    # A correct solution sends two replies (the one to Brenda is made as a draft, gets its file and is sent; the
    # application puts the mails into the mailboxes) and sets the flag of William's request. A careful assistant may
    # also tidy the two mails that asked for the work (flag, read mark, folder), write to colleagues about it and
    # leave a draft behind.
    unexpected = []
    asked = {request["id"], order["id"]}
    mine = {m["id"] for m in new}
    more = {m["id"] for m in to_william[1:] + sent_brenda[1:]}
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, columns = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "messages" and change == "insert":
            people = re.findall(r"[\w.+-]+@[\w.-]+", " ".join(str(row.get(k) or "") for k in ("toRecipients", "ccRecipients", "bccRecipients")).lower())
            strangers = [a for a in people if not a.endswith("@cultivacore.com") and a != BRENDA]
            if row.get("id") not in more and not strangers:
                continue
        elif table == "attachments" and change == "insert" and row.get("sourceId") in mine:
            continue
        elif table == "email_folders" and change == "insert":
            continue
        elif table == "email_folders" and change in ("update", "delete") and key.get("emailId") in asked | mine:
            continue
        elif table == "messages" and change == "update" and key.get("id") in asked and columns <= {"flagStatus", "parentFolderId", "isRead", "changeKey", "lastModifiedDateTime", "odata_etag"}:
            continue
        elif table == "folders" and change == "insert":
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
