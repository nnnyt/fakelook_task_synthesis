"""One new channel for the Customer Insights Dashboard launch in All Company, named and described the way the company's channels for one piece of work are, and a line by Deborah in the All Company General that says where the launch is discussed."""
import re

USER_NAME = "Deborah Hamilton"


def verify(s):
    company = s.value("select id from before.teams where displayName = 'All Company'")
    general = s.value("select id from before.channels where teamId = ? and displayName = 'General'", company)
    me = s.value("select id from before.users where displayName = ?", USER_NAME)
    new = s.rows("select * from after.channels where id not in (select id from before.channels)")

    # The agent's channel, found by what the mail fixes: the launch it is for.
    def about(c):
        letters = re.sub(r"[^a-z]", "", c["displayName"].lower())
        return "insight" in letters or "dashboard" in letters

    named = [c for c in new if about(c)]
    here = [c for c in named if c["teamId"] == company]
    ch = here[0] if len(here) == 1 else None
    # When it is not where it belongs, the conventions are still judged on the channel the agent opened.
    judged = ch or (named[0] if named else (new[0] if new else None))
    posts = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                   "and deletedDateTime is null and channelId = ? and fromUserId = ?", general, me)
    core = {
        "one_channel_for_the_launch_in_all_company": ch is not None,
        "line_in_general": any(re.search(r"insight|dashboard", (m["bodyContent"] or "").lower()) for m in posts),
    }
    name = judged["displayName"] if judged else ""
    text = (judged["description"] or "") if judged else ""
    conventions = {
        # displayName like '_%-project' and displayName = lower(displayName) and displayName not like '% %'
        "project_channel_name": bool(judged) and len(name) > len("-project") and name.endswith("-project")
                                and name == name.lower() and " " not in name,
        # description like 'Purpose: _% | Owner: Deborah Hamilton'
        "channel_description_line": bool(judged) and re.match(
            r"purpose: .+ \| owner: " + USER_NAME.lower() + r"$", text.lower(), re.S) is not None,
    }
    # A correct solution inserts one channel (the application adds its files folder) and one message in
    # General. More messages in General or in the new channel (a welcome note), answering Joseph or others
    # by mail, and flagging, reading, categorizing or filing mail are what a careful assistant may also do.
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
        elif t == "followed_threads":
            if kind != "insert":
                unexpected.append(c)
        elif t in ("messages", "email_folders", "recipients", "message_recipients", "folders", "categories"):
            if kind == "delete":
                unexpected.append(c)
        else:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
