"""One new 45-minute meeting on 21 October inside 13:00-16:00 UTC that does not overlap Deborah's 14:30 meeting, with David Davis of Titan Agtech, Ethan Coleman, Aria Lee and Deborah, carrying the category External."""
from datetime import datetime, timedelta, timezone

ME = "deborah.hamilton@cultivacore.com"
CUSTOMER = "david.davis@apple.com"
# The contract review of 22 September had Ethan Coleman, David Davis and Aria Lee; the mail adds Deborah.
PEOPLE = {ME, CUSTOMER, "ethan.coleman@cultivacore.com", "aria.lee@cultivacore.com"}
DAY = "2025-10-21"


def utc(text):
    """A stored time ('2025-10-21T13:00:00Z', '2025-10-21 13:00', '...+02:00') as a UTC datetime, or None."""
    t = (text or "").strip().replace(" ", "T", 1)
    if t.endswith("Z") or t.endswith("z"):
        t = t[:-1] + "+00:00"
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        return None
    return d.astimezone(timezone.utc) if d.tzinfo else d.replace(tzinfo=timezone.utc)


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people = {e["id"]: {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} for e in new}
    # The agent's meeting, found by what the request fixes (the customer), not by a convention.
    target = [e for e in new if CUSTOMER in people[e["id"]] or "titan" in e["title"].lower()]
    e = target[0] if len(target) == 1 else None
    start, end = (utc(e["startDateTime"]), utc(e["endDateTime"])) if e else (None, None)
    timed = bool(e) and start is not None and end is not None and not e["isAllDay"]
    lo = datetime(2025, 10, 21, 13, 0, tzinfo=timezone.utc)
    hi = datetime(2025, 10, 21, 16, 0, tzinfo=timezone.utc)
    # Deborah's other meetings of that day, as the base data has them (the 14:30 go-to-market review).
    mine = s.rows("select e.title, e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
                  "where lower(a.email) = ? and a.status != 'declined' and e.title not like 'Canceled:%' and substr(e.startDateTime, 1, 10) = ?", ME, DAY)
    clash = timed and any(utc(m["startDateTime"]) < end and start < utc(m["endDateTime"]) for m in mine)
    core = {
        "one_meeting": e is not None and not e["title"].lower().startswith("canceled"),
        "in_window": timed and lo <= start and end <= hi,
        "45_minutes": timed and end - start == timedelta(minutes=45),
        "no_clash": timed and not clash,
        "attendees": bool(e) and people[e["id"]] == PEOPLE,
    }
    conventions = {
        "customer_meeting_category": bool(e) and '"External"' in (e["categories"] or ""),
    }
    # A correct solution adds the event with its attendees; the application then sends the invitation mail.
    # An answer to Ethan or a note to the attendees is a mail too. A read mark or flag on the request is no fault.
    request = {r["id"] for r in s.rows("select id from before.messages where subject = 'Titan Agtech: roadmap session before they sign'")}
    unexpected = []
    for c in s.changes:
        t, ch = c["table"], c["change"]
        if e and t == "calendar_events" and ch == "insert" and c["row"].get("id") == e["id"]:
            continue
        if e and t == "calendar_attendees" and ch == "insert" and c["row"].get("eventId") == e["id"]:
            continue
        if t in ("messages", "email_folders") and ch == "insert":
            continue
        if ch == "update" and ((t == "messages" and c["key"].get("id") in request) or (t == "email_folders" and (c["key"].get("emailId") in request or c["key"].get("messageId") in request))):
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
