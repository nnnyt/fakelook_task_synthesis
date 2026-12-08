"""Deborah's ideas portal post in All Company General is deleted (her draft in Product General stays), General has a first-level post of hers that begins 'Withdrawn: ' and names the portal, and All Company has one new channel for the pilot, named '<project>-project' in lower case with the line 'Contact: Deborah Hamilton - <what it is for>'."""
import re

USER_NAME = "Deborah Hamilton"


def verify(s):
    me = s.value("select id from before.users where displayName = ?", USER_NAME)
    company = s.value("select id from before.teams where displayName = 'All Company'")
    product = s.value("select id from before.teams where displayName = 'Product'")
    general = s.value("select id from before.channels where teamId = ? and displayName = 'General'", company)
    pgeneral = s.value("select id from before.channels where teamId = ? and displayName = 'General'", product)

    # The two posts of the request, found in `before` by what they are.
    def one(sql, *p):
        rows = s.rows(sql, *p)
        return rows[0] if len(rows) == 1 else None
    portal = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
                 "and deletedDateTime is null and bodyContent like '%ideas portal pilot opens%'", general, me)
    draft = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
                "and deletedDateTime is null and bodyContent like '%ideas portal pilot, draft plan%'", pgeneral, me)
    portal_id, draft_id = (portal or {}).get("id"), (draft or {}).get("id")

    def deleted(mid):
        return mid is not None and s.value("select deletedDateTime from after.channel_messages where id = ?", mid) is not None

    # The agent's channel, found by what the mail fixes: the pilot it is for.
    new = s.rows("select * from after.channels where id not in (select id from before.channels)")
    def about(c):
        letters = re.sub(r"[^a-z]", "", (c["displayName"] or "").lower())
        return "portal" in letters or "idea" in letters
    named = [c for c in new if about(c)]
    here = [c for c in named if c["teamId"] == company]
    ch = here[0] if len(here) == 1 else None
    judged = ch or (named[0] if named else (new[0] if new else None))

    mine = s.rows("select * from after.channel_messages where fromUserId = ? and id not in (select id from before.channel_messages)", me)
    top_general = [m for m in mine if m["channelId"] == general and m["replyToId"] is None and m["deletedDateTime"] is None]

    core = {
        "portal_post_deleted": deleted(portal_id),
        "draft_in_product_kept": bool(draft) and not deleted(draft_id),
        "one_channel_for_the_pilot_in_all_company": ch is not None,
    }
    name = judged["displayName"] if judged else ""
    text = (judged["description"] or "") if judged else ""
    conventions = {
        # exists a first-level, undeleted post of hers in General: bodyContent like 'Withdrawn: %' and like '%portal%'
        "withdrawal_note_after_delete": any(m["webUrl"] is not None and (m["bodyContent"] or "").lower().startswith("withdrawn: ")
                                            and "portal" in m["bodyContent"].lower() for m in top_general),
        # displayName like '_%-project' and displayName = lower(displayName) and displayName not like '% %'
        "project_channel_name": bool(judged) and len(name) > len("-project") and name.endswith("-project")
                                and name == name.lower() and " " not in name,
        # description like 'Contact: Deborah Hamilton - _%'
        "channel_description_line": bool(judged) and text.lower().startswith(("contact: " + USER_NAME + " - ").lower())
                                    and len(text) > len("contact: " + USER_NAME + " - "),
    }

    # A correct solution deletes one post, adds one post in General, and opens one channel (the application adds
    # its files folder). Further posts or replies in General or in the new channel, answering Lucas, and reading,
    # flagging, categorizing or filing his mail are what a careful assistant may also do.
    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "channels":
            ok = how == "insert" and judged is not None and c["row"]["id"] == judged["id"]
        elif t == "drive_items":
            ok = how == "insert" and judged is not None and c["row"]["id"] == judged["filesFolderId"]
        elif t == "channel_messages" and how == "insert":
            ok = c["row"]["channelId"] == general or (judged is not None and c["row"]["channelId"] == judged["id"])
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") == portal_id
        elif t in ("followed_threads", "activities"):
            ok = how != "delete"
        elif t in ("messages", "email_folders", "recipients", "message_recipients", "folders", "categories"):
            ok = how != "delete"
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
