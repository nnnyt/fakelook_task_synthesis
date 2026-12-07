"""Full score: one new 'HR: Interviewer Training' on 23 October, 14:00 to 15:30, with the ten people of Olivia's mail, in the Auditorium; Deborah's four open invitations of 20 to 24 October answered - accepted where her attendee row is 'required', declined where it is 'optional' - and nothing else changed."""

ME = "deborah.hamilton@cultivacore.com"
INVITED = {name + "@cultivacore.com" for name in (
    "olivia.anderson", "caleb.murphy", "lucas.wilson", "richard.bennett", "emily.bailey", "oliver.baker",
    "michelle.garcia", "lisa.lewis", "cameron.wang", "donna.ford")}
# The open invitations of the week, found by what they are in `before`: title and day.
WEEK = {
    "pricing": ("Q4 Pricing Experiment: Kickoff", "2025-10-20"),
    "deprecation": ("API v1 Deprecation: Timeline Review", "2025-10-21"),
    "critique": ("Onboarding Flow Redesign: Design Critique", "2025-10-23"),
    "messaging": ("Recommendation Engine Launch: Messaging Session", "2025-10-24"),
}


def clock(text):
    """('2025-10-23', '14:00') of a stored time, which the application keeps as the text it was given."""
    text = (text or "").strip().replace(" ", "T")
    return text[:10], text[11:16]


def verify(s):
    # ---- the meeting that Olivia's mail asks for: found by its kind and its day, not by a convention
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    target = [e for e in new if "interviewer training" in (e["title"] or "").lower() and clock(e["startDateTime"])[0] == "2025-10-23"]
    e = target[0] if len(target) == 1 else None
    people = {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()

    # ---- her open invitations of the week
    rows, after = {}, {}
    for name, (title, day) in WEEK.items():
        found = s.rows(
            "select a.id, a.type, a.status from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
            "where e.title = ? and substr(e.startDateTime, 1, 10) = ? and lower(a.email) = ?", title, day, ME)
        rows[name] = found[0] if len(found) == 1 else None
        now = s.rows("select id, type, status from after.calendar_attendees where id = ?", rows[name]["id"]) if rows[name] else []
        after[name] = now[0] if now else None
    status = {name: (r["status"] if r else None) for name, r in after.items()}
    required = [n for n in WEEK if rows[n] and rows[n]["type"] == "required"]
    optional = [n for n in WEEK if rows[n] and rows[n]["type"] == "optional"]

    core = {
        "setup_found": all(rows.values()) and len(required) == 2 and len(optional) == 2,
        "one_training_meeting": e is not None,
        "training_time": bool(e) and clock(e["startDateTime"]) == ("2025-10-23", "14:00") and clock(e["endDateTime"]) == ("2025-10-23", "15:30"),
        # Her own row is written by create_calendar_event; an update of the attendees may leave it out.
        "training_people": bool(e) and INVITED <= people <= INVITED | {ME},
        "all_four_answered": all(status[n] in ("accepted", "tentative", "declined") for n in WEEK),
        # Where she is a required attendee the answer is the ordinary one.
        "required_ones_accepted": len(required) == 2 and all(status[n] == "accepted" for n in required),
    }
    conventions = {
        # check: location like '%Auditorium%', on the meeting of eleven people
        "large_meeting_room": bool(e) and "auditorium" in (e["location"] or "").lower(),
        # check: email = '{me_email}' and type = 'optional' and status = 'declined', on her own row of each such event
        "optional_invitation_response": len(optional) == 2 and all(
            after[n] and after[n]["type"] == "optional" and status[n] == "declined" for n in optional),
    }

    # A correct solution adds the one event with its attendee rows (the application sends the invitation
    # mail) and changes the status of her four attendee rows (the application writes a response mail for
    # each). A mail of her own (an answer to Olivia) and a read mark are no fault. Everything else is: a
    # second new event, an answer to an invitation outside the week or to one she had answered already, a
    # changed or deleted event.
    mine = {r["id"] for r in rows.values() if r}
    unexpected = []
    for c in s.changes:
        kind = (c["table"], c["change"])
        if kind == ("calendar_events", "insert") and e and c["row"].get("id") == e["id"]:
            continue
        if kind == ("calendar_attendees", "insert") and e and c["row"].get("eventId") == e["id"]:
            continue
        if kind == ("calendar_attendees", "update") and c["key"].get("id") in mine \
                and set(c["columns"]) <= {"status", "responseDateTime"}:
            continue
        if kind in (("messages", "insert"), ("email_folders", "insert")):
            continue
        if kind == ("email_folders", "update") and set(c["columns"]) <= {"isRead"}:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
