"""One new mail from Deborah announces the Admin Portal release of Thursday 16 October (navigation, bulk user import, audit log export) to the seven other people invited to the launch strategy session of 2 October, and All Company/Announcements has a new first-level message of hers that begins 'By mail: ' and the subject of that mail."""
import json, re

ME, MY_MAIL, ANNOUNCEMENTS = 24, "deborah.hamilton@cultivacore.com", 33
MAIL = {"messages", "email_folders", "folders"}                 # the announcement; answering Lisa, tidying her mail


def addresses(row):
    out = set()
    for col in ("toRecipients", "ccRecipients", "bccRecipients"):
        try:
            out |= {(r.get("emailAddress") or {}).get("address", "").strip().lower() for r in json.loads(row[col] or "[]")}
        except (ValueError, AttributeError):
            pass
    return out - {""}


def squeeze(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def verify(s):
    # The people of the session, from the meeting as it was (found by its title and day).
    invited = {r["email"].lower() for r in s.rows(
        "select a.email from before.calendar_attendees a join before.calendar_events e on e.id = a.eventId "
        "where e.title = 'Finalize Launch Strategy for Admin Portal Features' and substr(e.startDateTime, 1, 10) = '2025-10-02'")}
    invited -= {MY_MAIL}

    # The agent's announcement, found by what the request fixes: a new mail of hers, sent, about the Admin Portal,
    # that is not an answer to another mail.
    new = s.rows("select * from after.messages where id not in (select id from before.messages) and lower(from_address) = ?", MY_MAIL)
    sent = [m for m in new if not m["isDraft"] and "admin portal" in squeeze(f"{m['subject']} {m['body_content']}")
            and not re.match(r"\s*(re|fw|fwd)\s*:", m["subject"] or "", re.I)]
    m = sent[0] if len(sent) == 1 else None
    text = squeeze(f"{m['subject']} {m['body_content']}") if m else ""

    core = {
        "one_announcement": m is not None,
        "recipients": m is not None and len(invited) == 7 and addresses(m) - {MY_MAIL} == invited,
        "release_day": bool(re.search(r"\b16(th)?\b|\bthursday\b", text)),
        "what_is_in": all(re.search(p, text) for p in (r"navigation|sidebar", r"import", r"audit")),
    }

    posts = s.rows("select * from after.channel_messages where fromUserId = ? and id not in (select id from before.channel_messages)", ME)
    live = [p for p in posts if p["deletedDateTime"] is None]
    top = [p for p in live if p["channelId"] == ANNOUNCEMENTS and p["replyToId"] is None]
    conventions = {
        # channelId = 33, fromUserId = 24, replyToId is null, not deleted, bodyContent like 'By mail: <subject of the mail>%'
        "announcement_mail_channel_post": any(
            squeeze(x["subject"]) and squeeze(p["bodyContent"]).startswith("by mail: " + squeeze(x["subject"]))
            for x in sent for p in top),
    }

    mine = {p["id"] for p in posts}
    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t in MAIL:
            ok = how != "delete"
        elif t == "channel_messages" and how == "insert":
            ok = c["row"]["channelId"] == ANNOUNCEMENTS and c["row"]["fromUserId"] == ME      # the note; nothing in other channels
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") in mine                                                     # correcting her own new message
        elif t in ("followed_threads", "activities"):
            ok = how != "delete"                                                                # written by the application
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    if len(top) > 1:                                                                            # the same thing told twice
        unexpected.append({"table": "channel_messages", "change": "insert", "why": f"{len(top)} new first-level messages in Announcements"})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
