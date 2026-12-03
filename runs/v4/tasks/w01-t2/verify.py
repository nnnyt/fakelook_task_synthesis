"""w01-t2: one mail sent today from Deborah's account to the five other FY26 Budget Planning stakeholders and Cameron Bryant, reporting William's four points, with the subject 'Status FY26 Budget Planning (2025-10-14)' and importance high."""
import json
import re

ME = "deborah.hamilton@cultivacore.com"
# The stakeholders of William's last status mail without Deborah (she sends it), plus Cameron Bryant from his request.
REQUIRED = {"lucas.wilson@cultivacore.com", "lucas.ward@cultivacore.com", "ella.rodriguez@cultivacore.com",
            "joseph.moore@cultivacore.com", "mark.alexander@cultivacore.com", "cameron.bryant@cultivacore.com"}
# A copy to herself or to the Finance team is no fault.
FINANCE = {"william.fernandez@cultivacore.com", "david.washington@cultivacore.com", "george.nelson@cultivacore.com"}
ALLOWED = REQUIRED | FINANCE | {ME}


def addresses(text):
    try:
        return {r["emailAddress"]["address"].lower() for r in json.loads(text or "[]")}
    except (ValueError, KeyError, TypeError):
        return set()


def people(m):
    return addresses(m["toRecipients"]) | addresses(m["ccRecipients"]) | addresses(m["bccRecipients"])


def verify(s):
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    # The agent's status mail, found by what the request fixes: a new mail (sent or draft) that goes
    # to at least three of the stakeholders. A reply to William goes to him alone and is not it.
    target = [m for m in new if len(people(m) & REQUIRED) >= 3]
    m = target[0] if len(target) == 1 else None
    subject = (m["subject"] or "") if m else ""
    body = re.sub(r"\s+", " ", (m["body_content"] or "").lower()) if m else ""
    # A draft has no sent time; its day is the day it was written, so that only the core fails for it.
    day = (m["sentDateTime"] or m["createdDateTime"] or "")[:10] if m else ""
    core = {
        "one_mail": m is not None,
        "sent": bool(m) and not m["isDraft"] and bool(m["sentDateTime"]) and (m["from_address"] or "").lower() == ME and day == "2025-10-14",
        "recipients": bool(m) and REQUIRED <= people(m) <= ALLOWED,
        "about_the_project": bool(m) and "budget" in subject.lower(),
        "rounds_done": bool(m) and "product" in body and "engineering" in body,
        "gap": bool(m) and re.search(r"0[.,]8 ?(%|percent)", body) is not None,
        "final_numbers_24": bool(m) and re.search(r"\b24(th)?\b", body) is not None,
        "board_28": bool(m) and "board" in body and re.search(r"\b28(th)?\b", body) is not None,
    }
    conventions = {
        # subject like 'Status %' and subject like '% (' || substr(sentDateTime, 1, 10) || ')', with the project's name
        "status_mail_subject": bool(m) and subject.startswith("Status FY26 Budget Planning")
                               and subject.endswith(" (" + day + ")"),
        # importance = 'high' (the mail goes to six people)
        "broad_mail_importance": bool(m) and m["importance"] == "high",
    }
    # Allowed besides the status mail: a mail or reply that goes only to William, his Finance colleagues or Deborah
    # herself (telling him it is done), and the mailbox rows of these mails. Marking a mail read is no fault.
    ok_ids = {x["id"] for x in new if (m and x["id"] == m["id"]) or (people(x) and people(x) <= FINANCE | {ME} and not x["isDraft"])}
    unexpected = []
    for c in s.changes:
        if c["change"] == "insert" and c["table"] == "messages" and c["row"]["id"] in ok_ids:
            continue
        if c["change"] == "insert" and c["table"] == "email_folders" and c["row"]["emailId"] in ok_ids:
            continue
        if c["change"] == "update" and c["table"] == "email_folders" and set(c["columns"]) <= {"isRead"}:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
