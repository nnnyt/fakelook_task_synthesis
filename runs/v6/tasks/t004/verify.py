"""Deborah's message with the pilot start date in Product/General is deleted, her other pilot message stays, and a first-level line of hers in that channel says what was taken down, as the team's past withdrawals do."""

ME = 24
TOPIC = ("pilot", "start date", "3 november", "onboarding")     # what the deleted message was about


def verify(s):
    # The channel and the two messages of the patch, found by what they are.
    channel = s.value("select c.id from before.channels c join before.teams t on t.id = c.teamId "
                      "where t.displayName = 'Product' and c.displayName = 'General'")
    mine = s.rows("select id, bodyContent from before.channel_messages where channelId = ? and fromUserId = ? "
                  "and deletedDateTime is null and bodyContent like '%onboarding pilot%'", channel, ME)
    target = next((m["id"] for m in mine if "3 november" in m["bodyContent"].lower()), None)
    other = next((m["id"] for m in mine if "kickoff deck" in m["bodyContent"].lower()), None)
    request = s.value("select id from before.messages where subject = 'Pilot start date in General'")

    def gone(message_id):
        return s.value("select deletedDateTime from after.channel_messages where id = ?", message_id) is not None \
            or s.value("select count(*) from after.channel_messages where id = ?", message_id) == 0

    core = {
        "start_date_message_deleted": target is not None and gone(target),
        "kickoff_message_kept": other is not None and not gone(other)
        and s.value("select bodyContent from after.channel_messages where id = ?", other)
        == s.value("select bodyContent from before.channel_messages where id = ?", other),
    }

    notes = s.rows("select bodyContent from after.channel_messages n where n.channelId = ? and n.fromUserId = ? "
                   "and n.deletedDateTime is null and n.replyToId is null and n.webUrl is not null "
                   "and n.bodyContent like 'Withdrawn: %' and n.id not in (select id from before.channel_messages)", channel, ME)
    conventions = {
        "withdrawal_note_after_delete": any(any(t in n["bodyContent"].lower() for t in TOPIC) for n in notes),
    }

    new_mails = {r["id"] for r in s.rows("select id from after.messages where id not in (select id from before.messages)")}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, cols = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "channel_messages":
            # the deletion itself; and what Deborah writes in that channel (the line about it, an answer in a thread)
            if change == "update" and key.get("id") == target and cols <= {"deletedDateTime", "lastModifiedDateTime"}:
                continue
            if change == "insert" and row.get("channelId") == channel and row.get("fromUserId") == ME:
                continue
        elif table in ("followed_threads", "activities") and change == "insert":
            continue            # written by the application for a reply in a thread
        elif table == "messages":
            # an answer to Emily (or a mail to people the date affects); a flag, a category or a move of her mail
            if change == "insert":
                continue
            if change == "update" and key.get("id") in new_mails | {request}:
                continue
        elif table == "email_folders":
            mail = row.get("emailId", key.get("emailId"))
            if mail in new_mails | {request}:
                continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
