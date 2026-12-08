"""One new 45-minute call on 23 October at 15:00 with Jessica Lopez, Jackson Carter and Matthew Taylor, with a 30-minute reminder, and the four open invitations of 20-24 October answered: declined where Deborah is optional, accepted where she is required."""
import re

ME = "deborah.hamilton@cultivacore.com"
PEOPLE = {ME, "matthew.taylor@cultivacore.com", "jackson.carter@cultivacore.com", "jessica.lopez@gmail.com"}


def clock(text):
    """'2025-10-23T15:00:00Z', '2025-10-23 15:00' or '...T15:00:00.000+00:00' -> ('2025-10-23', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?$", (text or "").strip())
    return (m.group(1), int(m.group(2)) * 60 + int(m.group(3))) if m else (None, None)


def verify(s):
    # The open invitations of next week, found by what they are before the attempt: her own row, not answered.
    open_rows = s.rows(
        "select a.id, a.type from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
        "where a.email = ? and a.status = 'needsAction' and e.startDateTime >= '2025-10-20' and e.startDateTime < '2025-10-27'", ME)
    now = {r["id"]: s.value("select status from after.calendar_attendees where id = ?", r["id"]) for r in open_rows}
    optional = [r["id"] for r in open_rows if r["type"] == "optional"]
    required = [r["id"] for r in open_rows if r["type"] != "optional"]

    # The agent's call, found by what the request fixes (a new event on the day), not by a convention.
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    on_day = [e for e in new if clock(e["startDateTime"])[0] == "2025-10-23"]
    e = on_day[0] if len(on_day) == 1 else None
    people = {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()
    start, end = (clock(e["startDateTime"]), clock(e["endDateTime"])) if e else ((None, None), (None, None))

    core = {
        "one_call": len(new) == 1 and e is not None,
        "call_time": start == ("2025-10-23", 15 * 60) and end == ("2025-10-23", 15 * 60 + 45) and not (e or {}).get("isAllDay"),
        "call_people": people == PEOPLE,
        "invitations_answered": len(open_rows) == 4 and all(now[i] in ("accepted", "declined", "tentative") for i in now),
    }
    conventions = {
        # Her own row: optional -> declined; the other sort the ordinary way, accepted.
        "optional_invitation_response": len(optional) == 2 and all(now[i] == "declined" for i in optional)
                                        and all(now[i] == "accepted" for i in required),
        "outside_guest_reminder": bool(e) and e["reminderMinutes"] == 30,
    }

    open_ids = set(now)
    new_ids = {x["id"] for x in new}

    def expected(c):
        t, ch = c["table"], c["change"]
        if t == "calendar_events":
            return ch == "insert"                                    # the call; a second new event fails one_call
        if t == "calendar_attendees":
            if ch == "insert":
                return c["row"].get("eventId") in new_ids
            if ch == "update":                                       # her answers to the open invitations
                return c["key"].get("id") in open_ids and set(c["columns"]) <= {"status", "responseDateTime"}
            return False
        if t in ("messages", "email_folders"):                       # invitation and answer mails, a reply to Matthew, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
