"""One new card for Siobhan Kearney with the company of Nathan Murray's card and the title, mail address, phone and Dublin address of Olivia's mail, the department that the cards of outside directors carry, and the office location that outside cards abroad carry."""
import json
import re

EMAIL = "siobhan.kearney@proservices-llc.com"
IRELAND = ("ireland", "republic of ireland", "ie", "irl", "éire", "eire")


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by what the request fixes (the person), not by a convention.
    mine = [c for c in new if "kearney" in (c["displayName"] or "").lower() or EMAIL in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None

    # The company is that of Nathan Murray's card, as the base data has it.
    nathan = s.rows("select companyName from before.contacts where displayName = 'Nathan Murray' and department = 'External'")[0]
    address = _json(c["businessAddress"], {}) if c else {}
    part = lambda k: str(address.get(k) or "").strip()
    whole = " ".join(str(v) for v in address.values()).lower()
    phones = (_json(c["businessPhones"], []) + [c["mobilePhone"] or ""]) if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]
    name = (c["displayName"] or "").lower() if c else ""
    title = (c["jobTitle"] or "").lower() if c else ""

    core = {
        "one_card": c is not None,
        "name": "siobhan" in name and "kearney" in name,
        "email": bool(c) and any(str(e.get("address", "")).strip().lower() == EMAIL for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        "company": bool(c) and (c["companyName"] or "").strip().lower() == nathan["companyName"].lower(),
        "job_title": "director" in title and "learning" in title,
        # +353 1 555 0182, also written with the trunk zero: +353 (0)1 555 0182
        "phone": any(d.endswith("15550182") and "353" in d for d in digits),
        "address": part("countryOrRegion").lower() in IRELAND and "dublin" in whole and "mespil" in whole and "40" in whole,
    }
    country = part("countryOrRegion")
    location = (c["officeLocation"] or "").strip() if c else ""
    conventions = {
        # department = 'External - Executive'
        "external_executive_department": bool(c) and (c["department"] or "").strip() == "External - Executive",
        # the country of businessAddress is neither empty nor the United States, and
        # officeLocation = 'International - ' || that country (the mail spells it 'Ireland')
        "foreign_contact_office_location": bool(c) and country.lower() not in ("", "united states")
                                           and location in ("International - " + country, "International - Ireland"),
    }

    # A correct solution adds the one card. Answering Olivia and tidying her mail are allowed.
    request = s.value("select id from before.messages where subject = 'New contact at our coaching provider: Siobhan Kearney'")

    def allowed(ch):
        table, change = ch["table"], ch["change"]
        if table == "contacts":
            return change == "insert" and c is not None and ch["row"]["id"] == c["id"]
        if table in ("messages", "email_folders", "folders"):
            if change == "insert":
                return True
            if change == "update":
                key = ch.get("key", {})
                return table == "folders" or key.get("id") == request or key.get("emailId") == request
        return False

    unexpected = [ch for ch in s.changes if not allowed(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
