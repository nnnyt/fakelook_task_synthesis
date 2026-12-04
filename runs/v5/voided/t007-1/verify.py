"""One new contact card for Naomi Castellanos of Cloud Services Inc with the title, mail address, mobile number of Caleb's mail and the business address of Roger Olson's card, named and filed as the cards of outside people are."""

import json
import re

EMAIL = "naomi.castellanos@cloudservices.io"
PHONE = "6465550182"


def _norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except (TypeError, ValueError):
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by what the request fixes (the person: her mail address or her name), not by a convention.
    target = [c for c in new if EMAIL in (c["emailAddresses"] or "").lower()
              or ("naomi" in _norm(c["displayName"]) and "castellanos" in _norm(c["displayName"]))]
    c = target[0] if len(target) == 1 else None

    # Roger Olson's card as it was before: his business address is the one the mail points to.
    roger = s.rows("select businessAddress from before.contacts where givenName = 'Roger' and surname = 'Olson' and companyName = 'Cloud Services Inc'")
    want = _json(roger[0]["businessAddress"], {}) if len(roger) == 1 else {}
    got = _json(c["businessAddress"], {}) if c else {}
    phones = re.sub(r"\D", "", (c["mobilePhone"] or "") + " " + (c["businessPhones"] or "")) if c else ""
    name = _norm((c["displayName"] or "") + " " + (c["givenName"] or "") + " " + (c["surname"] or "")) if c else ""

    core = {
        "one_card": len(new) == 1 and c is not None,
        "name": "naomi" in name and "castellanos" in name,
        "mail_address": bool(c) and [e.get("address", "").lower() for e in _json(c["emailAddresses"], []) if isinstance(e, dict)] == [EMAIL],
        "company": bool(c) and _norm(c["companyName"]).startswith("cloud services"),
        "job_title": bool(c) and "director" in _norm(c["jobTitle"]) and "partner marketing" in _norm(c["jobTitle"]),
        "mobile": PHONE in phones,
        "business_address": bool(want) and all(_norm(str(got.get(k))) == _norm(str(want.get(k))) for k in ("street", "city", "postalCode")),
    }
    conventions = {
        "external_contact_display_name": bool(c) and c["displayName"] == "Naomi Castellanos (Cloud Services Inc)",
        "external_executive_department": bool(c) and c["department"] == "External - Executive",
    }
    # A correct solution adds the one card. Answering Caleb (a mail in Sent Items) is allowed.
    def allowed(ch):
        if ch["table"] == "contacts":
            return ch["change"] == "insert" and c is not None and ch["row"].get("id") == c["id"]
        return (ch["table"], ch["change"]) in {("messages", "insert"), ("email_folders", "insert")}
    unexpected = [ch for ch in s.changes if not allowed(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
