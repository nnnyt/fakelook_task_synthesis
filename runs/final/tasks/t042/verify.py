"""Matthew's three things: one card for Aoife Brennan (Professional Services LLC, Dublin office) with office location EMEA;
the 45-minute 'After-Hours Partner Support: Launch Review' on 24 October inside 10:00-13:00 and clear of Deborah's
10:45-11:30 meeting, with Matthew, Jacob and Stephanie (s.wilson), who each got a mail 'Agenda: <its title>' with
Lucas Fernandez in cc; and the weekly Wednesday 'After-Hours Partner Check-in' 14:00-14:30 from 22 October with Aoife,
Matthew and Jacob, ending on the day of its eighth meeting (10 to 16 December)."""
import json
import re

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
AOIFE = "aoife.brennan@proservicesllc.com"
REVIEW_PEOPLE = ["matthew.kelly" + D, "jacob.levy" + D, "s.wilson" + D]
SERIES_PEOPLE = [AOIFE, "matthew.kelly" + D, "jacob.levy" + D]
LOG = "lucas.fernandez" + D
REVIEW_TITLE = "after-hours partner support: launch review"
REGION = "EMEA"


def clock(text):
    """'2025-10-24T11:45:00Z', '2025-10-24 11:45' or '...T11:45:00.000+00:00' -> ('2025-10-24', minutes of the day), UTC."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}):(\d{2})(?::\d{2}(?:\.\d+)?)?\s*(Z|[+-]00:?00)?)?$", (text or "").strip())
    return (m.group(1), int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else (None, None)


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    # ---- the card ----
    cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    mine = [c for c in cards if "brennan" in (c["displayName"] or "").lower() or AOIFE in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None
    address = _json(c["businessAddress"], {}) if c else {}
    country = str(address.get("countryOrRegion") or "").strip().lower()
    whole = " ".join(str(v) for v in address.values()).lower()
    phones = (_json(c["businessPhones"], []) + [c["mobilePhone"] or ""]) if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]

    # ---- the meetings ----
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people = {e["id"]: {r["email"].strip().lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])}
              for e in new}
    rules = {e["id"]: s.rows("select * from after.recurrence_rules where eventId = ?", e["id"]) for e in new}

    def only(day):
        found = [e for e in new if clock(e["startDateTime"])[0] == day]
        return found[0] if len(found) == 1 else None

    review, series = only("2025-10-24"), only("2025-10-22")

    # The review: 45 minutes inside 10:00-13:00, not across what Deborah has that day (10:45-11:30 in the base data).
    busy = [(clock(r["startDateTime"])[1], clock(r["endDateTime"])[1]) for r in s.rows(
        "select e.startDateTime, e.endDateTime from before.calendar_events e join before.calendar_attendees a on a.eventId = e.id "
        "where lower(a.email) = ? and substr(e.startDateTime, 1, 10) = '2025-10-24' and e.isAllDay = 0", ME)]
    r_from = clock(review["startDateTime"])[1] if review else None
    r_day, r_to = clock(review["endDateTime"]) if review else (None, None)
    review_time = (review is not None and not review["isAllDay"] and r_day == "2025-10-24" and r_from is not None
                   and r_to is not None and r_to - r_from == 45 and 10 * 60 <= r_from and r_to <= 13 * 60
                   and all(r_to <= a or b <= r_from for a, b in busy) and not rules[review["id"]])

    pattern = _json(rules[series["id"]][0]["pattern"], {}) if series and rules[series["id"]] else {}
    days = [str(d).lower() for d in pattern.get("daysOfWeek") or []]
    series_time = (series is not None and not series["isAllDay"]
                   and clock(series["startDateTime"]) == ("2025-10-22", 14 * 60)
                   and clock(series["endDateTime"]) == ("2025-10-22", 14 * 60 + 30)
                   and pattern.get("type") == "weekly" and int(pattern.get("interval") or 1) == 1
                   and days in ([], ["wednesday"]))

    core = {
        "one_card": c is not None,
        "card_name": bool(c) and "aoife" in (c["displayName"] or "").lower() and "brennan" in (c["displayName"] or "").lower(),
        "card_email": bool(c) and any(str(e.get("address", "")).strip().lower() == AOIFE
                                      for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        "card_company": bool(c) and (c["companyName"] or "").strip().lower() == "professional services llc",
        "card_phone": any(d.endswith("15550142") for d in digits),
        "card_address": bool(c) and country in ("ireland", "republic of ireland", "ie") and "dublin" in whole
                        and "grand canal" in whole and re.search(r"d02\s*x285", whole) is not None,
        "two_meetings": len(new) == 2 and review is not None and series is not None,
        "review_is_the_review": review is not None and "review" in (review["title"] or "").lower(),
        "review_time": review_time,
        "review_people": review is not None and people[review["id"]] == {ME, *REVIEW_PEOPLE},
        "series_is_the_check_in": series is not None and "check-in" in (series["title"] or "").lower().replace("check in", "check-in"),
        "series_time": series_time,
        "series_people": series is not None and people[series["id"]] == {ME, *SERIES_PEOPLE},
    }

    # review_preread_mail: each of the three is in 'to' of a sent mail 'Agenda: <title of the review>', Lucas in cc.
    titles = {REVIEW_TITLE} | ({(review["title"] or "").strip().lower()} if review and (review["title"] or "").strip() else set())
    mails = [m for m in s.rows("select subject, toRecipients, ccRecipients from after.messages where isDraft = 0 "
                               "and id not in (select id from before.messages)")
             if re.match(r"\s*agenda: ", (m["subject"] or "").lower())
             and any(t in (m["subject"] or "").lower() for t in titles)]
    agenda = review is not None and all(
        any(p in (m["toRecipients"] or "").lower() and LOG in (m["ccRecipients"] or "").lower() for m in mails)
        for p in REVIEW_PEOPLE)

    # series_end_date: the range ends 49 to 55 days after the first meeting.
    rng = _json(rules[series["id"]][0]["range"], {}) if series and rules[series["id"]] else {}
    ends = rng.get("type") == "endDate" and "2025-12-10" <= str(rng.get("endDate") or "")[:10] <= "2025-12-16"

    conventions = {
        "review_preread_mail": agenda,
        "foreign_contact_office_location": bool(c) and (c["officeLocation"] or "").strip() == REGION
                                           and country not in ("", "united states"),
        "series_end_date": series is not None and ends,
    }

    new_ids = {e["id"] for e in new}
    request = s.value("select id from before.messages where subject = 'After-hours support partner: three things for you'")

    def expected(ch):
        t, kind = ch["table"], ch["change"]
        row = ch.get("row") or {}
        if t == "contacts":                                         # the one new card; a second fails one_card
            return kind == "insert"
        if t == "calendar_events":                                  # a third meeting fails two_meetings
            return kind == "insert"
        if t in ("calendar_attendees", "recurrence_rules"):
            return kind == "insert" and row.get("eventId") in new_ids
        if t in ("messages", "email_folders"):                      # invitations, mails to the people, an answer to Matthew
            if kind == "insert":
                return True
            if kind == "update":
                key = ch.get("key", {})
                return key.get("id") == request or key.get("emailId") == request
            return False
        if t in ("folders", "categories", "message_categories"):    # counters, tidying Matthew's mail
            return kind in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
