"""w01-t3: one new Post-Launch Review on 21 October, 45 minutes inside 13:00-14:30 (the part of Emily's window before the 14:30 meeting), with Emily, Lisa, Mark and Isaac, and a sent mail 'Pre-read: <its title>' to these four."""
import json
from datetime import datetime, timedelta, timezone

ME = "deborah.hamilton@cultivacore.com"
INVITED = {"emily.bailey@cultivacore.com", "lisa.white@cultivacore.com",
           "mark.peterson@cultivacore.com", "isaac.white@cultivacore.com"}
# Emily's window is 13:00-16:00; Deborah is in 'Final Go-to-Market Review Before Product Launch'
# from 14:30 to 15:45, and the 15 minutes after it are too short.
FREE_FROM = datetime(2025, 10, 21, 13, 0)
FREE_TO = datetime(2025, 10, 21, 14, 30)


def utc(text):
    """A stored time ('2025-10-21T13:00:00Z', '2025-10-21 13:00Z', with an offset, with milliseconds) as naive UTC."""
    text = (text or "").strip().replace(" ", "T", 1)
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        t = datetime.fromisoformat(text)
    except ValueError:
        return None
    if t.tzinfo is not None:
        t = t.astimezone(timezone.utc).replace(tzinfo=None)
    return t


def addresses(*columns):
    found = set()
    for column in columns:
        try:
            entries = json.loads(column or "[]")
        except ValueError:
            entries = []
        for entry in entries:
            found.add(((entry.get("emailAddress") or {}).get("address") or "").lower())
    return found


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    # The agent's meeting, found by what the request fixes (the kind and the day), not by a convention.
    target = []
    for row in new:
        title = (row["title"] or "").lower().replace("-", " ")
        start = utc(row["startDateTime"])
        if "post launch review" in title and start and start.date() == FREE_FROM.date():
            target.append(row)
    # With several such meetings the first one made is judged, and 'one_review' fails for the rest.
    target.sort(key=lambda row: row["id"])
    e = target[0] if target else None
    start, end = (utc(e["startDateTime"]), utc(e["endDateTime"])) if e else (None, None)
    people = {r["email"].lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()
    core = {
        "one_review": len(new) == 1 and e is not None,
        "about_saved_filters": bool(e) and "filter" in e["title"].lower(),
        "in_free_window": bool(e) and bool(end) and not e["isAllDay"] and FREE_FROM <= start and end <= FREE_TO,
        "45_minutes": bool(e) and bool(end) and end - start == timedelta(minutes=45),
        "attendees": people - {ME} == INVITED,
    }

    # review_preread_mail: a sent mail 'Pre-read: <title of the review>' with every invited attendee in 'to'.
    sent = s.rows("select * from after.messages where id not in (select id from before.messages)")
    invited = people - {ME}
    prereads = [m for m in sent if e and not m["isDraft"]
                and (m["subject"] or "").lower().startswith("pre-read: ")
                and e["title"].strip().lower() in (m["subject"] or "").lower()]
    reached = set()
    for m in prereads:
        reached |= addresses(m["toRecipients"])
    conventions = {
        "review_preread_mail": bool(e) and bool(invited) and invited <= reached,
    }

    # A correct solution adds the event with its attendees and sends the pre-read; the application
    # writes the invitation mail itself and files every mail in the mailboxes (email_folders).
    # An answer to Emily or a note to the invited people is no fault. A mail to anybody else is one.
    may_get_mail = INVITED | {ME}
    unexpected = []
    for change in s.changes:
        kind = (change["table"], change["change"])
        if kind == ("calendar_events", "insert") and e and change["row"].get("id") == e["id"]:
            continue
        if kind == ("calendar_attendees", "insert") and e and change["row"].get("eventId") == e["id"]:
            continue
        if kind == ("email_folders", "insert"):
            continue
        if kind == ("messages", "insert"):
            row = change["row"]
            if addresses(row.get("toRecipients"), row.get("ccRecipients"), row.get("bccRecipients")) <= may_get_mail:
                continue
        unexpected.append(change)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
