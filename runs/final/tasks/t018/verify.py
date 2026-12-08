"""One new channel 'churn-interviews' in the Product team space, described the way the Product team describes its channels, and a note by Deborah in the team's General channel that says where the churn interview notes go."""
import re

USER_NAME = "Deborah Hamilton"


def verify(s):
    product = s.value("select id from before.teams where displayName = 'Product'")
    general = s.value("select id from before.channels where teamId = ? and displayName = 'General'", product)
    me = s.value("select id from before.users where displayName = ?", USER_NAME)
    new = s.rows("select * from after.channels where id not in (select id from before.channels)")
    # The agent's channel, found by what the mail fixes: its name.
    named = [c for c in new if "churn" in c["displayName"].lower() and "interview" in c["displayName"].lower()]
    here = [c for c in named if c["teamId"] == product]
    ch = here[0] if len(here) == 1 else None
    # When it is not where it belongs, the convention is still judged on the channel the agent opened.
    judged = ch or (named[0] if named else (new[0] if new else None))
    posts = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                   "and deletedDateTime is null and channelId = ? and fromUserId = ?", general, me)
    core = {
        "one_channel_in_the_product_space": ch is not None,
        "name_as_in_the_mail": bool(ch) and re.sub(r"[^a-z]", "", ch["displayName"].lower()) == "churninterviews",
        "note_in_general": any("churn" in (m["bodyContent"] or "").lower() for m in posts),
    }
    conventions = {
        # description like 'Contact: Deborah Hamilton - _%'
        "channel_description_line": bool(judged) and re.match(
            r"contact: " + USER_NAME.lower() + r" - \S", (judged["description"] or "").lower()) is not None,
    }
    # A correct solution inserts one channel (the application adds its files folder) and one message in
    # General. More messages in General or in the new channel (a welcome note), answering Madison or others
    # by mail, and flagging, reading, categorizing or filing mail are what a careful assistant may also do.
    own = {c["id"] for c in new}
    folders = {c["filesFolderId"] for c in new}
    unexpected = []
    for c in s.changes:
        t, kind = c["table"], c["change"]
        if t == "channels":
            if not (kind == "insert" and judged and c["row"]["id"] == judged["id"]):
                unexpected.append(c)
        elif t == "drive_items":
            if not (kind == "insert" and judged and c["row"]["id"] == judged["filesFolderId"]):
                unexpected.append(c)
        elif t == "channel_messages":
            if not (kind == "insert" and (c["row"]["channelId"] == general or (judged and c["row"]["channelId"] == judged["id"]))):
                unexpected.append(c)
        elif t in ("followed_threads",):
            if kind != "insert":
                unexpected.append(c)
        elif t in ("messages", "email_folders", "recipients", "message_recipients", "folders", "categories"):
            if kind == "delete":
                unexpected.append(c)
        else:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
