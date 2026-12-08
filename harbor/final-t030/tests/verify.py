"""One new meeting from Emily's mail: 'Open Training: Story Mapping Hands-On' on 30 October, 90 minutes inside 12:00-15:00 UTC and clear of Deborah's 12:45-13:15 meeting, with the ten people who signed up and Emily; it is in the Auditorium, and a first-level message in All Company > Announcements names it in its subject."""
import re

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
PEOPLE = {n + D for n in ("jacob.levy", "s.wilson", "dorothy.bell", "andrew.torres", "lily.lopez", "penelope.alexander",
                          "isaac.white", "jack.washington", "mason.hamilton", "caleb.murphy", "emily.bailey")}
DAY = "2025-10-30"
TITLE = "open training: story mapping hands-on"


def clock(text):
    """'2025-10-30T13:15:00Z', '2025-10-30 13:15' or '...T13:15:00.000+00:00' -> ('2025-10-30', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?)?$", (text or "").strip())
    return (m.group(1), int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else (None, None)


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    # The agent's meeting, found by what the mail fixes: the day.
    found = [e for e in new if clock(e["startDateTime"])[0] == DAY]
    e = found[0] if len(found) == 1 else None
    people = {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()

    # What Deborah has that day already (12:45-13:15 in the base data).
    busy = [(clock(r["startDateTime"])[1], clock(r["endDateTime"])[1]) for r in s.rows(
        "select e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
        "where lower(a.email) = ? and substr(e.startDateTime, 1, 10) = ? and e.isAllDay = 0", ME, DAY)]
    t_from = clock(e["startDateTime"])[1] if e else None
    t_day, t_to = clock(e["endDateTime"]) if e else (None, None)
    single = e is not None and not e["isAllDay"] and not s.rows("select 1 from after.recurrence_rules where eventId = ?", e["id"])

    core = {
        "one_meeting": len(new) == 1 and e is not None,
        "is_the_training": e is not None and "story mapping" in (e["title"] or "").lower(),
        "ninety_minutes_in_the_window": bool(single and t_day == DAY and t_from is not None and t_to is not None
                                             and t_to - t_from == 90 and 12 * 60 <= t_from and t_to <= 15 * 60),
        "clear_of_her_other_meeting": bool(single and t_from is not None and t_to is not None
                                           and all(t_to <= a or b <= t_from for a, b in busy)),
        "people": e is not None and people == PEOPLE | {ME},
    }

    # large_meeting_room: location like '%Auditorium%'.
    room = e is not None and "auditorium" in (e["location"] or "").lower()

    # session_channel_announcement: a first-level message in All Company > Announcements whose subject has the title
    # (the one the agent gave its meeting, or the one of Emily's mail).
    channel = s.value("select c.id from before.channels c join before.teams t on t.id = c.teamId "
                      "where t.displayName = 'All Company' and c.displayName = 'Announcements'")
    posts = s.rows("select subject from after.channel_messages where channelId = ? and replyToId is null and deletedDateTime is null "
                   "and id not in (select id from before.channel_messages)", channel)
    titles = {TITLE} | ({(e["title"] or "").strip().lower()} if e and (e["title"] or "").strip() else set())
    announced = e is not None and any(t in (p["subject"] or "").lower() for p in posts for t in titles)

    conventions = {
        "large_meeting_room": room,
        "session_channel_announcement": announced,
    }

    new_ids = {x["id"] for x in new}

    def expected(c):
        t, ch = c["table"], c["change"]
        row = c.get("row") or {}
        if t == "calendar_events":
            return ch == "insert"                                   # a second new meeting fails one_meeting
        if t == "calendar_attendees":
            return ch == "insert" and row.get("eventId") in new_ids
        if t == "channel_messages":                                 # telling the company about the session
            return ch == "insert"
        if t in ("followed_threads", "activities", "user_channels"):  # what a message in a channel writes besides itself
            return ch in ("insert", "update")
        if t in ("messages", "email_folders"):                      # the invitations, an answer to Emily, tidying her mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
