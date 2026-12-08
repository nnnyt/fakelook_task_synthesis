"""Rahul Lewis's mail is forwarded (sent) once to Stephanie Wilson of support and Matthew Kelly, Mason Hamilton's mail
once to Jacob Levy alone and then lies in Deborah's Archive, and Linda Chang's two workshop mails lie in the folders
2025-09 and 2025-10 of the months they arrived in."""
import json
import re

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
STEPH = "s.wilson@cultivacore.com"          # Stephanie Wilson, Support Engineer (not stephanie.wilson@, Sales)
JACOB = "jacob.levy@cultivacore.com"
LEAD = "matthew.kelly@cultivacore.com"      # the binding lead_email of outside_mail_forward_recipient
REPLY = re.compile(r"\s*re\s*:", re.I)


def addresses(text):
    try:
        return {r["emailAddress"]["address"].strip().lower() for r in json.loads(text or "[]")}
    except (ValueError, KeyError, TypeError, AttributeError):
        return set()


def verify(s):
    # The mails of the request, found in `before` by what they are.
    out = s.rows("select id, subject, conversationId from before.messages where sender_address = 'rahul.lewis@legal.com' "
                 "and subject = 'Scheduled exports failing since Friday'")[0]
    inn = s.rows("select id, subject, conversationId from before.messages where sender_address = 'mason.hamilton@cultivacore.com' "
                 "and subject = 'Ticket summary for the Global Solutions renewal'")[0]
    linda = s.rows("select id, receivedDateTime, conversationId from before.messages where sender_address = 'linda.chang@slack.com' "
                   "and subject like '%Onboarding workshop%' order by receivedDateTime")
    conversations = {str(out["conversationId"]), str(inn["conversationId"])} | {str(m["conversationId"]) for m in linda}
    named = {out["id"], inn["id"]} | {m["id"] for m in linda}

    def places(mail):
        """The names of Deborah's folders that hold the mail now."""
        return [r["displayName"] for r in s.rows(
            "select f.displayName from after.email_folders ef join after.folders f on f.id = ef.folderId and f.userId = ef.userId "
            "where ef.userId = ? and ef.emailId = ?", ME_ID, mail)]

    new = s.rows("select * from after.messages where id not in (select id from before.messages)")

    def forwards_of(original, person):
        """Sent forwards of the original (forward_email writes 'Fwd: <subject>') whose `to` has the person."""
        return [m for m in new if original["subject"].lower() in (m["subject"] or "").lower()
                and not REPLY.match(m["subject"] or "") and not m["isDraft"]
                and (m["sender_address"] or "").lower() == ME and person in addresses(m["toRecipients"])]

    fo = forwards_of(out, STEPH)
    fi = forwards_of(inn, JACOB)
    f_out = fo[0] if len(fo) == 1 else None
    f_in = fi[0] if len(fi) == 1 else None
    to_out = addresses(f_out["toRecipients"]) if f_out else set()
    to_in = addresses(f_in["toRecipients"]) if f_in else set()

    core = {
        # The customer's mail goes to Stephanie of support; besides her at most the head of her team.
        "rahul_forwarded_to_stephanie": f_out is not None and to_out <= {STEPH, LEAD},
        "mason_forwarded_to_jacob": f_in is not None and to_in <= {JACOB, LEAD},
        # Put away: no longer in the Inbox, and not thrown away.
        "linda_mails_put_away": len(linda) == 2 and all(
            places(m["id"]) and "Inbox" not in places(m["id"]) and "Deleted Items" not in places(m["id"]) for m in linda),
    }
    conventions = {
        # An outside person's mail to Customer Service also goes to its head; a colleague's mail does not.
        "outside_mail_forward_recipient": f_out is not None and LEAD in to_out and f_in is not None and LEAD not in to_in,
        "handed_over_mail_filed": "Archive" in places(inn["id"]) and "Inbox" not in places(inn["id"]),
        # Each of Linda's mails in the folder named after the month it was received in, and only there.
        "handled_mail_folder": len(linda) == 2 and all(places(m["id"]) == [m["receivedDateTime"][:7]] for m in linda),
    }

    # A correct solution sends the two forwards (the application files them for everybody) and moves three mails.
    # Also allowed: answers in the three conversations (to Rahul, Mason or Linda), flags and read marks, and putting
    # Rahul's mail or Deborah's own answers to Linda somewhere other than Deleted Items.
    keep = {m["id"] for m in (f_out, f_in) if m}
    keep |= {m["id"] for m in new if str(m["conversationId"]) in conversations and REPLY.match(m["subject"] or "")}
    in_conversations = {r["id"] for r in s.rows("select id, conversationId from after.messages") if str(r["conversationId"]) in conversations}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "messages" and change == "insert" and c["row"]["id"] in keep:
            continue
        if table == "messages" and change == "update" and (c["key"].get("id") in in_conversations or c["key"].get("id") in keep):
            continue
        if table == "email_folders":
            row = c.get("row") or c.get("key") or {}
            if row.get("emailId") in keep:
                continue
            if row.get("emailId") in in_conversations and row.get("userId") == ME_ID:
                continue
        unexpected.append(c)
    for mail in [out["id"], inn["id"]] + [r["id"] for r in s.rows(
            "select id from before.messages where sender_address = ? and conversationId = ?", ME, linda[0]["conversationId"])]:
        if not places(mail) or "Deleted Items" in places(mail):
            unexpected.append(f"mail {mail} was thrown away")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
