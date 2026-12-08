"""David's purchase-order mail is forwarded to Logan Foster alone with the number and total of the revised quote and then lies in Deborah's Archive, and Dana's two quote mails lie in her folder 'SecureNet Inc'."""
import json, re

ME = 24
LOGAN = "logan.foster@cultivacore.com"
COMPANY_FOLDER = "SecureNet Inc"       # the binding folder_name of handled_mail_folder


def verify(s):
    # The mails of the request, found by what they are in `before`.
    request = s.value("select id from before.messages where sender_address = 'david.washington@cultivacore.com' "
                      "and subject = 'Purchase order for the SecureNet renewal'")
    conversation = s.value("select conversationId from before.messages where id = ?", request)
    quotes = [r["id"] for r in s.rows("select id from before.messages where sender_address = 'dana.whitfield@securenetinc.com' "
                                      "and subject like '%Renewal quote for 2026%' order by id")]
    named = {request, *quotes}

    def places(mail):
        """The names of Deborah's folders that hold the mail now."""
        return [r["displayName"] for r in s.rows(
            "select f.displayName from after.email_folders ef join after.folders f on f.id = ef.folderId and f.userId = ef.userId "
            "where ef.userId = ? and ef.emailId = ?", ME, mail)]

    def recipients(m):
        out = set()
        for col in ("toRecipients", "ccRecipients", "bccRecipients"):
            out |= {p["emailAddress"]["address"].lower() for p in json.loads(m[col] or "[]")}
        return out

    # The forward: a sent mail of Deborah in the conversation of David's mail that goes to Logan.
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    forwards = [m for m in new if str(m["conversationId"]) == str(conversation) and not m["isDraft"]
                and (m["sender_address"] or "").lower() == "deborah.hamilton@cultivacore.com" and LOGAN in recipients(m)]
    fwd = forwards[0] if len(forwards) == 1 else None
    # The text of the forward: her note and the quoted original (David's mail has neither the number nor the total).
    text = re.sub(r"<[^>]+>", " ", (fwd["body_content"] or "")) if fwd else ""
    core = {
        "forwarded_once_to_logan": fwd is not None and recipients(fwd) == {LOGAN},
        "note_names_final_quote": "sn-q-4431" in text.lower(),
        "note_gives_total": re.search(r"14[,.\s]?400", text) is not None,
        # Put away: no longer in the Inbox, and not thrown away.
        "quote_mails_put_away": len(quotes) == 2 and all(
            places(q) and "Inbox" not in places(q) and "Deleted Items" not in places(q) for q in quotes),
    }
    conventions = {
        "handled_mail_folder": len(quotes) == 2 and all(s.value(
            "select count(*) from after.email_folders where userId = ? and emailId = ? and folderId in "
            "(select f.id from after.folders f where f.userId = email_folders.userId and f.displayName = ?)",
            ME, q, COMPANY_FOLDER) == 1 and places(q) == [COMPANY_FOLDER] for q in quotes),
        "handed_over_mail_filed": "Archive" in places(request) and "Inbox" not in places(request),
    }

    # A correct solution sends the forward (and may answer or tell people by mail), and moves the three mails;
    # it may flag or mark them. Anything else is not part of the work.
    new_ids = {m["id"] for m in new}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "messages" and change == "insert":
            continue
        if table == "messages" and change == "update" and c["key"].get("id") in named:
            continue
        if table == "email_folders":
            row = c.get("row") or c.get("key") or {}
            if row.get("emailId") in new_ids or (row.get("emailId") in named and row.get("userId") == ME):
                continue
        unexpected.append(c)
    if request is not None and (not places(request) or "Deleted Items" in places(request)):
        unexpected.append("David's mail was thrown away")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
