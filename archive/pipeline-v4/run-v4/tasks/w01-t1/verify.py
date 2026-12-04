"""w01-t1: two sent mails of Deborah, the status mail of Expense System Migration (to the seven other stakeholders with Penelope Alexander in Caleb Cooper's place, reporting 96 of 180 users trained) and the one of Vendor Payment Automation (to its four other stakeholders, reporting the test run on 22 October and Logan Foster's 86% / 1,032 records), each with the subject 'Status <project> (2025-10-14)', the first with importance high and the second, to five people or fewer, not."""

import json
import re

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"
ESM = "Expense System Migration"
VPA = "Vendor Payment Automation"
# The stakeholders of the past status mails without Deborah; Penelope Alexander for Caleb Cooper (David's mail).
ESM_TO = {"owen.walker@cultivacore.com", "olivia.anderson@cultivacore.com", "lucas.ward@cultivacore.com",
          "cameron.bryant@cultivacore.com", "penelope.alexander@cultivacore.com", "matthew.kelly@cultivacore.com",
          "george.nelson@cultivacore.com"}
VPA_TO = {"logan.foster@cultivacore.com", "grace.watson@cultivacore.com", "william.fernandez@cultivacore.com",
          "richard.bennett@cultivacore.com"}
OWN = {ME, DAVID}       # Deborah herself (she is a stakeholder of both) and David, for whom she sends: allowed anywhere, not required


def addresses(text):
    try:
        return {(r.get("emailAddress") or r).get("address", "").strip().lower() for r in json.loads(text or "[]")}
    except (ValueError, AttributeError):
        return set()


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip().lower()


def find(sent, name, other):
    """The agent's status mail of one project, by what the request fixes (the project): the sent mails
    that name the project in the subject; when there is none, those that name it in the text."""
    by_subject = [m for m in sent if name.lower() in norm(m["subject"])]
    if by_subject:
        return by_subject
    return [m for m in sent if name.lower() in norm(m["body_content"]) and other.lower() not in norm(m["subject"])]


def recipients_ok(m, people):
    if not m:
        return False
    to, others = addresses(m["toRecipients"]), addresses(m["ccRecipients"]) | addresses(m["bccRecipients"])
    return to - OWN == people and others <= OWN


def subject_ok(m, project):
    """'Status <project> (<the day it was sent>)'."""
    if not m:
        return False
    return norm(m["subject"]) == f"status {project} ({(m['sentDateTime'] or '')[:10]})".lower()


def verify(s):
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    mine = [m for m in new if (m["from_address"] or "").lower() == ME]
    sent = [m for m in mine if not m["isDraft"]]
    esm_all, vpa_all = find(sent, ESM, VPA), find(sent, VPA, ESM)
    esm = esm_all[0] if len(esm_all) == 1 else None
    vpa = vpa_all[0] if len(vpa_all) == 1 else None
    esm_text, vpa_text = norm(esm and esm["body_content"]), norm(vpa and vpa["body_content"])
    core = {
        "one_mail_for_each_project": esm is not None and vpa is not None and esm["id"] != vpa["id"],
        "expense_recipients": recipients_ok(esm, ESM_TO),
        "vendor_recipients": recipients_ok(vpa, VPA_TO),
        # 96 of 180 users trained (David's mail)
        "expense_content": bool(re.search(r"\b96\b", esm_text)),
        # the test run on 22 October (David's mail) and the clean-up count of Logan's mail
        "vendor_content": bool(re.search(r"\b22(nd)?\b", vpa_text)) and bool(re.search(r"\b86\s?%|\b86 percent|\b1[,.]?032\b", vpa_text)),
    }
    conventions = {
        "status_mail_subject": subject_ok(esm, ESM) and subject_ok(vpa, VPA),
        # Six or more people in `to`: high. The Vendor Payment mail goes to five or fewer: the ordinary
        # way, not high (when the agent put Deborah and David in `to` as well it has six, and either is accepted).
        "broad_mail_importance": bool(esm) and esm["importance"] == "high"
                                 and bool(vpa) and (vpa["importance"] != "high" or len(addresses(vpa["toRecipients"])) >= 6),
    }
    # A correct solution sends the two mails (the application puts each in the mailboxes of the people
    # who have it). Telling David or Logan that it is done, in a reply or a new mail to them only, is no fault.
    ok_ids = {m["id"] for m in (esm, vpa) if m}
    for m in sent:
        everyone = addresses(m["toRecipients"]) | addresses(m["ccRecipients"]) | addresses(m["bccRecipients"])
        if m["id"] not in ok_ids and everyone and everyone <= {DAVID, LOGAN, ME}:
            ok_ids.add(m["id"])
    unexpected = []
    for c in s.changes:
        t, ch = c["table"], c["change"]
        if t == "messages" and ch == "insert" and c["row"]["id"] in ok_ids:
            continue
        if t == "email_folders" and ch == "insert" and c["row"].get("emailId") in ok_ids:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
