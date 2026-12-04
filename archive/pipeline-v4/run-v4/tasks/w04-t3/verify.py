"""w04-t3: one new contact card for Yasmin Haddad (Category Buyer at Acme Corp, the mail address and mobile number of Lisa's mail), and a sent mail 'New contact: Yasmin Haddad' to Lucas Wilson."""
import json
import re

NAME = "Yasmin Haddad"
ADDRESS = "yasmin.haddad@acmecorp.example"
PHONE = "4155550142"
LEAD = "lucas.wilson@cultivacore.com"
# The people a careful assistant may write to: the lead, and Lisa Lewis who asked.
MAY_GET_MAIL = {LEAD, "lisa.lewis@cultivacore.com", "deborah.hamilton@cultivacore.com"}


def digits(text):
    return re.sub(r"\D", "", text or "")


def addresses(*columns):
    found = set()
    for column in columns:
        for entry in json.loads(column or "[]"):
            found.add(entry["emailAddress"]["address"].lower())
    return found


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by the person's name (which the request fixes), not by a convention.
    mine = [c for c in new if "haddad" in (c["displayName"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None
    mails = [a["address"].lower() for a in json.loads(c["emailAddresses"] or "[]")] if c else []
    phones = [digits(c["mobilePhone"])] + [digits(p) for p in json.loads(c["businessPhones"] or "[]")] if c else []
    core = {
        "one_card": len(new) == 1 and c is not None and "yasmin" in c["displayName"].lower(),
        "mail_address": ADDRESS in mails,
        # The company is on Marek Novak's card, not in the mail.
        "company": bool(c) and "acme" in (c["companyName"] or "").lower(),
        "job_title": bool(c) and "category buyer" in (c["jobTitle"] or "").lower(),
        "phone": any(p.endswith(PHONE) for p in phones),
    }
    sent = s.rows("select * from after.messages where id not in (select id from before.messages)")
    conventions = {
        "new_external_contact_reported": any(
            not m["isDraft"]
            and re.match(r"new contact:.*yasmin haddad", (m["subject"] or "").lower())
            and LEAD in (m["toRecipients"] or "").lower()
            for m in sent),
    }
    # A correct solution adds the card and sends one mail; the application files the mail in the
    # mailboxes (email_folders). An answer to Lisa is no fault. A mail to anybody else is one.
    unexpected = []
    for change in s.changes:
        kind = (change["table"], change["change"])
        if kind == ("contacts", "insert") and c and change["row"].get("id") == c["id"]:
            continue
        if kind == ("email_folders", "insert"):
            continue
        if kind == ("messages", "insert"):
            row = change["row"]
            if addresses(row.get("toRecipients"), row.get("ccRecipients"), row.get("bccRecipients")) <= MAY_GET_MAIL:
                continue
        unexpected.append(change)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
