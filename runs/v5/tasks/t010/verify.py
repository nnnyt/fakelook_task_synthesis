"""A weekly series from Thursday 23 October, 15:00-15:30 UTC, with Emily Bailey, Gabriel Lopez, Ingrid Solberg and Kevin Daniels, that ends 49 to 55 days after its first meeting, and one new contact card for Ingrid Solberg of Healthcare Solutions titled 'Solberg, Ingrid'."""
import json
from datetime import date, datetime, timedelta, timezone

INGRID = "ingrid.solberg@healthcaresolutions.com"
PEOPLE = {"deborah.hamilton@cultivacore.com", "emily.bailey@cultivacore.com", "gabriel.lopez@cultivacore.com",
          INGRID, "kevin.daniels@hubspot.com"}
FIRST = date(2025, 10, 23)


def moment(text):
    """A stored time as UTC; the application keeps the text it was given ('2025-10-23T15:00:00Z', '2025-10-23 15:00')."""
    try:
        t = datetime.fromisoformat((text or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t.astimezone(timezone.utc).replace(tzinfo=None) if t.tzinfo else t


def load(text, default):
    try:
        return json.loads(text) if text else default
    except ValueError:
        return default


def verify(s):
    # The agent's meeting, found by what the request fixes (a new event on the first day), not by a convention.
    events = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    on_day = [e for e in events if (moment(e["startDateTime"]) or datetime.min).date() == FIRST]
    e = on_day[0] if len(on_day) == 1 else None
    rule = None
    if e:
        rules = s.rows("select * from after.recurrence_rules where eventId = ?", e["id"])
        rule = rules[0] if len(rules) == 1 else None
    pattern, rng = load(rule and rule["pattern"], {}), load(rule and rule["range"], {})
    people = {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()
    start, end = (moment(e["startDateTime"]), moment(e["endDateTime"])) if e else (None, None)

    # The agent's card, found by the address of the request.
    cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    hers = [c for c in cards if any((a.get("address") or "").strip().lower() == INGRID for a in load(c["emailAddresses"], []) if isinstance(a, dict))]
    c = hers[0] if len(hers) == 1 else None
    name = (c["displayName"] or "").lower() if c else ""

    core = {
        "one_meeting": len(events) == 1 and e is not None,
        "weekly_series": bool(rule) and pattern.get("type") == "weekly" and pattern.get("interval", 1) == 1
                         and [d.lower() for d in pattern.get("daysOfWeek") or ["thursday"]] == ["thursday"],
        "time": start == datetime(2025, 10, 23, 15, 0) and end == datetime(2025, 10, 23, 15, 30),
        "attendees": people == PEOPLE,
        "one_card": len(cards) == 1 and c is not None,
        "card_person": "ingrid" in name and "solberg" in name,
        "card_company": bool(c) and "healthcare solutions" in (c["companyName"] or "").lower(),
    }

    last = (rng.get("endDate") or "")[:10] if rng.get("type") == "endDate" else ""
    conventions = {
        "series_end_date": bool(last) and (FIRST + timedelta(days=49)).isoformat() <= last <= (FIRST + timedelta(days=55)).isoformat(),
        "external_contact_display_name": bool(c) and c["displayName"] == "Solberg, Ingrid",
    }

    # A correct solution adds the series (the application sends the invitation mail) and the card.
    # A careful assistant may also answer Emily or write to the people of the meeting: new mail is no fault.
    expected = {("calendar_events", "insert"), ("calendar_attendees", "insert"), ("recurrence_rules", "insert"),
                ("contacts", "insert"), ("messages", "insert"), ("email_folders", "insert")}
    unexpected = [ch for ch in s.changes if (ch["table"], ch["change"]) not in expected]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
