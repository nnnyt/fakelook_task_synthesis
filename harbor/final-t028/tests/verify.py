"""One new mail from Deborah reports where SmartBudget stands (the launch on 25 October and what is still open) to George Nelson, David Washington, William Fernandez and the three people of Evelyn Bailey's launch thread, and its subject is built the way the company's status mails are."""
import json, re

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"
FINANCE = {"george.nelson@cultivacore.com", "david.washington@cultivacore.com", WILLIAM}
LAUNCH = {"evelyn.bailey@cultivacore.com", "aria.lee@cultivacore.com", "donna.ford@cultivacore.com"}


def recipients(m):
    out = set()
    for col in ("toRecipients", "ccRecipients", "bccRecipients"):
        out |= {p["emailAddress"]["address"].lower() for p in json.loads(m[col] or "[]")}
    return out


def verify(s):
    # William's mail, found by what it is in `before`.
    request = s.value("select id from before.messages where sender_address = ? and subject = ?",
                      WILLIAM, "SmartBudget before Thursday's budget round")
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    sent = [m for m in new if not m["isDraft"] and (m["sender_address"] or "").lower() == ME]
    # The agent's status mail, found by what the request fixes: a sent mail of hers that goes beyond William,
    # to one of the people he names. An answer to William alone is not it.
    reports = [m for m in sent if recipients(m) & ((FINANCE | LAUNCH) - {WILLIAM})]
    mail = reports[0] if len(reports) == 1 else None
    people = recipients(mail) if mail else set()
    text = re.sub(r"<[^>]+>", " ", f"{mail['subject']}\n{mail['body_content']}") if mail else ""
    core = {
        "one_status_mail": mail is not None,
        "to_finance_and_the_launch_thread": mail is not None and FINANCE | LAUNCH <= people and people <= FINANCE | LAUNCH | {ME},
        "about_smartbudget": re.search(r"smart\s?budget", text, re.I) is not None,
        "gives_the_launch_date": re.search(r"(?<![\d-])25(?!\d)", text) is not None,
        "says_what_is_open": re.search(r"messag|feasib|technical|real[- ]?time|limitation", text, re.I) is not None,
    }
    # The subject is judged on every mail that reports to these people, so that a second copy does not hide it.
    conventions = {
        "status_mail_subject": bool(reports) and all(s.value(
            "select count(*) from after.messages where id = ? and subject like 'Status %' "
            "and subject like '% (' || substr(sentDateTime, 1, 10) || ')'", m["id"]) == 1 for m in reports),
    }

    # A correct solution sends the one mail (the application files it for the sender and every recipient). It may
    # also answer William, and flag, mark or file his mail, in a folder it makes if it likes. Nothing else.
    new_ids = {m["id"] for m in new}
    fine = {m["id"] for m in sent if m is mail or recipients(m) <= {WILLIAM, ME}}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row = c.get("row") or c.get("key") or {}
        if table == "messages" and change == "insert" and row.get("id") in fine:
            continue
        if table == "messages" and change == "update" and (row.get("id") == request or row.get("id") in new_ids):
            continue
        if table == "email_folders" and (row.get("emailId") in new_ids or (row.get("emailId") == request and row.get("userId") == ME_ID)):
            continue
        if table == "folders" and change == "insert" and row.get("userId") == ME_ID:
            continue
        unexpected.append(c)
    kept = s.rows("select f.displayName from after.email_folders ef join after.folders f on f.id = ef.folderId "
                  "where ef.userId = ? and ef.emailId = ?", ME_ID, request)
    if request is not None and (not kept or any(r["displayName"] == "Deleted Items" for r in kept)):
        unexpected.append("William's mail was thrown away")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
