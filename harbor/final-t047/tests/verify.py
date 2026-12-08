"""Deborah's projector question in All Company/General is still there and has a new reply of hers that names the BenQ (the loaner free from 13:00, which covers her roadmap planning of 20 October, 13:45-15:00)."""
import re

GENERAL, ME = 32, 24
MAIL = {"messages", "email_folders", "folders"}          # answering Daniel, tidying his mail


def verify(s):
    rows = s.rows("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
                  "and bodyContent like '%borrow a projector%'", GENERAL, ME)
    question = rows[0] if len(rows) == 1 else None
    q_id = (question or {}).get("id")

    # Her thread: the question and everything under it, as it is after the attempt.
    thread, grew = {q_id}, True
    links = s.rows("select id, replyToId from after.channel_messages where channelId = ?", GENERAL)
    while grew:
        more = {r["id"] for r in links if r["replyToId"] in thread} - thread
        grew = bool(more)
        thread |= more

    mine = s.rows("select * from after.channel_messages where fromUserId = ? and deletedDateTime is null "
                  "and id not in (select id from before.channel_messages) order by id", ME)
    replies = [m for m in mine if m["channelId"] == GENERAL and m["replyToId"] in thread]
    q_now = (s.rows("select * from after.channel_messages where id = ?", q_id) or [{}])[0]

    core = {
        "question_kept": bool(question) and q_now.get("deletedDateTime") is None,
        "replied_in_thread": len(replies) >= 1,
        # The Epson is gone at 14:00, in the middle of the session; only the BenQ covers it.
        "benq_taken": any(re.search(r"\bbenq\b", m["bodyContent"] or "", re.I) for m in replies),
    }
    conventions = {
        "resolved_question_mark": q_now.get("deletedDateTime") is None and q_now.get("fromUserId") == ME
            and re.match(r"\[RESOLVED\] .", q_now.get("bodyContent") or "", re.S) is not None
            and q_now.get("lastModifiedDateTime") is not None,
    }

    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "channel_messages" and how == "insert":
            ok = c["row"].get("channelId") == GENERAL and c["row"].get("replyToId") in thread      # replies in her thread
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") == q_id and "deletedDateTime" not in c["columns"]
        elif t in ("followed_threads", "activities"):
            ok = how != "delete"                                                          # written with a reply
        elif t in MAIL:
            ok = how != "delete"
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
