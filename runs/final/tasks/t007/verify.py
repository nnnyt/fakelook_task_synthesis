"""One new card for Katharina Vogel with the company and job title of Akiko Henry's card, her mail address, phone and Munich address from Lisa's mail, and the office location that outside cards abroad carry."""
import json
import re

REGION = "EMEA"
EMAIL = "katharina.vogel@consulting.com"


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by what the request fixes (the person), not by the convention.
    mine = [c for c in new if "vogel" in (c["displayName"] or "").lower() or EMAIL in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None

    # The company and the job title are those of Akiko Henry's card, as the base data has them.
    akiko = s.rows("select companyName, jobTitle from before.contacts where displayName = 'Akiko Henry' and department = 'External'")[0]
    address = _json(c["businessAddress"], {}) if c else {}
    part = lambda k: str(address.get(k) or "").strip().lower()
    whole = " ".join(str(v) for v in address.values()).lower()
    phones = _json(c["businessPhones"], []) + [c["mobilePhone"] or ""] if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]

    core = {
        "one_card": c is not None,
        "name": bool(c) and "katharina" in (c["displayName"] or "").lower() and "vogel" in (c["displayName"] or "").lower(),
        "email": bool(c) and any(str(e.get("address", "")).strip().lower() == EMAIL for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        "company": bool(c) and (c["companyName"] or "").strip().lower() == akiko["companyName"].lower(),
        "job_title": bool(c) and (c["jobTitle"] or "").strip().lower() == akiko["jobTitle"].lower(),
        "phone": any(d.endswith("8955501432") for d in digits),
        "address": bool(c) and part("countryOrRegion") in ("germany", "deutschland", "de", "federal republic of germany")
                   and re.search(r"munich|münchen|muenchen", whole) is not None
                   and re.search(r"leopoldstra(ß|ss)e 28|leopoldstr\.? 28", whole) is not None
                   and "80802" in whole,
    }
    conventions = {
        # officeLocation = '{region}' and the country of businessAddress is neither empty nor the United States
        "foreign_contact_office_location": bool(c) and (c["officeLocation"] or "").strip() == REGION
                                           and part("countryOrRegion") not in ("", "united states"),
    }

    # A correct solution adds the one card. Answering Lisa and tidying her mail are allowed.
    request = s.value("select id from before.messages where subject = 'New contact at the consultancy: Katharina Vogel'")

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
