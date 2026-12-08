"""Deborah's answer in Product / planning gives Monday 20 October (the day of the calendar event) and is corrected in place, All Company / Announcements has her post about the feature request intake form from 3 November, and the Product team has her status note of the week; each done the way the history shows."""
import re

ME = 24
MAIL = {"messages", "email_folders", "folders", "recipients", "message_recipients", "categories"}
NOVEMBER = re.compile(r"nov|\b0?3[./]11\b|\b11[./]0?3\b", re.I)
DAY = re.compile(r"\b20(th)?\b|\bmonday\b|\bmon\b", re.I)


def verify(s):
    def one(sql, *p):
        rows = s.rows(sql, *p)
        return rows[0] if len(rows) == 1 else None

    def channel(team, name):
        return s.value("select c.id from before.channels c join before.teams t on t.id = c.teamId "
                       "where t.displayName = ? and c.displayName = ?", team, name)

    planning, status_ch, announcements = channel("Product", "planning"), channel("Product", "weekly-status"), channel("All Company", "Announcements")
    product = s.value("select id from before.teams where displayName = 'Product'")

    # The items of the history that the work touches, found in `before` by what they are.
    target = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is not null "
                 "and bodyContent like '%tuesday the 21st%' and createdDateTime like '2025-10-10%'", planning, ME)
    root = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
               "and bodyContent like 'Status - Deborah Hamilton%'", status_ch, ME)
    t_id, root_id = (target or {}).get("id"), (root or {}).get("id")
    now = one("select * from after.channel_messages where id = ?", t_id) or {}
    text = now.get("bodyContent") or ""

    mine = s.rows("select * from after.channel_messages where fromUserId = ? and deletedDateTime is null "
                  "and id not in (select id from before.channel_messages) order by id", ME)

    def whole(m):
        return f"{m['subject'] or ''}\n{m['bodyContent'] or ''}".lower()

    # Her new messages, by what the request fixes: the content of the status note, the content and channel of the announcement.
    status = [m for m in mine if m["teamId"] == product and "pricing" in whole(m) and "legal" in whole(m)]
    announced = [m for m in mine if m["channelId"] == announcements and m not in status
                 and ("intake" in whole(m) or "feature request" in whole(m))]

    core = {
        "answer_still_there": bool(now) and now.get("deletedDateTime") is None,
        "answer_changed": bool(now) and bool(target) and text != target["bodyContent"],
        # The day of calendar event 635: Monday 20 October 2025.
        "right_day": bool(now) and DAY.search(text) is not None,
        "still_the_answer": "13:45" in text or "1:45" in text or "roadmap" in text.lower() or "session" in text.lower(),
        "announced": any(NOVEMBER.search(whole(m)) for m in announced),
        "status_posted": any("roadmap" in whole(m) for m in status),
    }
    conventions = {
        # replyToId = {thread_id} and channelId = {channel_id}
        "status_note_thread": bool(status) and root_id is not None
        and all(m["replyToId"] == root_id and m["channelId"] == status_ch for m in status),
        # bodyContent like '[corrected] %' and lastModifiedDateTime is not null
        "edited_message_marker": bool(now) and now.get("deletedDateTime") is None
        and re.match(r"\[corrected\] \S", text, re.I) is not None and now.get("lastModifiedDateTime") is not None,
        # subject like '[PRODUCT] %' and replyToId is null
        "announcement_subject_label": bool(announced)
        and all(re.match(r"\[PRODUCT\] \S", m["subject"] or "", re.I) is not None and m["replyToId"] is None for m in announced),
    }

    # A correct solution updates the one answer and adds two messages. Telling Madison in the thread of the answer,
    # answering Michelle by mail and tidying her mail are what a careful assistant may also do.
    asked = (target or {}).get("replyToId")
    thread, grew = {asked, t_id} - {None}, True
    rows = s.rows("select id, replyToId from after.channel_messages where channelId = ?", planning)
    while grew:
        more = {r["id"] for r in rows if r["replyToId"] in thread} - thread
        grew = bool(more)
        thread |= more
    work = {m["id"] for m in status[:1] + announced[:1]}
    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "channel_messages" and how == "insert":
            r = c["row"]
            ok = r.get("id") in work or (r.get("channelId") == planning and r.get("replyToId") in thread and r.get("deletedDateTime") is None)
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") == t_id and set(c["columns"]) <= {"bodyContent", "bodyContentType", "lastModifiedDateTime", "etag"}
        elif t in ("followed_threads", "activities"):
            ok = how != "delete"                      # written by the application with a reply
        elif t in MAIL:
            ok = how != "delete"
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
