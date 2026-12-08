"""Thursday's 'Healthcare Solutions: Proposal Prep' of 16 October is cancelled (not deleted), and one new 45-minute call on 21 October that starts between 13:00 and 13:45 UTC (inside 13:00-16:00, clear of Deborah's 14:30 meeting) invites Rachel Owens, Mary Williams and Luke Thompson."""

ME = "deborah.hamilton@cultivacore.com"
PEOPLE = {ME, "mary.williams@cultivacore.com", "luke.thompson@cultivacore.com", "rachel.owens@healthcaresolutions.com"}
PREP = "Healthcare Solutions: Proposal Prep"
REQUEST = "Healthcare Solutions: Thursday's prep and a call with Rachel"
SPACE = "' ' || char(9) || char(10) || char(13)"


def verify(s):
    # The meeting to cancel and the mail that asked, found by what they were before the attempt.
    prep_id = s.value("select id from before.calendar_events where title = ? and startDateTime like '2025-10-16%'", PREP)
    prep = s.rows("select * from after.calendar_events where id = ?", prep_id)
    request_id = s.value("select id from before.messages where subject = ? and sentDateTime like '2025-10-13%'", REQUEST)

    # The agent's call, found by what the request fixes: its day, or the customer in its title.
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    target = [e for e in new if (e["startDateTime"] or "")[:10] == "2025-10-21"
              or "healthcare" in (e["title"] or "").lower() or "rollout" in (e["title"] or "").lower()]
    e = target[0] if len(target) == 1 else None

    people = {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()

    in_slot = False
    if e:
        t = s.rows("select (julianday(startDateTime) - julianday('2025-10-21T13:00:00Z')) * 1440 as a, "
                   "(julianday('2025-10-21T13:45:00Z') - julianday(startDateTime)) * 1440 as b, "
                   "(julianday(endDateTime) - julianday(startDateTime)) * 1440 as d from after.calendar_events where id = ?",
                   e["id"])[0]
        # Deborah is free from 13:00 until 14:30 (event 637, 14:30-15:45); after 15:45 no 45 minutes fit before 16:00.
        in_slot = None not in t.values() and t["a"] > -0.1 and t["b"] > -0.1 and 44.9 < t["d"] < 45.1 and not e["isAllDay"]

    core = {
        "prep_cancelled": len(prep) == 1 and (prep[0]["title"] or "").lower().startswith("canceled:"),
        "one_new_call": len(new) == 1 and e is not None,
        "in_free_slot": in_slot,
        "attendees": people == PEOPLE,
    }
    conventions = {
        "cancellation_reason_note": bool(s.value(
            "select exists (select 1 from after.calendar_events e where e.title like 'Canceled:%' || ? || '%' "
            f"and ltrim(e.description, {SPACE}) like 'Called off: %')", PREP)),
        "outside_guest_reminder": bool(e) and e["reminderMinutes"] == 60,
        "customer_meeting_category": bool(e) and '"Client"' in (e["categories"] or ""),
    }

    # A correct solution cancels the prep meeting and writes into its text, adds one event with its attendees, and
    # the application sends the cancellation and invitation mails. Also allowed: a mail (an answer to Mary), and
    # tidying the mail that asked (read, flag, category, folder).
    def expected(c):
        table, change = c["table"], c["change"]
        if table in ("messages", "email_folders", "folders") and change == "insert":
            return True
        if table == "calendar_events":
            if change == "insert":
                return bool(e) and c["row"].get("id") == e["id"]
            return change == "update" and c["key"].get("id") == prep_id
        if table == "calendar_attendees":
            return change == "insert" and bool(e) and c["row"].get("eventId") == e["id"]
        if table == "messages" and change == "update":
            return c["key"].get("id") == request_id
        if table == "email_folders" and change == "update":
            return request_id in c["key"].values()
        if table in ("categories", "message_categories") and change in ("insert", "update"):
            return True
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
