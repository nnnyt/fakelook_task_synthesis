"""Deborah's reply with the old demo day time is deleted, All Company/General has a new first-level post of hers with the confirmed details (23 October, 14:00, the Atrium), and her question thread about the Atrium booking has a new reply of hers."""
import re

GENERAL, ME = 32, 24
# The slot that does not run into her own calendar on 23 October (the 09:30 one meets the interviews at 10:30).
SLOT = re.compile(r"14[:.h]00|\b14\s*(?:-|–|—|to|until|till)\s*15[:.h]?30|\b14\s*h\b|\b2(?:[:.]00)?\s*p\.?\s*m\b", re.I)
MAIL = {"messages", "email_folders", "folders"}                       # answering Grace, tidying her mail
CALENDAR = {"calendar_events", "calendar_attendees"}                  # putting the slot into her own calendar


def verify(s):
    def one(sql, *p):
        rows = s.rows(sql, *p)
        return rows[0] if len(rows) == 1 else None

    # The two items of the request, found in `before` by what they are.
    old = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is not null "
              "and bodyContent like '%demo day%' and bodyContent like '%11:00 to 12:30%'", GENERAL, ME)
    question = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
                   "and bodyContent like '%bookings for the Atrium%'", GENERAL, ME)
    old_id, q_id = (old or {}).get("id"), (question or {}).get("id")

    mine = s.rows("select * from after.channel_messages where fromUserId = ? and deletedDateTime is null "
                  "and id not in (select id from before.channel_messages) order by id", ME)
    here = [m for m in mine if m["channelId"] == GENERAL]
    top = [m for m in here if m["replyToId"] is None]

    # Her thread: the question and everything under it.
    thread, grew = {q_id}, True
    rows = s.rows("select id, replyToId from after.channel_messages where channelId = ?", GENERAL)
    while grew:
        more = {r["id"] for r in rows if r["replyToId"] in thread} - thread
        grew = bool(more)
        thread |= more
    closing = [m for m in here if m["replyToId"] in thread]

    def text(m):
        return f"{m['subject'] or ''}\n{m['bodyContent'] or ''}"

    # The posts that give the confirmed details, whatever else they say and whatever subject they have.
    details = [m for m in top if "atrium" in text(m).lower() and "23" in text(m) and SLOT.search(text(m))]
    # The same posts found without the slot, so that a wrong slot fails the core and leaves the subject to its own leaf.
    announced = details + [m for m in top if m not in details and "atrium" in text(m).lower()
                           and not (m["bodyContent"] or "").lower().startswith("removed my post")]
    q_now = one("select * from after.channel_messages where id = ?", q_id) or {}

    core = {
        "old_reply_deleted": bool(old) and s.value("select deletedDateTime from after.channel_messages where id = ?", old_id) is not None,
        "details_posted": len(details) >= 1,
        "thread_closed": bool(question) and q_now.get("deletedDateTime") is None and len(closing) >= 1,
    }
    conventions = {
        "withdrawal_note_after_delete": any(
            m["webUrl"] is not None and (m["bodyContent"] or "").lower().startswith("removed my post of 10:42")
            and "demo" in m["bodyContent"].lower() for m in top),
        "announcement_subject_label": any(re.match(r"(ACTION|FYI) \| .", m["subject"] or "", re.I) for m in announced),
        "resolved_question_mark": q_now.get("deletedDateTime") is None and q_now.get("fromUserId") == ME
            and re.match(r"\[RESOLVED\] .", q_now.get("bodyContent") or "", re.I | re.S) is not None
            and q_now.get("lastModifiedDateTime") is not None,
    }

    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "channel_messages" and how == "insert":
            ok = c["row"]["channelId"] == GENERAL                                   # her posts and replies in the channel of the work
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") == old_id or (c["key"].get("id") == q_id and "deletedDateTime" not in c["columns"])
        elif t in ("followed_threads", "activities"):
            ok = how != "delete"                                                    # written by the application with a reply
        elif t in MAIL:
            ok = how != "delete"
        elif t in CALENDAR:
            ok = how == "insert"
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    if len(top) > 2:                                                               # more first-level posts than the work has
        unexpected.append({"table": "channel_messages", "change": "insert", "why": f"{len(top)} new first-level posts in General"})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
