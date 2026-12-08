"""One new contact card for Sigrid Solberg of Healthcare Solutions with the details of Emily's mail and the office address of Timothy Black's card, and a sent mail 'New contact: Sigrid Solberg' to Jack Washington."""
import json
import re

KEEPER = "jack.washington@cultivacore.com"
ADDRESS = "sigrid.solberg@healthcaresolutions.com"


def loads(text, default):
    try:
        return json.loads(text) if text else default
    except ValueError:
        return default


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by the person the request names (her name or her mail address).
    cards = [c for c in new if "solberg" in (c["displayName"] or "").lower() or ADDRESS in (c["emailAddresses"] or "").lower()]
    c = cards[0] if len(cards) == 1 else None
    # The office address is that of Timothy Black's card, as the base data has it.
    tim = s.rows("select businessAddress from before.contacts where displayName = 'Timothy Black' and companyName = 'Healthcare Solutions'")
    office = loads(tim[0]["businessAddress"], {}) if len(tim) == 1 else {}
    mine = loads(c["businessAddress"], {}) if c else {}
    mine = mine if isinstance(mine, dict) else {}
    low = lambda v: re.sub(r"\s+", " ", str(v or "")).strip().lower()
    digits = lambda v: re.sub(r"\D", "", str(v or ""))
    phones = [c["mobilePhone"]] + loads(c["businessPhones"], []) if c else []
    core = {
        "one_card": len(new) == 1 and c is not None,
        "name": bool(c) and "sigrid" in low(c["displayName"]) and "solberg" in low(c["displayName"]),
        "mail_address": bool(c) and ADDRESS in low(c["emailAddresses"]),
        "company": bool(c) and "healthcare solutions" in low(c["companyName"]),
        "job_title": bool(c) and "clinical systems lead" in low(c["jobTitle"]),
        "mobile": any(digits(p).endswith("6155550142") for p in phones),
        "office_address": bool(office) and low(office.get("street")) in low(mine.get("street")) and low(mine.get("street")) != ""
                          and low(mine.get("city")) == low(office.get("city"))
                          and low(mine.get("postalCode")) in ("", low(office.get("postalCode"))),
    }
    sent = s.rows("select * from after.messages where id not in (select id from before.messages) and isDraft = 0 "
                  "and subject like 'New contact:%Sigrid Solberg%' and toRecipients like ?", f"%{KEEPER}%")
    conventions = {"new_external_contact_reported": len(sent) > 0}

    # Allowed: the card; any mail the assistant writes (the mail of the convention, an answer to Emily) with its
    # folder rows; a folder to file things in; tidying Emily's mail (a flag, a move, a read mark).
    request = {r["id"] for r in s.rows("select id from before.messages where subject like 'Healthcare Solutions pilot: one more person%'")}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}

    def expected(ch):
        t, kind = ch["table"], ch["change"]
        where = ch.get("row") or ch.get("key") or {}
        if t == "contacts":
            return kind == "insert" and c is not None and where.get("id") == c["id"]
        if t == "messages":
            return kind == "insert" or (kind == "update" and where.get("id") in request | new_mails)
        if t == "email_folders":
            return where.get("emailId") in request | new_mails
        if t == "folders":
            return kind in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
