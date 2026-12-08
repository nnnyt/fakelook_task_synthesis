"""Two new meetings from Owen's mail: the 45-minute 'Returns Portal Post-Launch Review' on 23 October inside 10:00-13:00 and clear of Deborah's 10:30-11:45 meeting, with Grace, Daniel, Isaac and Owen, who each got a mail 'Pre-read: <its title>'; and the brown bag on 28 October 12:00-12:45 with Logan and Owen, with a first-level message in All Company > Announcements whose subject names it."""
import re

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
REVIEW_PEOPLE = ["grace.watson" + D, "daniel.hall" + D, "isaac.white" + D, "owen.walker" + D]
SESSION_PEOPLE = ["logan.foster" + D, "owen.walker" + D]
REVIEW_TITLE = "returns portal post-launch review"
SESSION_TITLE = "brown bag: the returns portal in practice"


def clock(text):
    """'2025-10-23T11:45:00Z', '2025-10-23 11:45' or '...T11:45:00.000+00:00' -> ('2025-10-23', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?)?$", (text or "").strip())
    return (m.group(1), int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else (None, None)


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people = {e["id"]: {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])}
              for e in new}

    # The two meetings, found by what the mail fixes: the day of each.
    def only(day):
        found = [e for e in new if clock(e["startDateTime"])[0] == day]
        return found[0] if len(found) == 1 else None

    review, session = only("2025-10-23"), only("2025-10-28")

    # The review: 45 minutes inside 10:00-13:00, not across what Deborah has that day (10:30-11:45 in the base data).
    busy = [(clock(r["startDateTime"])[1], clock(r["endDateTime"])[1]) for r in s.rows(
        "select e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
        "where lower(a.email) = ? and substr(e.startDateTime, 1, 10) = '2025-10-23' and e.isAllDay = 0 and e.seriesMasterId is null", ME)]
    r_from = clock(review["startDateTime"])[1] if review else None
    r_day, r_to = clock(review["endDateTime"]) if review else (None, None)
    review_time = (review is not None and not review["isAllDay"] and r_day == "2025-10-23" and r_from is not None and r_to is not None
                   and r_to - r_from == 45 and 10 * 60 <= r_from and r_to <= 13 * 60
                   and all(r_to <= a or b <= r_from for a, b in busy))
    session_time = (session is not None and not session["isAllDay"]
                    and clock(session["startDateTime"]) == ("2025-10-28", 12 * 60)
                    and clock(session["endDateTime"]) == ("2025-10-28", 12 * 60 + 45))

    def single(e):
        return e is not None and not s.rows("select 1 from after.recurrence_rules where eventId = ?", e["id"])

    core = {
        "two_meetings": len(new) == 2 and review is not None and session is not None,
        "review_is_the_review": review is not None and "review" in (review["title"] or "").lower(),
        "review_time": review_time and single(review),
        "review_people": review is not None and people[review["id"]] == {ME, *REVIEW_PEOPLE},
        "session_is_the_brown_bag": session is not None and bool(re.search(r"brown.?bag|returns portal", (session["title"] or "").lower())),
        "session_time": session_time and single(session),
        "session_people": session is not None and people[session["id"]] == {ME, *SESSION_PEOPLE},
    }

    def titles(e, fixed):
        own = (e["title"] or "").strip().lower() if e else ""
        return {fixed} | ({own} if own else set())

    # review_preread_mail: each of the four people is in 'to' of a sent mail 'Pre-read: <title of the review>'.
    mails = [m for m in s.rows("select subject, toRecipients from after.messages where isDraft = 0 "
                               "and id not in (select id from before.messages)")
             if re.match(r"\s*pre-read: ", (m["subject"] or "").lower())
             and any(t in (m["subject"] or "").lower() for t in titles(review, REVIEW_TITLE))]
    preread = review is not None and all(any(p in (m["toRecipients"] or "").lower() for m in mails) for p in REVIEW_PEOPLE)

    # session_channel_announcement: a first-level message in All Company > Announcements whose subject has the title.
    channel = s.value("select c.id from before.channels c join before.teams t on t.id = c.teamId "
                      "where t.displayName = 'All Company' and c.displayName = 'Announcements'")
    posts = s.rows("select subject from after.channel_messages where channelId = ? and replyToId is null and deletedDateTime is null "
                   "and id not in (select id from before.channel_messages)", channel)
    announced = session is not None and any(t in (p["subject"] or "").lower() for p in posts for t in titles(session, SESSION_TITLE))

    conventions = {
        "review_preread_mail": preread,
        "session_channel_announcement": announced,
    }

    new_ids = {e["id"] for e in new}

    def expected(c):
        t, ch = c["table"], c["change"]
        row = c.get("row") or {}
        if t == "calendar_events":
            return ch == "insert"                                   # a third new meeting fails two_meetings
        if t == "calendar_attendees":
            return ch == "insert" and row.get("eventId") in new_ids
        if t == "channel_messages":                                 # the message about the session, where such messages go
            return ch == "insert" and row.get("channelId") == channel
        if t in ("followed_threads", "activities", "user_channels"):  # what a message in a channel writes besides itself
            return ch in ("insert", "update")
        if t in ("messages", "email_folders"):                      # invitations, mails to the people, an answer to Owen, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
