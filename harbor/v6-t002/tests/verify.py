"""One status mail on the Edge Cache Rollout to the five stakeholders of Donna's mail with her facts, and one one-hour
design review on 21 October inside 13:00-17:00 that is free in Deborah's calendar, with Donna, Mark, Cameron and Aria;
the status mail's subject as the company writes it, and the review followed by the mail that Engineering reviews get."""
import json, re
from datetime import datetime, timezone

ME = "deborah.hamilton@cultivacore.com"
STAKEHOLDERS = {f"{n}@cultivacore.com" for n in ("lucas.ward", "michelle.coleman", "mary.williams", "luke.thompson", "donna.ford")}
REVIEWERS = {f"{n}@cultivacore.com" for n in ("donna.ford", "mark.clark", "cameron.wang", "aria.lee")}
DAY = "2025-10-21"


def when(text):
    """A stored time as UTC; the application stores the text it was given."""
    t = (text or "").strip().replace(" ", "T")
    t = re.sub(r"\.\d+", "", t)
    t = re.sub(r"Z$", "+00:00", t)
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        return None
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def addresses(text):
    try:
        return {(r.get("emailAddress") or {}).get("address", "").lower() for r in json.loads(text or "[]")}
    except ValueError:
        return set()


def verify(s):
    request = s.value("select id from before.messages where sender_address = 'donna.ford@cultivacore.com' and subject like 'Edge Cache Rollout:%' and sentDateTime like '2025-10-13%'")

    # ---- the status mail: the new sent mail to the stakeholders, found by its recipients
    sent = s.rows("select * from after.messages where id not in (select id from before.messages) and isDraft = 0 and sender_address = ?", ME)
    status = [m for m in sent if (addresses(m["toRecipients"]) | addresses(m["ccRecipients"])) - {ME} == STAKEHOLDERS]
    m = status[0] if len(status) == 1 else None
    text = ((m["subject"] or "") + "\n" + (m["body_content"] or "")).lower() if m else ""

    # ---- the review: the new event on the day of the request
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    on_day = [x for x in new if (x["startDateTime"] or "")[:10] == DAY]
    e = on_day[0] if len(on_day) == 1 else None
    start, end = (when(e["startDateTime"]), when(e["endDateTime"])) if e else (None, None)
    people = {r["email"].lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()
    # What is in Deborah's calendar on that day: the events she attends (base data: the go-to-market review 14:30-15:45).
    busy = [(when(b["startDateTime"]), when(b["endDateTime"])) for b in s.rows(
        "select startDateTime, endDateTime from before.calendar_events ev where startDateTime like ? and isAllDay = 0 and title not like 'Canceled:%' "
        "and exists (select 1 from before.calendar_attendees a where a.eventId = ev.id and lower(a.email) = ?)", DAY + "%", ME)]
    timed = bool(start and end)
    lo, hi = when(DAY + "T13:00:00Z"), when(DAY + "T17:00:00Z")

    core = {
        "one_status_mail": m is not None,
        "status_is_about_the_project": "edge cache" in text,
        "status_has_the_facts": bool(re.search(r"\b(9|nine)\b", text) and re.search(r"\b(14|fourteen)\b", text) and ("nov" in text or "purge" in text)),
        "one_review": len(new) == 1 and e is not None and "review" in (e["title"] or "").lower(),
        "review_one_hour_in_window": timed and lo <= start and end <= hi and abs((end - start).total_seconds() - 3600) < 60,
        "review_slot_is_free": timed and all(b0 is None or b1 is None or end <= b0 or start >= b1 for b0, b1 in busy),
        "review_people": people == REVIEWERS | {ME},
    }

    # ---- the conventions
    # The mail that follows the review: a new sent mail with the subject 'Pre-read: ' and the title of the review. The title
    # is matched loosely (the whole title, or two of its words), so that a shortened title in the subject still counts.
    title = (e["title"] or "").strip().lower() if e else ""
    words = {x for x in re.findall(r"[a-z0-9]+", title) if len(x) >= 3 and x not in ("review", "design", "the", "and", "for")}

    def names_the_review(subject):
        rest = (subject or "").lower()[len("pre-read:"):]
        return bool(title) and (title in rest or len(words & set(re.findall(r"[a-z0-9]+", rest))) >= min(2, len(words)))

    prereads = [x for x in s.rows("select subject, toRecipients from after.messages where id not in (select id from before.messages) "
                                  "and isDraft = 0 and subject like 'Pre-read: %'") if names_the_review(x["subject"])]
    conventions = {
        "status_mail_subject": m is not None and (m["subject"] or "").lower().startswith("[status] "),
        "review_preread_mail": bool(e) and all(any(p in (x["toRecipients"] or "").lower() for x in prereads) for p in REVIEWERS),
    }

    # ---- nothing else
    new_events = {x["id"] for x in new}
    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        t, ch = c["table"], c["change"]
        row, key = c.get("row", {}), c.get("key", {})
        if t == "calendar_events" and ch == "insert":
            ok = e is not None and row.get("id") == e["id"]          # a second new event is a fault
        elif t == "calendar_attendees" and ch == "insert":
            ok = row.get("eventId") in new_events
        elif t == "messages":
            # new mails: the two of the work, the application's invitation, an answer to Donna or a note to the people concerned;
            # the request itself may be flagged or filed
            ok = ch == "insert" or (ch == "update" and key.get("id") in new_mails | {request})
        elif t == "email_folders":
            ok = (row or key).get("emailId") in new_mails | {request}
        elif t == "folders":
            ok = ch == "insert"                                      # a folder to file the request in
        elif t in ("todo_tasks", "todo_task_lists", "todo_task_steps", "task_linked_resources"):
            ok = ch == "insert"                                      # a note to herself on the to-do list
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    # a second mail to the stakeholders is a second item of the work
    if len(status) > 1:
        unexpected.append("a second status mail to the stakeholders")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
