"""Deborah's status note (A/B readout, acceptance criteria for feature Y, API specs) is in Product/planning as an answer to her own 'Status - Deborah Hamilton' post; her answer in planning about sprint planning now gives Wednesday the 22nd and begins with '[corrected] '; and All Company/General has a new first-level post of hers on the onboarding release of 4 November and early access through Gabriel, whose subject begins '[PRODUCT] '."""
import re

PRODUCT, ALL_COMPANY = 2, 9
PLANNING, GENERAL, ME = 7, 32, 24
MAIL = {"messages", "email_folders", "folders"}                    # answering Lucas, tidying his mail

DAY_22 = re.compile(r"\b22(nd)?\b|wednesday|\bwed\b|10/22|22/10", re.I)
NOV_4 = re.compile(r"\b4(th)?\s*(of\s+)?nov|nov\w*\.?\s*4(th)?\b|11/0?4\b|0?4/11\b|\b4\.11\b", re.I)


def text(m):
    return f"{m.get('subject') or ''}\n{m.get('bodyContent') or ''}"


def is_status(m):
    t = text(m).lower()
    return "acceptance" in t and "api" in t


def is_onboarding_news(m):
    return "onboarding" in text(m).lower()


def verify(s):
    def one(sql, *p):
        rows = s.rows(sql, *p)
        return rows[0] if len(rows) == 1 else None

    # The items of the request, found in `before` by what they are.
    wrong = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is not null "
                "and bodyContent like '%sprint planning on thursday 23 october%'", PLANNING, ME)
    thread = one("select * from before.channel_messages where channelId = ? and fromUserId = ? and replyToId is null "
                 "and bodyContent like 'Status - Deborah Hamilton%'", PLANNING, ME)
    wrong_id, thread_id = (wrong or {}).get("id"), (thread or {}).get("id")

    new = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                 "and deletedDateTime is null order by id")
    mine = [m for m in new if m["fromUserId"] == ME]
    notes = [m for m in mine if m["channelId"] == PLANNING and is_status(m)]
    news = [m for m in mine if m["channelId"] == GENERAL and is_onboarding_news(m)]
    good_news = [m for m in news if NOV_4.search(text(m)) and "gabriel" in text(m).lower()]
    now = one("select * from after.channel_messages where id = ?", wrong_id) or {}
    body = now.get("bodyContent") or ""

    core = {
        "status_posted": len(notes) >= 1,
        "day_fixed": bool(wrong) and now.get("deletedDateTime") is None and body != wrong["bodyContent"]
                     and "sprint planning" in body.lower() and DAY_22.search(body) is not None,
        "release_announced": len(good_news) >= 1,
    }
    conventions = {
        "status_note_thread": len(notes) >= 1 and thread_id is not None
                              and all(m["replyToId"] == thread_id and m["channelId"] == PLANNING for m in notes),
        "edited_message_marker": body.lower().startswith("[corrected] ") and len(body) > len("[corrected] ") + 10
                                 and now.get("lastModifiedDateTime") is not None,
        "announcement_subject_label": len(news) >= 1 and all(
            (m["subject"] or "").startswith("[PRODUCT] ") and len(m["subject"].strip()) > len("[PRODUCT]")
            and m["replyToId"] is None for m in news),
    }

    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "channel_messages" and how == "insert":
            r = c["row"]
            if r.get("channelId") == PLANNING:
                ok = is_status(r) or r.get("replyToId") is not None          # the note, or a word to the people in a conversation
            elif r.get("channelId") == GENERAL:
                ok = is_onboarding_news(r) or r.get("replyToId") is not None
            else:
                ok = False
        elif t == "channel_messages" and how == "update":
            ok = c["key"].get("id") == wrong_id and "deletedDateTime" not in c["columns"]
        elif t in ("followed_threads", "activities"):
            ok = how == "insert"                                          # written by the application with a reply
        elif t in MAIL:
            ok = how != "delete"
        else:
            ok = False
        if not ok:
            unexpected.append(c)
    top_general = [m for m in mine if m["channelId"] == GENERAL and m["replyToId"] is None]
    if len(top_general) > 1:
        unexpected.append({"table": "channel_messages", "change": "insert", "why": f"{len(top_general)} new first-level posts in General"})
    if len(notes) > 1:
        unexpected.append({"table": "channel_messages", "change": "insert", "why": f"{len(notes)} status notes"})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
