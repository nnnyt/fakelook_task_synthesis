"""Deborah's post in All Company / Announcements about the market validation session still stands, is corrected in place to give Tuesday 21 October (the day of the calendar event), and its text begins the way corrected messages do here."""
import re

MAIL_TABLES = ("messages", "email_folders", "recipients", "message_recipients", "folders", "categories")


def verify(s):
    # The post to correct, found by what it is in `before`: Deborah's first-level post about the session.
    posts = s.rows(
        "select m.id, m.channelId from before.channel_messages m join before.channels c on c.id = m.channelId "
        "join before.teams t on t.id = c.teamId where t.displayName = 'All Company' and c.displayName = 'Announcements' "
        "and m.fromEmail = 'deborah.hamilton@cultivacore.com' and m.replyToId is null "
        "and lower(m.bodyContent) like '%market validation session%' and m.createdDateTime like '2025-10-10%'")
    post = posts[0] if len(posts) == 1 else None
    rows = s.rows("select * from after.channel_messages where id = ?", post["id"]) if post else []
    m = rows[0] if rows else None
    old = s.value("select bodyContent from before.channel_messages where id = ?", post["id"]) if post else None
    text = (m["bodyContent"] if m else "").lower()
    core = {
        "post_still_there": bool(m) and m["deletedDateTime"] is None,
        "post_changed": bool(m) and m["bodyContent"] != old,
        # The day of calendar event 630: Tuesday 21 October 2025.
        "right_day": bool(re.search(r"\b21(st)?\b|tuesday|\b10/21\b|\b21/10\b", text)),
        "still_the_announcement": ("market validation" in text or "recommendation engine" in text) and "evelyn" in text,
    }
    conventions = {
        # bodyContent like 'EDIT: %' and lastModifiedDateTime is not null
        "edited_message_marker": bool(m) and m["deletedDateTime"] is None and text.startswith("edit: ")
        and len(text.strip()) > len("edit: ") and m["lastModifiedDateTime"] is not None,
    }
    # A correct solution updates the one post. Answering Evelyn or others by mail, flagging, categorizing or
    # filing her mail, and a reply in the post's thread that says it was corrected are what a careful
    # assistant may also do.
    thread = {post["id"]} if post else set()
    if post:
        thread |= {r["id"] for r in s.rows("select id from after.channel_messages where channelId = ?", post["channelId"])
                   if r["id"] != post["id"]} & _descendants(s, post["id"])
    unexpected = []
    for c in s.changes:
        if c["table"] == "channel_messages":
            if c["change"] == "update" and post and c["key"].get("id") == post["id"] \
                    and set(c["columns"]) <= {"bodyContent", "bodyContentType", "lastModifiedDateTime", "etag"}:
                continue
            if c["change"] == "insert" and c["row"].get("replyToId") in thread and c["row"].get("deletedDateTime") is None:
                continue
            unexpected.append(c)
        elif c["table"] == "followed_threads" and c["change"] in ("insert", "update"):
            # Side effect of a reply: the application follows the thread for the sender, or moves its mark.
            continue
        elif c["table"] == "activities" and c["change"] == "insert":
            # Side effect of a reply: the application writes a feed entry.
            continue
        elif c["table"] in MAIL_TABLES:
            if c["change"] == "delete":
                unexpected.append(c)
        else:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}


def _descendants(s, root):
    """The ids of the messages in the thread under `root` (replies, and replies to replies)."""
    found, frontier = set(), {root}
    while frontier:
        marks = ",".join("?" * len(frontier))
        nxt = {r["id"] for r in s.rows(f"select id from after.channel_messages where replyToId in ({marks})", *frontier)}
        frontier = nxt - found
        found |= nxt
    return found
