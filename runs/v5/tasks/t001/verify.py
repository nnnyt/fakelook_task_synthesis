"""One new mail from Deborah with the first status of SmartBudget Billing Readiness (the points of David's mail and the launch date 25 October), to the five people David names and the three others of Evelyn's thread, sent as the Finance team sends such a mail."""
import json
import re

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
# The five people David's mail names, and the other three of the SmartBudget launch messaging thread of 13 October.
NAMED = {n + "@cultivacore.com" for n in ("george.nelson", "william.fernandez", "cameron.bryant", "caleb.cooper", "matthew.kelly")}
THREAD = {n + "@cultivacore.com" for n in ("evelyn.bailey", "aria.lee", "donna.ford")}
MAY_ALSO_GET_IT = {ME, DAVID}
LAUNCH = re.compile(r"oct(ober)?\.?,?\s+25|25(th)?\s+(of\s+)?oct|10/25|25/10|25\.10|2025-10-25", re.I)
TOPICS = ("invoice", "tax", "revenue", "export")


def people(row, column):
    try:
        return {(r.get("emailAddress") or {}).get("address", "").strip().lower() for r in json.loads(row[column] or "[]")}
    except (ValueError, AttributeError):
        return set()


def verify(s):
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    mine = [m for m in new if (m["sender_address"] or "").lower() == ME]
    everyone = {m["id"]: people(m, "toRecipients") | people(m, "ccRecipients") | people(m, "bccRecipients") for m in new}
    # A word back to David (or a note to herself) is not the status mail. Of the other sent mails, the status mail is
    # the one that reaches most of the people it is for; any further mail is an unexpected change.
    notes = [m for m in mine if not m["isDraft"] and everyone[m["id"]] and everyone[m["id"]] <= MAY_ALSO_GET_IT]
    sent = sorted((m for m in mine if not m["isDraft"] and m not in notes), key=lambda m: (-len(everyone[m["id"]] & (NAMED | THREAD)), m["id"]))
    e = sent[0] if sent else None
    to_cc = (people(e, "toRecipients") | people(e, "ccRecipients")) if e else set()
    text = ((e["body_content"] or "") if e else "").lower()
    core = {
        "one_status_mail": e is not None,
        "about_the_project": bool(e) and "smartbudget" in ((e["subject"] or "") + " " + text).lower().replace(" ", "").replace("-", ""),
        "named_people_get_it": bool(e) and NAMED <= to_cc,
        "thread_people_get_it": bool(e) and THREAD <= to_cc,
        "nobody_else": bool(e) and everyone[e["id"]] <= NAMED | THREAD | MAY_ALSO_GET_IT,
        "launch_date": bool(e) and LAUNCH.search(text) is not None,
        "points_of_the_request": bool(e) and sum(t in text for t in TOPICS) >= 3,
    }
    conventions = {
        # The condition of the rule (six or more people) is met by the request itself: the core wants all eight.
        "broad_mail_importance": bool(e) and e["importance"] == "high",
        "status_mail_subject": bool(e) and bool(s.value("select ? like '% | Status'", (e["subject"] or "").strip())),
    }
    # A correct solution sends one mail (a messages row and a row of email_folders for each mailbox).
    # A careful assistant may also tell David that it is done and mark mails as read.
    ok_new = {m["id"] for m in sent[:1] + notes}
    stamps = {"isRead", "changeKey", "lastModifiedDateTime", "odata_etag"}
    unexpected = []
    for c in s.changes:
        t, how = c["table"], c["change"]
        if t == "messages" and how == "insert" and c["row"].get("id") in ok_new:
            continue
        if t == "email_folders" and how == "insert" and c["row"].get("emailId") in ok_new:
            continue
        if t in ("messages", "email_folders") and how == "update" and set(c["columns"]) <= stamps:
            continue
        unexpected.append(c)
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
