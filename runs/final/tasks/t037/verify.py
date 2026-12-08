"""The five open invitations of the launch week (27-31 October) answered: declined where Deborah is optional, accepted where she is required, and nothing else of her calendar changed."""

ME = "deborah.hamilton@cultivacore.com"


def verify(s):
    # The open invitations of the launch week, found by what they are before the attempt: her own row, not answered.
    open_rows = s.rows(
        "select a.id, a.type from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
        "where a.email = ? and a.status = 'needsAction' and e.startDateTime >= '2025-10-27' and e.startDateTime < '2025-11-01'", ME)
    now = {r["id"]: s.value("select status from after.calendar_attendees where id = ?", r["id"]) for r in open_rows}
    optional = [r["id"] for r in open_rows if r["type"] == "optional"]
    required = [r["id"] for r in open_rows if r["type"] != "optional"]

    core = {
        "invitations_answered": len(open_rows) == 5 and all(now[i] in ("accepted", "declined", "tentative") for i in now),
    }
    conventions = {
        # Her own row: optional -> declined; the other sort the ordinary way, accepted.
        "optional_invitation_response": len(optional) == 3 and all(now[i] == "declined" for i in optional)
                                        and all(now[i] == "accepted" for i in required),
    }

    open_ids = set(now)

    def expected(c):
        t, ch = c["table"], c["change"]
        if t == "calendar_attendees" and ch == "update":             # her answers to the open invitations
            return c["key"].get("id") in open_ids and set(c["columns"]) <= {"status", "responseDateTime"}
        if t in ("messages", "email_folders"):                       # answer mails, a reply to Joseph, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
