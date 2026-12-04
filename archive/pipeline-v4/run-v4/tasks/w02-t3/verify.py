"""w02-t3: one new contact card for Renata Kowalczyk of Creative Design Studio, with her mail address, the title Account Director and both phone numbers of her signature, whose display name is 'Renata Kowalczyk (Creative Design Studio)'; Harold Morales's card and everything else stay as they are."""

import json
import re

ADDRESS = "renata.kowalczyk@cd-studio.com"
DIRECT = "6025550147"
MOBILE = "6025550192"
DISPLAY = "Renata Kowalczyk (Creative Design Studio)"   # the company as on the cards of Gregory Ford, Anna Baker, Harold Morales


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def digits(text):
    return re.sub(r"\D", "", text or "")


def addresses(text):
    try:
        return {(r.get("address") or "").strip().lower() for r in json.loads(text or "[]") if isinstance(r, dict)}
    except ValueError:
        return set()


def is_hers(c):
    """The agent's card, by what the request fixes (the person), not by the form of the display name."""
    names = norm(" ".join([c["displayName"] or "", c["givenName"] or "", c["surname"] or ""]))
    return "kowalczyk" in names or ADDRESS in addresses(c["emailAddresses"])


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    hers = [c for c in new if is_hers(c)]
    c = hers[0] if len(hers) == 1 else None
    phones = digits((c["businessPhones"] or "") + "|" + (c["mobilePhone"] or "")) if c else ""
    names = norm(" ".join([c["displayName"] or "", c["givenName"] or "", c["surname"] or ""])) if c else ""
    core = {
        "one_card": len(new) == 1 and c is not None,
        "name": "renata" in names and "kowalczyk" in names,
        "mail_address": bool(c) and ADDRESS in addresses(c["emailAddresses"]),
        "company": bool(c) and "creative design" in norm(c["companyName"]),
        "title": bool(c) and "account director" in norm(c["jobTitle"]),
        "both_phones": DIRECT in phones and MOBILE in phones,
    }
    conventions = {
        "external_contact_display_name": bool(c) and (c["displayName"] or "").strip() == DISPLAY,
    }
    # A correct solution adds one contact row. An answer by mail to Grace or Renata is what a careful
    # assistant may also do: a new mail row with its folder rows is no fault.
    expected = {("contacts", "insert"), ("messages", "insert"), ("email_folders", "insert")}
    unexpected = [x for x in s.changes if (x["table"], x["change"]) not in expected]
    if len(new) > 1:
        unexpected += [{"table": "contacts", "change": "insert", "row": r, "why": "more than one new card"} for r in new[1:]]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
