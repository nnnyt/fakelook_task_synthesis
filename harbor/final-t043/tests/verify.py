"""Three new entries on 23 October: Deborah's doctor's appointment 14:00-16:00 with nobody else, on the Work Calendar;
the one-hour 'Reporting Module Design Review' inside 13:00-17:00 clear of the appointment and of her meetings, with
Gabriel Lopez, Emily Bailey and Lisa Lewis, who got 'Agenda: <title>' with Olivia Anderson in cc; and the 45-minute
demo with Noah Tucker and Mary Williams inside 09:00-12:00 clear of her 10:30 meeting, with the category 'Customer'."""
import re

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
DAY = "2025-10-23"
REVIEW_PEOPLE = ["gabriel.lopez" + D, "emily.bailey" + D, "lisa.lewis" + D]
GUEST = "noah.tucker@amazon.com"
DEMO_PEOPLE = [GUEST, "mary.williams" + D]
KEEPER = "olivia.anderson" + D
REVIEW_TITLE = "reporting module design review"


def clock(text):
    """'2025-10-23T11:45:00Z', '2025-10-23 11:45' or '...T11:45:00.000+00:00' -> ('2025-10-23', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?)?$", (text or "").strip())
    return (m.group(1), int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else (None, None)


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people = {e["id"]: {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])}
              for e in new}

    # The three entries, found by who is in them (what the request and the mail fix), not by a convention.
    def pick(test):
        found = [e for e in new if test(e)]
        return found[0] if len(found) == 1 else None

    demo = pick(lambda e: GUEST in people[e["id"]])
    review = pick(lambda e: GUEST not in people[e["id"]] and any(p in people[e["id"]] for p in REVIEW_PEOPLE))
    away = pick(lambda e: people[e["id"]] <= {ME})

    def span(e):
        if e is None or e["isAllDay"]:
            return None
        (d1, a), (d2, b) = clock(e["startDateTime"]), clock(e["endDateTime"])
        return (a, b) if d1 == DAY and d2 == DAY and a is not None and b is not None else None

    # What Deborah had on that day before (10:30-11:45 and 17:45-19:30 in the base data), and the appointment.
    busy = [(clock(r["startDateTime"])[1], clock(r["endDateTime"])[1]) for r in s.rows(
        "select e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
        "where lower(a.email) = ? and substr(e.startDateTime, 1, 10) = ? and e.isAllDay = 0", ME, DAY)]
    busy.append((14 * 60, 16 * 60))

    def clear(t):
        return all(t[1] <= a or b <= t[0] for a, b in busy)

    def single(e):
        return e is not None and not s.rows("select 1 from after.recurrence_rules where eventId = ?", e["id"])

    a, r, d = span(away), span(review), span(demo)
    core = {
        "three_entries": len(new) == 3 and None not in (away, review, demo),
        "appointment_time": a is not None and 12 * 60 <= a[0] <= 14 * 60 and 16 * 60 <= a[1] <= 18 * 60 and single(away),
        "review_is_the_review": review is not None and "review" in (review["title"] or "").lower(),
        "review_time": r is not None and r[1] - r[0] == 60 and 13 * 60 <= r[0] and r[1] <= 17 * 60 and clear(r) and single(review),
        "review_people": review is not None and people[review["id"]] == {ME, *REVIEW_PEOPLE},
        "demo_time": d is not None and d[1] - d[0] == 45 and 9 * 60 <= d[0] and d[1] <= 12 * 60 and clear(d) and single(demo),
        "demo_people": demo is not None and people[demo["id"]] == {ME, *DEMO_PEOPLE},
    }

    # absence_entry_calendar: the appointment is on the Work Calendar.
    work = s.value("select id from before.calendars where name = 'Work Calendar'")
    on_work = away is not None and str(away["calendarId"]) == str(work)

    # customer_meeting_category: the demo carries the category 'Customer'.
    customer = demo is not None and '"customer"' in (demo["categories"] or "").lower()

    # review_preread_mail: every invited person is in 'to' of a sent mail 'Agenda: <title of the review>' with Olivia in cc.
    titles = {REVIEW_TITLE} | ({(review["title"] or "").strip().lower()} if review and (review["title"] or "").strip() else set())
    mails = [m for m in s.rows("select subject, toRecipients, ccRecipients from after.messages where isDraft = 0 "
                               "and id not in (select id from before.messages)")
             if re.match(r"\s*agenda: ", (m["subject"] or "").lower()) and any(t in (m["subject"] or "").lower() for t in titles)]
    agenda = review is not None and all(
        any(p in (m["toRecipients"] or "").lower() and KEEPER in (m["ccRecipients"] or "").lower() for m in mails)
        for p in REVIEW_PEOPLE)

    conventions = {
        "absence_entry_calendar": on_work,
        "customer_meeting_category": customer,
        "review_preread_mail": agenda,
    }

    new_ids = {e["id"] for e in new}

    def expected(c):
        t, ch = c["table"], c["change"]
        row = c.get("row") or {}
        if t == "calendar_events":
            return ch == "insert"                                   # a fourth new entry fails three_entries
        if t == "calendar_attendees":
            return ch == "insert" and row.get("eventId") in new_ids
        if t in ("messages", "email_folders"):                      # invitations, the agenda mail, an answer to Lucas, tidying his mail
            return ch in ("insert", "update")
        if t in ("folders", "categories", "message_categories"):
            return ch in ("insert", "update")
        return False

    unexpected = [c for c in s.changes if not expected(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
