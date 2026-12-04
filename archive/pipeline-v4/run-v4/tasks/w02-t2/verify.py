"""w02-t2: one new contact card for Noor Bakshi (Partner Programme Manager at Business Partners Ltd, the mail address and mobile number of Grace's mail) whose display name is 'Noor Bakshi (Business Partners Ltd)'."""
import json
import re

ADDRESS = "noor.bakshi@businesspartners.example"
PHONE = "3125550178"
# The people a careful assistant may write to: Grace Watson who asked, and Deborah herself.
MAY_GET_MAIL = {"grace.watson@cultivacore.com", "deborah.hamilton@cultivacore.com"}


def digits(text):
    return re.sub(r"\D", "", text or "")


def addresses(*columns):
    found = set()
    for column in columns:
        for entry in json.loads(column or "[]"):
            found.add(entry["emailAddress"]["address"].lower())
    return found


def card_addresses(card):
    return [(a.get("address") or "").lower() for a in json.loads(card["emailAddresses"] or "[]")]


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by the person (her surname or her mail address, which the request fixes),
    # not by the form of the display name.
    mine = [c for c in new
            if "bakshi" in ((c["displayName"] or "") + " " + (c["surname"] or "")).lower() or ADDRESS in card_addresses(c)]
    c = mine[0] if len(mine) == 1 else None
    name = (c["displayName"] or "").lower() if c else ""
    phones = [digits(c["mobilePhone"])] + [digits(p) for p in json.loads(c["businessPhones"] or "[]")] if c else []
    core = {
        "one_card": len(new) == 1 and c is not None and "noor" in name and "bakshi" in name,
        "mail_address": bool(c) and ADDRESS in card_addresses(c),
        "company": bool(c) and "business partners" in (c["companyName"] or "").lower(),
        "job_title": bool(c) and re.search(r"partner program(me)? manager", (c["jobTitle"] or "").lower()) is not None,
        "phone": any(p.endswith(PHONE) for p in phones),
    }
    conventions = {
        # The company as Katherine Durand's card and the cards of her colleagues spell it.
        "external_contact_display_name": bool(c) and c["displayName"] == "Noor Bakshi (Business Partners Ltd)",
    }
    # A correct solution adds the one card. An answer to Grace is no fault (the application files it in the
    # mailboxes); a mail to anybody else, a second card, a change to another card or a deletion is one.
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
