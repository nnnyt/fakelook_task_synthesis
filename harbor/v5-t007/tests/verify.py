"""One new contact card for Marta Kowalczyk of Cloud Services Inc, with her mail address and the office address of Michael Miller's card (8466 First St, Boston), titled 'Marta Kowalczyk (Cloud Services Inc)' and with department 'External - Executive'."""
import json

MARTA = "marta.kowalczyk@cloudservicesinc.com"


def load(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    # The agent's card, found by the mail address of the request, not by a convention.
    cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    hers = [c for c in cards
            if any(isinstance(a, dict) and (a.get("address") or "").strip().lower() == MARTA for a in load(c["emailAddresses"], []))]
    c = hers[0] if len(hers) == 1 else None
    name = (c["displayName"] or "").lower() if c else ""

    # The office address is the one on Michael Miller's card at Cloud Services Inc, as it was before.
    miller = s.rows("select businessAddress from before.contacts where displayName = 'Michael Miller' and companyName = 'Cloud Services Inc'")
    office = load(miller[0]["businessAddress"], {}) if len(miller) == 1 else {}
    address = load(c["businessAddress"], {}) if c else {}

    def same(part):
        return bool(office.get(part)) and str(address.get(part) or "").strip().lower() == office[part].lower()

    core = {
        "one_card": len(cards) == 1 and c is not None,
        "card_person": "marta" in name and "kowalczyk" in name,
        "card_company": bool(c) and "cloud services" in (c["companyName"] or "").lower(),
        "office_address": same("street") and same("city"),
    }
    conventions = {
        "external_contact_display_name": bool(c) and c["displayName"] == "Marta Kowalczyk (Cloud Services Inc)",
        "external_executive_department": bool(c) and c["department"] == "External - Executive",
    }

    # A correct solution adds the card and nothing else. A careful assistant may also answer Caleb: new mail is no fault.
    expected = {("contacts", "insert"), ("messages", "insert"), ("email_folders", "insert")}
    unexpected = [ch for ch in s.changes if (ch["table"], ch["change"]) not in expected]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
