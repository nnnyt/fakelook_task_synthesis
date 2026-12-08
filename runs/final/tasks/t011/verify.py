"""One new mail from Deborah goes to the seven product managers who still owe David Washington their numbers (not to Oliver Baker and Evelyn Bailey), tells them about the reforecast, the deadline of 24 October and that the sheets go to David, and is sent the way her mails to a large group are."""
import json, re

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
OWE = {f"{n}@cultivacore.com" for n in ("gabriel.lopez", "richard.bennett", "emily.bailey", "lisa.lewis",
                                         "michelle.garcia", "madison.gomez", "ethan.bryant")}
DONE = {"oliver.baker@cultivacore.com", "evelyn.bailey@cultivacore.com"}


def recipients(m):
    out = set()
    for col in ("toRecipients", "ccRecipients", "bccRecipients"):
        out |= {p["emailAddress"]["address"].lower() for p in json.loads(m[col] or "[]")}
    return out


def verify(s):
    # David's mail, found by what it is in `before`.
    request = s.value("select id from before.messages where sender_address = ? and subject = 'Q4 budget reforecast: product cost centres'", DAVID)
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    sent = [m for m in new if not m["isDraft"] and (m["sender_address"] or "").lower() == ME]
    # The agent's mail, found by what the request fixes: a sent mail of hers that goes to cost centre owners of Product.
    to_owners = [m for m in sent if recipients(m) & (OWE | DONE)]
    mail = to_owners[0] if len(to_owners) == 1 else None
    people = recipients(mail) if mail else set()
    text = re.sub(r"<[^>]+>", " ", f"{mail['subject']}\n{mail['body_content']}") if mail else ""
    core = {
        "one_mail_to_the_group": mail is not None,
        "the_seven_who_owe_numbers": mail is not None and OWE <= people and not (people & DONE) and people <= OWE | {DAVID, ME},
        "about_the_reforecast": re.search(r"forecast|budget", text, re.I) is not None,
        "gives_the_deadline": re.search(r"(?<!\d)24(?!\d)", text) is not None,
        "answers_go_to_david": "david" in text.lower() or DAVID in people,
    }
    conventions = {
        "broad_mail_importance": mail is not None and mail["importance"] == "low",
    }

    # A correct solution sends the one mail (the application files it for the sender and every recipient). It may
    # also answer David, and flag, mark or file his mail, in a folder it makes if it likes. Nothing else.
    new_ids = {m["id"] for m in new}
    fine = {m["id"] for m in sent if m is mail or recipients(m) <= {DAVID, ME}}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row = c.get("row") or c.get("key") or {}
        if table == "messages" and change == "insert" and row.get("id") in fine:
            continue
        if table == "messages" and change == "update" and (row.get("id") == request or row.get("id") in new_ids):
            continue
        if table == "email_folders" and (row.get("emailId") in new_ids or (row.get("emailId") == request and row.get("userId") == ME_ID)):
            continue
        if table == "folders" and change == "insert" and row.get("userId") == ME_ID:
            continue
        unexpected.append(c)
    kept = s.rows("select f.displayName from after.email_folders ef join after.folders f on f.id = ef.folderId "
                  "where ef.userId = ? and ef.emailId = ?", ME_ID, request)
    if request is not None and (not kept or any(r["displayName"] == "Deleted Items" for r in kept)):
        unexpected.append("David's mail was thrown away")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
