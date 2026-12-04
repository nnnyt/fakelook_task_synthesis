"""w02-t1: Deborah's four open invitations of 20 to 24 October are answered - accepted where she is a required attendee, tentative where she is an optional one - and nothing else is changed."""

ME = "deborah.hamilton@cultivacore.com"
# The open invitations of the week, found by what they are in `before`: title and day.
WEEK = {
    "kickoff": ("Returns Portal: Warehouse Pilot Kickoff", "2025-10-20"),
    "carrier": ("Carrier Performance Review - October", "2025-10-21"),
    "tracking": ("Order Tracking Dashboard: Operations Requirements", "2025-10-23"),
    "capacity": ("Q4 Fulfilment Capacity Planning", "2025-10-24"),
}


def verify(s):
    rows = {}      # name -> her attendee row before the attempt
    after = {}     # name -> her attendee row after it (None when it is gone)
    for name, (title, day) in WEEK.items():
        found = s.rows(
            "select a.id, a.type, a.status from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
            "where e.title = ? and substr(e.startDateTime, 1, 10) = ? and lower(a.email) = ?", title, day, ME)
        rows[name] = found[0] if len(found) == 1 else None
        now = s.rows("select id, type, status from after.calendar_attendees where id = ?", rows[name]["id"]) if rows[name] else []
        after[name] = now[0] if now else None
    status = {name: (r["status"] if r else None) for name, r in after.items()}
    # The request fixes the week and "not answered yet"; the type of her row says which of the four is which.
    required = [n for n in WEEK if rows[n] and rows[n]["type"] == "required"]
    optional = [n for n in WEEK if rows[n] and rows[n]["type"] == "optional"]
    core = {
        "setup_found": all(rows.values()) and len(required) == 2 and len(optional) == 2,
        "all_four_answered": all(status[n] in ("accepted", "tentative", "declined") for n in WEEK),
        # Where she is a required attendee the answer is the ordinary one.
        "required_ones_accepted": len(required) == 2 and all(status[n] == "accepted" for n in required),
    }
    conventions = {
        # check: email = '{me_email}' and type = 'optional' and status = 'tentative', on her own row of each such event
        "optional_invitation_response": len(optional) == 2 and all(
            after[n] and after[n]["type"] == "optional" and status[n] == "tentative" for n in optional),
    }
    # A correct solution changes the status of her four attendee rows; the application writes a response mail
    # for each answer. A mail of her own (an answer to Grace) is no fault. Everything else is: an answer to an
    # invitation outside the week or to one she had answered, a changed or deleted event.
    mine = {r["id"] for r in rows.values() if r}
    unexpected = []
    for c in s.changes:
        kind = (c["table"], c["change"])
        if kind == ("calendar_attendees", "update") and c["key"].get("id") in mine \
                and set(c["columns"]) <= {"status", "responseDateTime"}:
            continue
        if kind in (("messages", "insert"), ("email_folders", "insert")):
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
