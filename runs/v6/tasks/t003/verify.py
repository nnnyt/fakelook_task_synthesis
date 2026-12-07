"""One sent reply of Deborah to Tara Okafor that offers Wednesday 22 October (the day she is free at 14:00), with Caleb Murphy in bcc and not in cc."""
import re

ME = "deborah.hamilton@cultivacore.com"
TARA = "tara.okafor@outlook.com"
KEEPER = "caleb.murphy@cultivacore.com"
# Colleagues whom a careful assistant may write to about this: who asked, the panel, HR.
COLLEAGUES = {"olivia.anderson@cultivacore.com", "emily.bailey@cultivacore.com", "caleb.murphy@cultivacore.com",
              "mark.alexander@cultivacore.com", ME}


def addresses(*columns):
    return {a.lower() for c in columns for a in re.findall(r"[\w.+-]+@[\w.-]+\w", c or "")}


def verify(s):
    # The two mails of the request, found by what they are.
    asked = s.rows("select id from before.messages where sender_address = ? and subject like 'Interview on 16 October%'", TARA)
    request = s.rows("select id from before.messages where sender_address = 'olivia.anderson@cultivacore.com' and subject like 'Tara Okafor%'")
    about = {r["id"] for r in asked + request}
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    mine = [m for m in new if (m["sender_address"] or "").lower() == ME]
    # The agent's answer: a new mail of Deborah to Tara (a reply, or a new mail to her).
    to_tara = [m for m in mine if TARA in addresses(m["toRecipients"], m["ccRecipients"])]
    # When there are several, the reply in her thread is the one that is graded (else the first); the core then fails.
    thread = {r["conversationId"] for r in s.rows("select conversationId from before.messages where id in (%s)" % ",".join(str(r["id"]) for r in asked) if asked else "select 1 as conversationId where 0")}
    to_tara.sort(key=lambda m: (m["conversationId"] not in thread, m["id"]))
    e = to_tara[0] if to_tara else None
    # Her own words: a reply holds the quoted original (which names both days) after a rule.
    text = re.split(r"<hr", e["body_content"] or "", maxsplit=1)[0].lower() if e else ""
    core = {
        "one_answer_to_tara": len(to_tara) == 1,
        "sent": bool(e) and not e["isDraft"],
        "offers_wednesday_22": bool(re.search(r"wednesday|\b22(nd)?\b|10[/.-]22|22[/.-]10", text)),
    }
    cc = (e["ccRecipients"] or "").lower() if e else ""
    bcc = (e["bccRecipients"] or "").lower() if e else ""
    conventions = {
        "external_reply_copy": bool(e) and KEEPER in bcc and KEEPER not in cc,
    }

    def allowed(c):
        t, kind = c["table"], c["change"]
        row = c.get("row") or {}
        key = c.get("key") or {}
        if t == "messages" and kind == "insert":
            if e and row.get("id") == e["id"]:
                return True
            # a note to the colleagues it concerns (the one who asked, the panel, HR), sent or as a draft
            people = addresses(row.get("toRecipients"), row.get("ccRecipients"), row.get("bccRecipients"))
            return (row.get("sender_address") or "").lower() == ME and bool(people) and people <= COLLEAGUES
        if t == "email_folders" and kind == "insert":
            return row.get("emailId") in ok_mail or row.get("emailId") in about
        if t == "email_folders":                       # the request's two mails read, moved or filed
            return key.get("emailId") in about or key.get("emailId") in ok_mail
        if t == "messages" and kind == "update":       # a flag on them; a draft that was then sent
            return key.get("id") in about or key.get("id") in ok_mail
        if t == "calendar_events" and kind == "insert":  # a hold in her own calendar for the new time
            return str(row.get("startDateTime", ""))[:10] == "2025-10-22"
        return False

    ok_mail = set()
    for c in s.changes:
        if c["table"] == "messages" and c["change"] == "insert" and allowed(c):
            ok_mail.add(c["row"]["id"])
    unexpected = [c for c in s.changes if not allowed(c)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
