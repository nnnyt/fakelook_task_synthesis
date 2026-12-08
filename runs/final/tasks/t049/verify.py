"""Thursday's 'Escalation Queue Review' of 16 October is cancelled (not deleted), and one new two-hour 'Support Playbook Workshop' on 22 October inside 11:00-16:00 UTC, clear of Deborah's meetings (start 11:30-14:00), invites Matthew Kelly and the nine people of his mail."""

ME = "deborah.hamilton@cultivacore.com"
PEOPLE = {ME, "matthew.kelly@cultivacore.com", "jacob.levy@cultivacore.com", "s.wilson@cultivacore.com",
          "lucas.fernandez@cultivacore.com", "emily.bailey@cultivacore.com", "gabriel.lopez@cultivacore.com",
          "mark.clark@cultivacore.com", "ella.chen@cultivacore.com", "isaac.white@cultivacore.com",
          "logan.foster@cultivacore.com"}
REVIEW = "Escalation Queue Review"
REQUEST = "Thursday's escalation review and the playbook workshop"
SPACE = "' ' || char(9) || char(10) || char(13)"


def verify(s):
    # The meeting to cancel and the mail that asked, found by what they were before the attempt.
    review_id = s.value("select id from before.calendar_events where title = ? and startDateTime like '2025-10-16%'", REVIEW)
    review = s.rows("select * from after.calendar_events where id = ?", review_id)
    request_id = s.value("select id from before.messages where subject = ? and sentDateTime like '2025-10-13%'", REQUEST)

    # The agent's workshop, found by what the request fixes: its name or its day.
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    target = [e for e in new if "playbook" in (e["title"] or "").lower() or (e["startDateTime"] or "")[:10] == "2025-10-22"]
    e = target[0] if len(target) == 1 else None

    def guests(event):
        return {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", event["id"])}

    in_slot = False
    if e:
        t = s.rows("select (julianday(startDateTime) - julianday('2025-10-22T11:30:00Z')) * 1440 as a, "
                   "(julianday('2025-10-22T14:00:00Z') - julianday(startDateTime)) * 1440 as b, "
                   "(julianday(endDateTime) - julianday(startDateTime)) * 1440 as d from after.calendar_events where id = ?",
                   e["id"])[0]
        # Deborah is busy until 11:30 (the weekly meeting, and the sprint planning until 11:15) and free until 16:30.
        in_slot = None not in t.values() and t["a"] > -0.1 and t["b"] > -0.1 and 119.9 < t["d"] < 120.1

    core = {
        "review_cancelled": len(review) == 1 and (review[0]["title"] or "").lower().startswith("canceled:"),
        "one_new_meeting": len(new) == 1 and e is not None,
        "in_free_slot": in_slot,
        "attendees": bool(e) and guests(e) == PEOPLE,
    }
    conventions = {
        "cancellation_reason_note": bool(s.value(
            "select exists (select 1 from after.calendar_events e where e.title like 'Canceled:%' || ? || '%' "
            f"and ltrim(e.description, {SPACE}) like 'Cancellation note: %')", REVIEW)),
        "large_meeting_room": bool(e) and "auditorium" in (e["location"] or "").lower(),
    }

    # A correct solution cancels the review and writes into its text, adds one event with its attendees, and the
    # application sends the cancellation and invitation mails. Also allowed: a mail (an answer to Matthew), and
    # tidying the mail that asked (flag, category, folder).
    def expected(c):
        table, change = c["table"], c["change"]
        if table in ("messages", "email_folders", "folders") and change == "insert":
            return True
        if table == "calendar_events":
            if change == "insert":
                return bool(e) and c["row"].get("id") == e["id"]
            return change == "update" and c["key"].get("id") == review_id
        if table == "calendar_attendees":
            return change == "insert" and bool(e) and c["row"].get("eventId") == e["id"]
        if table == "messages" and change == "update":
            return c["key"].get("id") == request_id
        if table == "email_folders" and change == "update":
            return request_id in c["key"].values()
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
