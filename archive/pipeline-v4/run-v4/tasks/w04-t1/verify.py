"""w04-t1: one sent reply to Michelle Garcia's 'Please approve: contractor extension for the design sprint' that gives her the $3,600 left for design in Lucas Wilson's budget mail, and the request mail flagged for follow-up afterwards."""

import re

SUBJECT = "Please approve: contractor extension for the design sprint"
MICHELLE = "michelle.garcia@cultivacore.com"
FIGURE = re.compile(r"3[,.\s]?600|3\.6\s?k", re.I)      # the Design line of the budget mail


def own_text(body):
    """What the reply itself says: the application puts the quoted request after an <hr/>."""
    return re.split(r"<hr\s*/?>", body or "", maxsplit=1)[0]


def verify(s):
    # The request mail, found by what it is in the history.
    req = s.rows("select * from before.messages where subject = ? and from_address = ?", SUBJECT, MICHELLE)
    req = req[0] if len(req) == 1 else None
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    # The agent's answer, found by what the request fixes: a mail in the conversation of the request mail.
    in_thread = [m for m in new if req and str(m["conversationId"]) == str(req["conversationId"])]
    sent = [m for m in in_thread if not m["isDraft"]]
    e = sent[0] if len(sent) == 1 else None
    core = {
        "one_reply_sent": e is not None and len(in_thread) == 1,
        "to_michelle": bool(e) and MICHELLE in (e["toRecipients"] or "").lower(),
        "gives_the_design_figure": bool(e) and bool(FIGURE.search(own_text(e["body_content"]))),
    }
    conventions = {
        "answered_request_flag": bool(req) and s.value(
            "select exists (select 1 from after.messages where id = ? and flagStatus = 'flagged')", req["id"]) == 1,
    }
    # A correct solution sends the reply (one mail, and its rows in the two mailboxes) and sets the
    # flag of the request mail. Reading marks on the mails it read are no fault.
    stamps = {"changeKey", "lastModifiedDateTime", "isRead", "odata_etag"}
    unexpected = []
    for c in s.changes:
        t, ch = c["table"], c["change"]
        if t == "messages" and ch == "insert" and e and c["row"]["id"] == e["id"]:
            continue
        if t == "email_folders" and ch == "insert" and e and c["row"]["emailId"] == e["id"]:
            continue
        if t == "messages" and ch == "update" and req and c["key"].get("id") == req["id"] and set(c["columns"]) <= stamps | {"flagStatus"}:
            continue
        if ch == "update" and t in ("messages", "email_folders") and set(c["columns"]) <= stamps:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
