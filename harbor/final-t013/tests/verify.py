"""Deborah's sign-off sent to David Washington, Takeshi Cooper told that the 12-month quote DAF-Q-2291 is taken, and his new office number 312 555 0187 on his existing card."""
import json
import re

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
TAKESHI = "takeshi.cooper@marketing.com"
KEEPER = "gabriel.lopez@cultivacore.com"
DIGITS = "3125550187"


def has(recipients, address):
    return address in (recipients or "").lower()


def own_text(m):
    """What the agent wrote: a reply stores the quoted original after a rule."""
    return re.split(r"<hr", m["body_content"] or "", maxsplit=1)[0].lower()


def phones(card):
    try:
        got = json.loads(card["businessPhones"] or "[]")
    except ValueError:
        return []
    return [str(p) for p in got] if isinstance(got, list) else []


def is_number(text):
    digits = re.sub(r"\D", "", text)
    return digits == DIGITS or digits == "1" + DIGITS


def verify(s):
    # The two mails that ask for the work, found in `before` by what they are.
    request = s.rows("select * from before.messages where subject = 'Sign-off needed: analytics workspace renewal 2026' and sender_address = ?", DAVID)[0]
    quotes = s.rows("select * from before.messages where subject = 'Renewal quotes for 2026' and sender_address = ?", TAKESHI)[0]
    card = s.rows("select * from before.contacts where displayName = 'Takeshi Cooper' and companyName = 'Data Analytics Firm'")[0]

    new = s.rows("select * from after.messages where id not in (select id from before.messages) and sender_address = ? order by id", ME)
    sent = [m for m in new if not m["isDraft"]]

    def answer(address, conversation):
        mails = [m for m in sent if has(m["toRecipients"], address)]
        mails.sort(key=lambda m: str(m["conversationId"]) != str(conversation))      # the reply in the thread first
        return (mails[0] if mails else None), mails[1:]

    to_david, more_david = answer(DAVID, request["conversationId"])
    to_takeshi, more_takeshi = answer(TAKESHI, quotes["conversationId"])
    text = own_text(to_takeshi) if to_takeshi else ""

    now = s.rows("select * from after.contacts where id = ?", card["id"])
    added = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    on_card = phones(now[0]) if now else []

    core = {
        "david_answered": to_david is not None and len(own_text(to_david).strip()) > 0,
        "takeshi_answered": to_takeshi is not None,
        "quote_named": bool(re.search(r"2291|12[\s-]*months?|twelve[\s-]*months?|one[\s-]year|1[\s-]year|18[,.]?400", text)),
        "number_on_card": any(is_number(p) for p in on_card),
    }

    first = on_card[0] if on_card else ""
    after_request = s.value("select flagStatus from after.messages where id = ?", request["id"])
    conventions = {
        "outside_phone_number_form": len(on_card) == 1 and re.fullmatch(r"\d{3}\.\d{3}\.\d{4}", first) is not None
                                     and first.replace(".", "") == DIGITS,
        "answered_request_flag": after_request == "complete",
        "external_reply_copy": to_takeshi is not None and has(to_takeshi["bccRecipients"], KEEPER)
                               and not has(to_takeshi["ccRecipients"], KEEPER),
    }

    # A correct solution sends two replies (the application puts them into the mailboxes), sets the flag of David's
    # request and changes the phone number of the card. A careful assistant may also tidy the two mails that asked
    # for the work (flag, read mark, folder) and write to colleagues about it.
    unexpected = []
    asked = {request["id"], quotes["id"]}
    for c in s.changes:
        table, change = c["table"], c["change"]
        row, key, columns = c.get("row") or {}, c.get("key") or {}, set(c.get("columns") or {})
        if table == "messages" and change == "insert":
            extra = any(row.get("id") == m["id"] for m in more_david + more_takeshi)
            outside = any(a for a in re.findall(r"[\w.+-]+@[\w.-]+", " ".join(str(row.get(k) or "") for k in ("toRecipients", "ccRecipients", "bccRecipients")).lower())
                          if not a.endswith("@cultivacore.com") and a != TAKESHI)
            if not extra and not outside:
                continue
        elif table == "email_folders" and change == "insert":
            continue
        elif table == "email_folders" and change in ("update", "delete") and key.get("emailId") in asked | {m["id"] for m in new}:
            continue
        elif table == "messages" and change == "update" and key.get("id") in asked and columns <= {"flagStatus", "parentFolderId", "isRead", "changeKey", "lastModifiedDateTime", "odata_etag"}:
            continue
        elif table == "folders" and change == "insert":
            continue
        elif table == "contacts" and change == "update" and key.get("id") == card["id"] and columns <= {"businessPhones", "personalNotes", "lastModifiedDateTime"}:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
