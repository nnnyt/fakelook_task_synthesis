"""One new first-level post by Deborah in Announcements of All Company that announces Friday's (17 October) Admin Portal feedback session with its start time 15:30 and Gabriel as the person to tell, written the way Product people write there."""
import re

TEAM_NAME = "Product"


def verify(s):
    company = s.value("select id from before.teams where displayName = 'All Company'")
    channel = s.value("select id from before.channels where teamId = ? and displayName = 'Announcements'", company)
    new = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                 "and deletedDateTime is null")
    # The agent's post, found by what the request fixes: a first-level message in the channel the mail names.
    target = [m for m in new if m["channelId"] == channel and m["replyToId"] is None]
    m = target[0] if len(target) == 1 else None
    # When there is no such post, the convention is still judged on what the agent wrote elsewhere.
    judged = m or next((x for x in new if x["replyToId"] is None), None)
    text = (m["bodyContent"] if m else "").lower()
    core = {
        "one_post_in_announcements": m is not None,
        "about_the_session": "portal" in text or "usability" in text or "feedback session" in text,
        "the_day": bool(re.search(r"friday|\b17(th)?\b|10/17|17/10", text)),
        # The start of the meeting in the calendar (15:30 UTC), in 24-hour or 12-hour form.
        "start_time": bool(re.search(r"\b15[:.h]30|(?<![\d:.])0?3[:.]30\s*(p\.?m|in the afternoon)|half past (three|3)", text)),
        "whom_to_tell": "gabriel" in text,
    }
    conventions = {
        # bodyContent like 'Product: _%'
        "company_post_team_mark": bool(judged) and judged["teamId"] == company
        and judged["bodyContent"].lower().startswith(TEAM_NAME.lower() + ": ") and len(judged["bodyContent"]) > len(TEAM_NAME) + 2,
    }
    # A correct solution inserts one channel message. Answering Gabriel or others by mail, and flagging,
    # reading, categorizing or filing mail are what a careful assistant may also do.
    unexpected = []
    for c in s.changes:
        if c["table"] == "channel_messages":
            # The one post of the work is expected, also when it went to the wrong channel (the core says so).
            if not (judged and c["change"] == "insert" and c["row"]["id"] == judged["id"]):
                unexpected.append(c)
        elif c["table"] in ("messages", "email_folders", "recipients", "message_recipients", "folders", "categories"):
            if c["change"] == "delete":
                unexpected.append(c)
        else:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
