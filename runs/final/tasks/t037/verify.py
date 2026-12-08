"""The four invitations of the launch week (20-24 October) that Deborah had not answered are answered: declined where she is an optional attendee (the press briefing dry run, the war room walkthrough), accepted where she is required (the kickoff, the go-to-market review)."""

ME = "deborah.hamilton@cultivacore.com"


def verify(s):
    # The open invitations of the launch week, found by what they are before the attempt: her own row, not answered.
    open_rows = s.rows(
        "select a.id, a.type, a.eventId from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
        "where a.email = ? and a.status = 'needsAction' and e.startDateTime >= '2025-10-20' and e.startDateTime < '2025-10-25'", ME)
    now = {r["id"]: s.value("select status from after.calendar_attendees where id = ?", r["id"]) for r in open_rows}
    optional = [r["id"] for r in open_rows if r["type"] == "optional"]
    required = [r["id"] for r in open_rows if r["type"] != "optional"]
    events = [r["eventId"] for r in open_rows]
    kept = [i for i in events if s.value("select count(*) from after.calendar_events where id = ?", i)]

    core = {
        "four_open_invitations": len(open_rows) == 4 and len(optional) == 2,
        "all_answered": len(open_rows) == 4 and all(now[i] in ("accepted", "declined", "tentative") for i in now),
        "sessions_kept": len(kept) == len(events),
    }
    conventions = {
        # Her own row: optional -> declined; the other sort the ordinary way, accepted.
        "optional_invitation_response": len(optional) == 2 and all(now[i] == "declined" for i in optional)
                                        and len(required) == 2 and all(now[i] == "accepted" for i in required),
    }

    open_ids = set(now)

    def expected(c):
        t, ch = c["table"], c["change"]
        if t == "calendar_attendees" and ch == "update":
            if c["key"].get("id") in open_ids:                       # her answers to the open invitations
                return set(c["columns"]) <= {"status", "responseDateTime"}
            return set(c["columns"]) <= {"responseDateTime"}         # the same answer given once more changes nothing
        if t in ("messages", "email_folders"):                       # the answer mails, a reply to Caleb, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
