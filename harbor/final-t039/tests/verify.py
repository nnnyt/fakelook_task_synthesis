"""One new contact card 'Ferreira, Joana' with the details of Gabriel Lopez's mail, its business address in Lisbon, Portugal
and the office location 'International - Portugal', and a sent mail 'New contact: ... Joana Ferreira' to Owen Walker."""
import json
import re

JOANA = "joana.ferreira@proservicesllc.com"
KEEPER = "owen.walker@cultivacore.com"
SHOWN = "Ferreira, Joana"


def loads(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if value is not None else default


def verify(s):
    low = lambda v: re.sub(r"\s+", " ", str(v or "")).strip().lower()
    digits = lambda v: re.sub(r"\D", "", str(v or ""))

    # The agent's card, found by the person the request names (her surname or her mail address).
    new_cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    cards = [c for c in new_cards if "ferreira" in low(c["displayName"]) or JOANA in low(c["emailAddresses"])]
    c = cards[0] if len(cards) == 1 else None
    phones = ([c["mobilePhone"]] + [p for p in loads(c["businessPhones"], []) if isinstance(p, str)]) if c else []
    office = loads(c["businessAddress"], {}) if c else {}
    office = office if isinstance(office, dict) else {}

    core = {
        "one_card": len(new_cards) == 1 and c is not None,
        "card_name": bool(c) and "joana" in low(c["displayName"]) and "ferreira" in low(c["displayName"]),
        "card_mail_address": bool(c) and JOANA in low(c["emailAddresses"]),
        "card_company": bool(c) and "professional services" in low(c["companyName"]),
        "card_job_title": bool(c) and "client success manager" in low(c["jobTitle"]),
        "card_phone": any(digits(p).endswith("215550183") for p in phones),
        "card_address": "liberdade" in low(office.get("street")) and "lisb" in low(office.get("city"))
                        and "portugal" in low(office.get("countryOrRegion")),
    }

    def abroad_marked(x):
        address = loads(x["businessAddress"], {})
        country = re.sub(r"\s+", " ", str(address.get("countryOrRegion") or "")).strip() if isinstance(address, dict) else ""
        location = re.sub(r"\s+", " ", str(x["officeLocation"] or "")).strip()
        return country not in ("", "United States") and location == "International - " + country

    new_mails = s.rows("select * from after.messages where id not in (select id from before.messages)")
    reported = [m for m in new_mails if not m["isDraft"] and low(m["subject"]).startswith("new contact:")
                and "joana" in low(m["subject"]) and "ferreira" in low(m["subject"]) and KEEPER in low(m["toRecipients"])]
    conventions = {
        # Judged on every card the agent made for her, so that a second copy fails the core only.
        "external_contact_display_name": bool(cards) and all(re.sub(r"\s+", " ", x["displayName"] or "").strip() == SHOWN for x in cards),
        "new_external_contact_reported": len(reported) > 0,
        "foreign_contact_office_location": bool(cards) and all(abroad_marked(x) for x in cards),
    }

    # Allowed: the card (also changed again after it was made); any mail (the mail of the convention, an answer to
    # Gabriel) with its folder rows; a folder to file things in; tidying Gabriel's mail.
    request = {r["id"] for r in s.rows("select id from before.messages where subject = 'Joana Ferreira from Professional Services LLC'")}
    mail_ids = request | {m["id"] for m in new_mails}

    def expected(ch):
        t, kind = ch["table"], ch["change"]
        where = ch.get("row") or ch.get("key") or {}
        if t == "contacts":
            return kind in ("insert", "update") and c is not None and where.get("id") == c["id"]
        if t == "messages":
            return kind == "insert" or (kind == "update" and where.get("id") in mail_ids)
        if t == "email_folders":
            return where.get("emailId") in mail_ids
        if t == "folders":
            return kind in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
