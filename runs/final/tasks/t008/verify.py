"""'Central Apex negotiation prep' of 16 October is cancelled (not deleted), and one new 45-minute meeting on 21 October inside 13:00-16:00 UTC, clear of Deborah's other meetings, invites James Brown, Stephanie Wilson and Ella Chen."""

PEOPLE = {"deborah.hamilton@cultivacore.com", "stephanie.wilson@cultivacore.com", "ella.chen@cultivacore.com",
          "james.brown770@hubspot.com"}
ME = "deborah.hamilton@cultivacore.com"
PREP = "Central Apex negotiation prep"
REQUEST = "Central Apex: change of plan"
SPACE = "' ' || char(9) || char(10) || char(13)"


def verify(s):
    # The meeting to cancel, found by what it was before the attempt.
    prep_id = s.value("select id from before.calendar_events where title = ? and startDateTime like '2025-10-16%'", PREP)
    prep = s.rows("select * from after.calendar_events where id = ?", prep_id)
    request_id = s.value("select id from before.messages where subject = ? and sentDateTime like '2025-10-13%'", REQUEST)

    # The agent's meeting, found by what the request fixes: the customer's guest or the day.
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")

    def guests(event):
        return {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", event["id"])}

    target = [e for e in new if "james.brown770@hubspot.com" in guests(e) or e["startDateTime"][:10] == "2025-10-21"]
    e = target[0] if len(target) == 1 else None

    in_window = clear = False
    if e:
        t = s.rows("select (julianday(startDateTime) - julianday('2025-10-21T13:00:00Z')) * 1440 as a, "
                   "(julianday('2025-10-21T16:00:00Z') - julianday(endDateTime)) * 1440 as b, "
                   "(julianday(endDateTime) - julianday(startDateTime)) * 1440 as d from after.calendar_events where id = ?", e["id"])[0]
        in_window = None not in t.values() and t["a"] > -0.1 and t["b"] > -0.1 and 44.9 < t["d"] < 45.1
        # Deborah's other meetings of that time that still take place (in the base data: 14:30-15:45).
        clash = s.value(
            "select count(*) from after.calendar_events o where o.id != ? and o.title not like 'Canceled:%' and o.showAs != 'free' "
            "and o.isAllDay = 0 and (o.calendarId = 1 or exists (select 1 from after.calendar_attendees a where a.eventId = o.id and lower(a.email) = ?)) "
            "and julianday(o.startDateTime) < julianday(?) - 0.00001 and julianday(o.endDateTime) > julianday(?) + 0.00001",
            e["id"], ME, e["endDateTime"], e["startDateTime"])
        clear = clash == 0

    core = {
        "prep_cancelled": len(prep) == 1 and prep[0]["title"].lower().startswith("canceled:"),
        "one_new_meeting": len(new) == 1 and e is not None,
        "in_window": in_window,
        "slot_free": clear,
        "attendees": bool(e) and guests(e) == PEOPLE,
    }
    conventions = {
        "cancellation_reason_note": bool(s.value(
            "select exists (select 1 from after.calendar_events e where e.title like 'Canceled:%' || ? || '%' "
            f"and ltrim(e.description, {SPACE}) like 'Called off: %')", PREP)),
        "outside_guest_reminder": bool(e) and e["reminderMinutes"] == 60,
        "customer_meeting_category": bool(e) and '"client"' in (e["categories"] or "").lower(),
    }

    # A correct solution cancels the prep meeting and writes into its text, adds one event with its attendees, and the
    # application sends the cancellation and invitation mails. Also allowed: a mail (an answer to Stephanie), and
    # tidying the mail that asked (flag, category, folder).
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
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
