"""w04-t2: one sent reply to Oliver Baker's 'Please review: positioning one-pager for the partner webinar' that carries the three comments of Deborah's notes (Smart Sync in the headline, the October retention rate of 82% from his brief, the Insights add-on price taken out), and the request mail flagged afterwards."""

import json
import re

ME = "deborah.hamilton@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"
REQUEST_SUBJECT = "Please review: positioning one-pager for the partner webinar"
STAMPS = {"isRead", "changeKey", "lastModifiedDateTime", "odata_etag"}


def _addresses(text):
    try:
        return {r["emailAddress"]["address"].lower() for r in json.loads(text or "[]")}
    except (ValueError, KeyError, TypeError):
        return set()


def verify(s):
    # The request mail, found by what it is in `before`.
    request = s.rows("select * from before.messages where subject = ? and sender_address = ?", REQUEST_SUBJECT, OLIVER)
    request = request[0] if len(request) == 1 else None
    rid = request["id"] if request else -1
    conversation = request["conversationId"] if request else -1

    # What the agent wrote about this request: new mails of Deborah in its conversation, or
    # (a reply written as a new mail) with the document in the subject. Found without the convention.
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    about = [m for m in new if (m["sender_address"] or "").lower() == ME
             and (m["conversationId"] == conversation or "positioning one-pager" in (m["subject"] or "").lower())]
    sent = [m for m in about if not m["isDraft"]]
    reply = sent[0] if len(sent) == 1 else None
    text = re.sub(r"\s+", " ", (reply["body_content"] or "")).lower() if reply else ""

    core = {
        "one_reply_sent": reply is not None and len(about) == 1,
        "to_oliver": bool(reply) and _addresses(reply["toRecipients"]) == {OLIVER},
        "comment_headline": "smart sync" in text,
        "comment_retention_82": re.search(r"\b82\s*(%|percent|per cent)", text) is not None,
        "comment_insights_price": "insights" in text and re.search(r"pric", text) is not None,
    }
    conventions = {
        "answered_request_flag": s.value("select count(*) from after.messages where id = ? and flagStatus = 'flagged'", rid) == 1,
    }

    # Expected: the one mail about the request with its folder rows, and a change of the flag of the request mail.
    allowed_ids = {about[0]["id"]} if about else set()
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "messages" and change == "insert" and c["row"].get("id") in allowed_ids:
            continue
        if table == "email_folders" and change == "insert" and c["row"].get("emailId") in allowed_ids:
            continue
        if table == "messages" and change == "update":
            columns = set(c["columns"])
            if c["key"].get("id") == rid and columns <= STAMPS | {"flagStatus"}:
                continue
            if c["key"].get("id") in allowed_ids:      # a draft that was then sent
                continue
            if columns <= STAMPS:
                continue
        if table == "email_folders" and change == "update" and set(c["columns"]) <= {"isRead"}:
            continue
        if table == "email_folders" and change in ("update", "delete") and c["key"].get("emailId") in allowed_ids:
            continue                                    # the draft moved from Drafts to Sent Items
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
