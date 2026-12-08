"""Three new calendar entries from Owen's mail: the one-hour 'Vendor Onboarding Walkthrough' on 29 October inside 14:00-17:00 clear of the 15:30 interview meeting, with Owen and Grace, and named in a reply to the 'Upcoming sessions' message of All Company > Announcements; a weekly check-in on Thursdays 15:00-15:30 from 30 October with Owen, Grace and Daniel that ends after its eighth meeting; and Deborah's day away on 31 October, alone, on the Team Calendar."""
import json, re

ME = "deborah.hamilton@cultivacore.com"
OWEN, GRACE, DANIEL = "owen.walker@cultivacore.com", "grace.watson@cultivacore.com", "daniel.hall@cultivacore.com"
SESSION_TITLE = "vendor onboarding walkthrough"


def clock(text):
    """'2025-10-29T14:00:00Z', '2025-10-29 14:00' or '...T14:00:00.000+00:00' -> ('2025-10-29', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?)?$", (text or "").strip())
    return (m.group(1), int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else (None, None)


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people = {e["id"]: {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])}
              for e in new}
    rules = {e["id"]: s.rows("select pattern, range from after.recurrence_rules where eventId = ?", e["id"]) for e in new}

    # The three entries, found by what the mail fixes: the day of each.
    def only(day):
        found = [e for e in new if clock(e["startDateTime"])[0] == day]
        return found[0] if len(found) == 1 else None

    session, series, away = only("2025-10-29"), only("2025-10-30"), only("2025-10-31")

    # The walkthrough: one hour inside 14:00-17:00, not across the meeting of 15:30-16:15 (event 620 of the base data).
    busy = [(clock(r["startDateTime"])[1], clock(r["endDateTime"])[1]) for r in s.rows(
        "select e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
        "where a.email = ? and substr(e.startDateTime, 1, 10) = '2025-10-29' and e.isAllDay = 0 and e.seriesMasterId is null", ME)]
    s_day, s_from = clock(session["startDateTime"]) if session else (None, None)
    s_end_day, s_to = clock(session["endDateTime"]) if session else (None, None)
    session_time = (session is not None and not session["isAllDay"] and s_end_day == "2025-10-29" and s_from is not None
                    and s_to - s_from == 60 and 14 * 60 <= s_from and s_to <= 17 * 60
                    and all(s_to <= a or b <= s_from for a, b in busy))

    # The check-in: a weekly series, Thursdays 15:00-15:30 from 30 October.
    rule = rules[series["id"]][0] if series and rules[series["id"]] else None
    pattern = json.loads(rule["pattern"]) if rule else {}
    rng = json.loads(rule["range"]) if rule else {}
    weekly = (pattern.get("type") == "weekly" and int(pattern.get("interval") or 1) == 1
              and [d.lower() for d in (pattern.get("daysOfWeek") or ["thursday"])] == ["thursday"])
    series_time = (series is not None and clock(series["startDateTime"]) == ("2025-10-30", 15 * 60)
                   and clock(series["endDateTime"]) == ("2025-10-30", 15 * 60 + 30))

    # The day away: the whole of 31 October (an all-day entry, or one that covers the working day), Deborah alone.
    a_from, a_to = (clock(away["startDateTime"]), clock(away["endDateTime"])) if away else ((None, None), (None, None))
    whole_day = away is not None and a_from[0] == "2025-10-31" and (
        bool(away["isAllDay"]) and a_to[0] in ("2025-10-31", "2025-11-01")
        or a_from[1] is not None and a_from[1] <= 9 * 60 and (a_to[0] == "2025-11-01" and a_to[1] == 0 or a_to[0] == "2025-10-31" and a_to[1] >= 17 * 60))

    core = {
        "three_entries": len(new) == 3 and None not in (session, series, away),
        "session_time": session_time,
        "session_people": session is not None and people[session["id"]] == {ME, OWEN, GRACE},
        "session_single": session is not None and not rules[session["id"]],
        "series_weekly": series is not None and weekly,
        "series_time": series_time,
        "series_people": series is not None and people[series["id"]] == {ME, OWEN, GRACE, DANIEL},
        "away_whole_day": whole_day and not rules[away["id"]],
        "away_alone": away is not None and people[away["id"]] <= {ME},
    }

    # session_channel_announcement: a reply to the first message of the standing thread, with the title of the session.
    channel = s.value("select c.id from before.channels c join before.teams t on t.id = c.teamId "
                      "where t.displayName = 'All Company' and c.displayName = 'Announcements'")
    thread = s.value("select id from before.channel_messages where channelId = ? and replyToId is null and subject = 'Upcoming sessions' "
                     "and deletedDateTime is null", channel)
    replies = s.rows("select bodyContent from after.channel_messages where channelId = ? and replyToId = ? and deletedDateTime is null "
                     "and id not in (select id from before.channel_messages)", channel, thread)
    titles = {SESSION_TITLE} | ({session["title"].strip().lower()} if session and (session["title"] or "").strip() else set())
    announced = any(t in (r["bodyContent"] or "").lower() for r in replies for t in titles)

    # series_end_date: an end date on the day of the eighth meeting, or any day before a ninth would take place.
    end = clock(rng.get("endDate"))[0] if rng.get("type") == "endDate" else None
    eight_weeks = series is not None and end is not None and "2025-12-18" <= end <= "2025-12-24"

    conventions = {
        "session_channel_announcement": announced,
        "series_end_date": eight_weeks,
        "absence_entry_calendar": away is not None and away["calendarId"] == s.value("select id from after.calendars where name = 'Team Calendar'"),
    }

    new_ids = {e["id"] for e in new}

    def expected(c):
        t, ch = c["table"], c["change"]
        row = c.get("row") or {}
        if t == "calendar_events":
            return ch == "insert"                                   # a fourth new entry fails three_entries
        if t in ("calendar_attendees", "recurrence_rules"):
            return ch == "insert" and row.get("eventId") in new_ids
        if t == "channel_messages":                                 # the note about the session, where the sessions are noted
            return ch == "insert" and row.get("channelId") == channel
        if t in ("followed_threads", "activities", "user_channels"):  # what a message in a channel writes besides itself
            return ch in ("insert", "update")
        if t in ("messages", "email_folders"):                      # invitation mails, an answer to Owen, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
