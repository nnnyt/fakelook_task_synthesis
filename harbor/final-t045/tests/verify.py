"""One new card for Harriet Calloway with the company of Kevin Daniels' card and the title, mail address and phone of Emily's mail, in the department of outside directors; and one post of Deborah's in Product/General about her and the kickoff on 21 October, a first-level post whose subject begins with '[PRODUCT] '."""
import json
import re

EMAIL = "harriet.calloway@hcsolutions.com"
TEAM_TAG = "PRODUCT"
GENERAL = 6  # Product/General


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    # ---- the card ----
    new_cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    # The agent's card, found by the person (name or mail address), not by a convention.
    mine = [c for c in new_cards if "calloway" in (c["displayName"] or "").lower() or EMAIL in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None
    kevin = s.rows("select companyName from before.contacts where displayName = 'Kevin Daniels' and department = 'External'")[0]
    phones = (_json(c["businessPhones"], []) + [c["mobilePhone"] or ""]) if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]
    name = (c["displayName"] or "").lower() if c else ""
    title = (c["jobTitle"] or "").lower() if c else ""

    # ---- the post ----
    new_posts = s.rows("select * from after.channel_messages where id not in (select id from before.channel_messages) "
                       "and deletedDateTime is null")
    # The agent's post, found by the channel and by what it is about (the new person), not by a convention.
    about = [m for m in new_posts if m["channelId"] == GENERAL
             and re.search(r"calloway|harriet", (m["bodyContent"] or "") + " " + (m["subject"] or ""), re.I)]
    # A reply that also names her (a note under the post) is allowed: the first-level post counts when there is one.
    top = [m for m in about if m["replyToId"] is None]
    pick = top if top else about
    p = pick[0] if len(pick) == 1 else None
    text = ((p["subject"] or "") + " " + (p["bodyContent"] or "")) if p else ""

    core = {
        "one_card": c is not None,
        "name": "harriet" in name and "calloway" in name,
        "email": bool(c) and any(str(e.get("address", "")).strip().lower() == EMAIL
                                 for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        # the company is that of Kevin Daniels' card in the base data
        "company": bool(c) and (c["companyName"] or "").strip().lower() == kevin["companyName"].lower(),
        "job_title": "director" in title and "clinical" in title,
        "phone": any(d.endswith("6155550147") for d in digits),
        "one_post": p is not None,
        # the new kickoff day: 21 October (21 Oct, October 21st, 10/21, 2025-10-21 ...)
        "kickoff_date": bool(p) and re.search(r"(?<!\d)21(st)?(?!\d)", text) is not None,
    }
    conventions = {
        # department = 'Key Contact'
        "external_executive_department": bool(c) and (c["department"] or "").strip() == "Key Contact",
        # subject like '[PRODUCT] %' and replyToId is null
        "announcement_subject_label": bool(p) and (p["subject"] or "").startswith("[" + TEAM_TAG + "] ")
                                      and p["replyToId"] is None,
    }

    # A correct solution adds the card and posts in Product/General. Answering Emily, tidying her
    # mail, and more messages in Product/General (a reply in the thread) are allowed.
    request = s.value("select id from before.messages where subject = 'New person on the onboarding pilot'")

    def allowed(ch):
        table, change = ch["table"], ch["change"]
        if table == "contacts":
            return change == "insert" and c is not None and ch["row"]["id"] == c["id"]
        if table == "channel_messages":
            return change == "insert" and ch["row"].get("channelId") == GENERAL
        if table == "followed_threads":
            return change == "insert"
        if table in ("messages", "email_folders", "folders"):
            if change == "insert":
                return True
            if change == "update":
                key = ch.get("key", {})
                return table == "folders" or key.get("id") == request or key.get("emailId") == request
        return False

    unexpected = [ch for ch in s.changes if not allowed(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
