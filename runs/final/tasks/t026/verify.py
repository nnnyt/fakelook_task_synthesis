"""One new contact card 'Mira Lindholm (Global Solutions Inc)' with the details of Mary Williams's mail, a sent mail 'New contact: Mira Lindholm ...' to Lucas Wilson, and one new 30-minute meeting on 20 October inside 13:00-16:00 UTC, clear of Deborah's other meetings, with Mira and Mary, in the category 'Customer'."""
import json
import re
from datetime import datetime, timedelta, timezone

ME = "deborah.hamilton@cultivacore.com"
MIRA = "mira.lindholm@globalsolutions.com"
MARY = "mary.williams@cultivacore.com"
LEAD = "lucas.wilson@cultivacore.com"
SHOWN = "Mira Lindholm (Global Solutions Inc)"


def loads(text, default):
    try:
        return json.loads(text) if text else default
    except ValueError:
        return default


def utc(text):
    """A stored time ('2025-10-20T13:00:00Z', '2025-10-20 13:00', '2025-10-20T15:00:00+02:00') as a UTC datetime, or None."""
    m = re.match(r"\s*(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?\s*(Z|[+-]\d{2}:?\d{2})?\s*$", str(text or ""))
    if not m:
        return None
    t = datetime.strptime(f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4) or '00'}", "%Y-%m-%d %H:%M:%S")
    zone = m.group(5)
    if zone and zone != "Z":
        sign = 1 if zone[0] == "+" else -1
        t -= sign * timedelta(hours=int(zone[1:3]), minutes=int(zone[-2:]))
    return t.replace(tzinfo=timezone.utc)


def verify(s):
    low = lambda v: re.sub(r"\s+", " ", str(v or "")).strip().lower()
    digits = lambda v: re.sub(r"\D", "", str(v or ""))

    # The agent's card, found by the person the request names (her name or her mail address).
    new_cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    cards = [c for c in new_cards if "lindholm" in low(c["displayName"]) or MIRA in low(c["emailAddresses"])]
    c = cards[0] if len(cards) == 1 else None
    phones = ([c["mobilePhone"]] + [p for p in loads(c["businessPhones"], []) if isinstance(p, str)]) if c else []

    # The agent's meeting, found by the guest the request names (her address among the attendees, or her name in the title).
    new_events = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    people_of = lambda e: {low(r["email"]) for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])}
    meetings = [e for e in new_events if MIRA in people_of(e) or "lindholm" in low(e["title"])]
    e = meetings[0] if len(meetings) == 1 else None
    people = people_of(e) if e else set()
    start, end = (utc(e["startDateTime"]), utc(e["endDateTime"])) if e else (None, None)
    day = lambda h, m=0: datetime(2025, 10, 20, h, m, tzinfo=timezone.utc)
    # Deborah's other meetings of that day, as the base data and the world have them.
    busy = [(utc(r["startDateTime"]), utc(r["endDateTime"])) for r in s.rows(
        "select startDateTime, endDateTime from before.calendar_events where isAllDay = 0 and showAs != 'free' "
        "and startDateTime < '2025-10-21' and endDateTime > '2025-10-20' "
        "and id in (select eventId from before.calendar_attendees where lower(email) = ?)", ME)]
    timed = bool(start and end)
    core = {
        "one_card": len(new_cards) == 1 and c is not None,
        "card_name": bool(c) and "mira" in low(c["displayName"]) and "lindholm" in low(c["displayName"]),
        "card_mail_address": bool(c) and MIRA in low(c["emailAddresses"]),
        "card_company": bool(c) and "global solutions" in low(c["companyName"]),
        "card_job_title": bool(c) and "head of data platforms" in low(c["jobTitle"]),
        "card_mobile": any(digits(p).endswith("3035550148") for p in phones),
        "one_meeting": len(new_events) == 1 and e is not None,
        "meeting_in_window": timed and day(13) <= start and end <= day(16) and end - start == timedelta(minutes=30),
        "meeting_slot_free": timed and len(busy) > 0 and all(b0 is None or b1 is None or end <= b0 or start >= b1 for b0, b1 in busy),
        "meeting_attendees": people == {ME, MIRA, MARY},
    }

    new_mails = s.rows("select * from after.messages where id not in (select id from before.messages)")
    reported = [m for m in new_mails if not m["isDraft"] and re.match(r"new contact:.*mira lindholm", low(m["subject"]))
                and LEAD in low(m["toRecipients"])]
    conventions = {
        # Judged on every card and every meeting the agent made for her, so that a second copy fails the core only.
        "external_contact_display_name": bool(cards) and all(re.sub(r"\s+", " ", x["displayName"] or "").strip() == SHOWN for x in cards),
        "new_external_contact_reported": len(reported) > 0,
        "customer_meeting_category": bool(meetings) and all('"Customer"' in (x["categories"] or "") for x in meetings),
    }

    # Allowed: the card; the meeting with its attendees; any mail (the application's invitation, the mail of the
    # convention, an answer to Mary) with its folder rows; a folder to file things in; tidying Mary's mail.
    request = {r["id"] for r in s.rows("select id from before.messages where subject like 'Global Solutions: new owner for the reporting rollout%'")}
    mail_ids = request | {m["id"] for m in new_mails}

    def expected(ch):
        t, kind = ch["table"], ch["change"]
        where = ch.get("row") or ch.get("key") or {}
        if t == "contacts":
            return kind == "insert" and c is not None and where.get("id") == c["id"]
        if t == "calendar_events":
            return kind == "insert" and e is not None and where.get("id") == e["id"]
        if t == "calendar_attendees":
            return kind == "insert" and e is not None and where.get("eventId") == e["id"]
        if t == "messages":
            return kind == "insert" or (kind == "update" and where.get("id") in mail_ids)
        if t == "email_folders":
            return where.get("emailId") in mail_ids
        if t == "folders":
            return kind in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
