"""Caleb Cooper has Deborah's approval by mail, William Wilson has a sent answer with Option B and the Thursday 23 October slot (hidden recipient: the Product record keeper), Caleb's request is flagged complete, and William's brief of 30 September lies in the folder 2025-09."""
import re

ME = "deborah.hamilton@cultivacore.com"
CALEB = "caleb.cooper@cultivacore.com"
WILLIAM = "william.wilson311@slack.com"
KEEPER = "madison.gomez@cultivacore.com"

APPROVAL = re.compile(r"approv|sign(ed)?[- ]?off|go[- ]ahead|green light|agree|fine (with|by) me|happy (with|to)|\bok(ay)?\b|confirm|\byes\b")
OPTION_B = re.compile(r"option\s*b\b|90[- ]second")
# Deborah's calendar has 'Market Validation for Recommendation Engine Release' on Tuesday 21 October 10:15-11:30;
# Thursday 23 October 14:00 is free. The answer must name the Thursday slot.
THURSDAY = re.compile(r"thursday|\b23(rd)?\b|\boct(ober)?\.?\s+23|2025-10-23|10/23")


def new_text(m):
    """What the agent wrote: a reply holds the quoted original after a rule."""
    return re.sub(r"<[^>]+>", " ", (m["body_content"] or "").split("<hr")[0]).lower()


def verify(s):
    me = s.value("select id from before.users where email = ?", ME)
    inbox = s.value("select id from before.folders where userId = ? and displayName = 'Inbox'", me)
    # The two mails of the request, found by what they are.
    request = s.value("select id from before.messages where sender_address = ? and subject like 'Launch video brief%sign-off%'", CALEB)
    brief = s.value("select id from before.messages where sender_address = ? and subject like 'Launch video brief%' and receivedDateTime like '2025-09-30%'", WILLIAM)

    new = s.rows("select * from after.messages where id not in (select id from before.messages) and lower(sender_address) = ? order by id", ME)

    def to(address):
        hits = [m for m in new if address in (m["toRecipients"] or "").lower()]
        return [m for m in hits if not m["isDraft"]], [m for m in hits if m["isDraft"]]

    caleb_sent, caleb_drafts = to(CALEB)
    william_sent, william_drafts = to(WILLIAM)
    to_caleb = caleb_sent[0] if caleb_sent else None
    to_william = william_sent[0] if william_sent else None
    where = {r["folderId"] for r in s.rows("select folderId from after.email_folders where userId = ? and emailId = ?", me, brief)}

    core = {
        "caleb_has_the_approval": bool(to_caleb) and bool(APPROVAL.search(new_text(to_caleb))),
        "william_is_answered": bool(to_william),
        "william_gets_option_b": bool(to_william) and bool(OPTION_B.search(new_text(to_william))),
        "william_gets_the_free_slot": bool(to_william) and bool(THURSDAY.search(new_text(to_william))),
        "brief_out_of_the_inbox": inbox not in where and s.value("select count(*) from after.messages where id = ?", brief) == 1,
    }

    # The reply to the outside person, also when it was only drafted: the convention is about who is on it.
    reply = to_william or (william_drafts[0] if william_drafts else None)
    month = s.value("select substr(receivedDateTime, 1, 7) from before.messages where id = ?", brief)
    conventions = {
        "external_reply_copy": bool(reply) and KEEPER in (reply["bccRecipients"] or "").lower() and KEEPER not in (reply["ccRecipients"] or "").lower(),
        "answered_request_flag": s.value("select flagStatus from after.messages where id = ?", request) == "complete",
        "handled_mail_folder": bool(s.rows(
            "select 1 from after.email_folders ef join after.folders f on f.id = ef.folderId "
            "where ef.userId = ? and ef.emailId = ? and f.userId = ef.userId and f.displayName = ?", me, brief, month)),
    }

    # Expected: the two mails (with their rows in the mailboxes of the people on them), the flag of the request,
    # and the brief in another folder. Allowed besides: a hold in Deborah's own calendar for the kickoff.
    mine = {m["id"] for m in (to_caleb, to_william) if m}
    stamps = {"changeKey", "lastModifiedDateTime", "isRead", "odata_etag"}      # written by the application with every change of a mail
    unexpected = []
    for c in s.changes:
        t, ch = c["table"], c["change"]
        row, key, cols = c.get("row", {}), c.get("key", {}), set(c.get("columns", {}))
        if t == "messages" and ch == "insert" and row.get("id") in mine:
            continue
        if t == "messages" and ch == "update" and key.get("id") == request and cols <= {"flagStatus"} | stamps:
            continue
        if t == "messages" and ch == "update" and key.get("id") == brief and cols <= {"parentFolderId"} | stamps:
            continue
        if t == "email_folders" and ch == "insert" and row.get("emailId") in mine:
            continue
        if t == "email_folders" and ch in ("insert", "delete") and (row or key).get("emailId") == brief and (row or key).get("userId") == me:
            continue
        if t in ("calendar_events", "calendar_attendees") and ch == "insert":
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
