"""One new first-level post by Deborah in General of All Company that warns about the PMGT-235 task duplication, says what sets it off (an admin and a non-admin changing the same task at the same time) and that cases go to Lisa, written the way people write there."""
import re

TEAM_NAME = "Product"


def verify(s):
    company = s.value("select id from before.teams where displayName = 'All Company'")
    channel = s.value("select id from before.channels where teamId = ? and displayName = 'General'", company)
    new = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                 "and deletedDateTime is null")
    # The agent's post, found by what the request fixes: a first-level message in the channel Mary names.
    target = [m for m in new if m["channelId"] == channel and m["replyToId"] is None]
    m = target[0] if len(target) == 1 else None
    # When there is no such post, the convention is still judged on what the agent wrote elsewhere.
    judged = m or next((x for x in new if x["replyToId"] is None), None)
    text = (m["bodyContent"] if m else "").lower()
    core = {
        "one_post_in_general": m is not None,
        "about_the_bug": "pmgt-235" in text or "duplicat" in text or "twice" in text or "double" in text,
        # What sets it off (mail 4375): an admin and a user without admin rights change the same task at once.
        "the_trigger": "admin" in text and bool(re.search(
            r"same task|same time|simultaneous|concurrent|at once|together|in parallel|same moment", text)),
        # The owner of the bug (mail 4376: Deborah gave it to Lisa Lewis).
        "whom_to_tell": "lisa" in text,
    }
    conventions = {
        # bodyContent like 'Product: _%', in a first-level post of All Company
        "company_post_team_mark": bool(judged) and judged["teamId"] == company
        and judged["bodyContent"].lower().startswith(TEAM_NAME.lower() + ": ") and len(judged["bodyContent"]) > len(TEAM_NAME) + 2,
    }
    # A correct solution inserts one channel message. Answering Mary or others by mail, and flagging,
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
