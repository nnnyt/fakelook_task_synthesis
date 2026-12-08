"""The world of t002: Deborah's mailbox with her own folders for outside correspondence and her past handovers."""

ME = "deborah.hamilton@cultivacore.com"


def outside(w, name, address, subject, body, sent, folder=None, reply_to=None):
    """A mail of a person outside the company to Deborah; her copy is in `folder`, or in the Inbox (read)."""
    return w.mail.add_mail(subject, body, address, ME, sent=sent, folder=folder, reply_to=reply_to, read=True,
                           sender_name=name, from_name=name)


def answer(w, to, subject, body, sent, reply_to):
    """Deborah's answer to a mail; it stays in her Sent Items."""
    return w.mail.add_mail(subject, body, ME, to, sent=sent, reply_to=reply_to)


def handover(w, sender, subject, body, received, taker, note, forwarded):
    """A colleague's request that Deborah passed on: the original and her forward to the colleague who took it."""
    who = w.one("select displayName from users where email = ?", sender)["displayName"]
    original = w.mail.add_mail(subject, body, sender, ME, sent=received, folder="Archive")
    quoted = (f"{note}\n    <br/><br/>\n    <hr/>\n    <div>\n      <strong>From:</strong> {who}<br/>\n"
              f"      <strong>Sent:</strong> {received}<br/>\n      <strong>To:</strong> Deborah Hamilton<br/>\n"
              f"      <strong>Subject:</strong> {subject}\n    </div>\n    <br/>\n    <div>{body}</div>")
    w.mail.add_mail("Fwd: " + subject, quoted, ME, taker, sent=forwarded, reply_to=original, body_contentType="html")
    return original


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # The Looker reports of colleagues that the base data keeps in her Archive are ordinary mails
    # that she read or answered: they are in the Inbox like all the others.
    w.update("email_folders", "userId = 24 and folderId = 175", folderId=169)
    # Job candidates wrote from private addresses (external.com) and have no company; her copies of
    # their seven answers are not kept (her own mails to them stay in Sent Items).
    w.delete("email_folders", "userId = 24 and folderId = 169 and emailId in "
             "(select id from messages where sender_address like '%@external.com')")

    w.mail.add_folder("ProSoft Technologies")
    w.mail.add_folder("SecureNet Inc")
    w.mail.add_folder("Harborview Research")

    # Correspondence with people of outside companies that she has dealt with.
    m = outside(w, "Dana Whitfield", "dana.whitfield@securenetinc.com", "SSO add-on for your SecureNet workspace",
                "Hi Deborah,\n\nfollowing our call: the SSO add-on can be switched on for your workspace at no extra cost until the end of the term. "
                "Shall I enable it for the product group first?\n\nBest regards,\nDana Whitfield\nAccount Manager, SecureNet Inc",
                "2025-03-11 09:42", "SecureNet Inc")
    answer(w, "dana.whitfield@securenetinc.com", "Re: SSO add-on for your SecureNet workspace",
           "Hi Dana,\n\nyes please, product group first. Thanks for sorting this out.\n\nDeborah", "2025-03-11 15:20", m)
    outside(w, "Rohan Mehta", "rohan.mehta@securenetinc.com", "Audit log export: the format you asked about",
            "Hello Deborah,\n\nthe audit log export is available as CSV and as JSON lines; the field list is attached to the ticket. "
            "The retention is 13 months on your plan.\n\nRegards,\nRohan Mehta\nSolutions Engineer, SecureNet Inc",
            "2025-06-03 13:05", "SecureNet Inc")
    m = outside(w, "Dana Whitfield", "dana.whitfield@securenetinc.com", "Seat count check before the summer",
                "Hi Deborah,\n\nour records show 52 active seats in your SecureNet workspace against 60 licensed. "
                "Could you confirm that nobody is waiting for access?\n\nBest regards,\nDana Whitfield\nAccount Manager, SecureNet Inc",
                "2025-08-14 08:17", "SecureNet Inc")
    answer(w, "dana.whitfield@securenetinc.com", "Re: Seat count check before the summer",
           "Hi Dana,\n\nconfirmed, nobody is waiting. Several seats are unused since the reorganisation.\n\nDeborah", "2025-08-15 10:02", m)
    outside(w, "Rohan Mehta", "rohan.mehta@securenetinc.com", "Maintenance window on 20 September",
            "Hello Deborah,\n\na short note that the SecureNet console is read-only on Saturday 20 September between 06:00 and 08:00 UTC. "
            "Nothing to do on your side.\n\nRegards,\nRohan Mehta\nSolutions Engineer, SecureNet Inc",
            "2025-09-16 11:30", "SecureNet Inc")

    m = outside(w, "Helen Krause", "helen.krause@prosofttechnologies.com", "Roadmap briefing for the reporting module",
                "Dear Deborah,\n\nwe would like to walk your team through the reporting module roadmap for the second half of the year. "
                "Would the week of 12 May suit you?\n\nKind regards,\nHelen Krause\nCustomer Success, ProSoft Technologies",
                "2025-04-29 10:11", "ProSoft Technologies")
    answer(w, "helen.krause@prosofttechnologies.com", "Re: Roadmap briefing for the reporting module",
           "Dear Helen,\n\nthe week of 12 May works, Wednesday afternoon is best for us.\n\nDeborah", "2025-04-30 08:45", m)
    outside(w, "Tomas Rivera", "tomas.rivera@prosofttechnologies.com", "Invoice 2025-0718 - corrected billing address",
            "Hi Deborah,\n\nthe invoice 2025-0718 went out again with the corrected billing address, as you asked. The amount is unchanged.\n\n"
            "Best,\nTomas Rivera\nBilling, ProSoft Technologies", "2025-07-24 14:38", "ProSoft Technologies")
    outside(w, "Helen Krause", "helen.krause@prosofttechnologies.com", "Beta access to the new export API",
            "Dear Deborah,\n\nyour tenant now has beta access to the new export API. The documentation link is in the customer portal.\n\n"
            "Kind regards,\nHelen Krause\nCustomer Success, ProSoft Technologies", "2025-09-09 09:03", "ProSoft Technologies")
    m = outside(w, "Tomas Rivera", "tomas.rivera@prosofttechnologies.com", "Payment terms from October",
                "Hi Deborah,\n\nfrom October our payment terms change from 30 to 45 days for annual plans. No action needed, your next invoice already reflects it.\n\n"
                "Best,\nTomas Rivera\nBilling, ProSoft Technologies", "2025-10-02 12:26", "ProSoft Technologies")
    answer(w, "tomas.rivera@prosofttechnologies.com", "Re: Payment terms from October",
           "Hi Tomas,\n\nnoted, thank you.\n\nDeborah", "2025-10-02 16:10", m)

    m = outside(w, "Priya Raman", "priya.raman@harborviewresearch.com", "Interview request: product analytics practices",
                "Dear Ms Hamilton,\n\nwe are preparing a study on product analytics practices in mid-sized software companies. "
                "Would you be available for a 30 minute interview in June?\n\nWith kind regards,\nPriya Raman\nSenior Analyst, Harborview Research",
                "2025-05-20 07:55", "Harborview Research")
    answer(w, "priya.raman@harborviewresearch.com", "Re: Interview request: product analytics practices",
           "Dear Priya,\n\nhappy to. The mornings of 10 and 12 June are free.\n\nDeborah", "2025-05-21 09:12", m)
    outside(w, "Priya Raman", "priya.raman@harborviewresearch.com", "Your quotes for review",
            "Dear Deborah,\n\nplease find below the two passages in which we quote you. Let me know by Friday if anything should be changed.\n\n"
            "With kind regards,\nPriya Raman\nSenior Analyst, Harborview Research", "2025-07-08 15:47", "Harborview Research")
    outside(w, "Marcus Bell", "marcus.bell@harborviewresearch.com", "The study is out - your copy",
            "Hello Deborah,\n\nthe study was published this morning. Your complimentary copy is on its way by post.\n\n"
            "Best wishes,\nMarcus Bell\nPublications, Harborview Research", "2025-09-25 08:20", "Harborview Research")

    # Requests of colleagues that were not hers and that she passed on to the colleague who took them.
    h1 = handover(w, "nancy.ali@cultivacore.com", "Access to the security console for the contractor",
             "Hi Deborah,\n\nwe have a contractor starting on 4 August and he needs access to the security console. Can you set him up?\n\nThanks,\nNancy",
             "2025-07-22 09:14", "owen.walker@cultivacore.com",
             "Owen, the seats in SecureNet are managed by your team, not by me. Could you take this one? Nancy needs it by 4 August.", "2025-07-22 11:40")
    h2 = handover(w, "mary.williams@cultivacore.com", "Discount approval for the Fenwick deal",
             "Deborah,\n\nFenwick are asking for 18% on the three-year plan. Can you approve that so I can send the contract this week?\n\nMary",
             "2025-08-05 14:02", "cameron.bryant@cultivacore.com",
             "Cameron, pricing approvals above 15% are yours. Mary would like to send the contract this week.", "2025-08-06 08:25")
    h3 = handover(w, "caleb.murphy@cultivacore.com", "Training budget for the accessibility course",
             "Hi Deborah,\n\ntwo engineers have asked for the accessibility course in October (1,200 each). Could you sign off the budget?\n\nBest,\nCaleb",
             "2025-08-21 10:36", "lucas.ward@cultivacore.com",
             "Lucas, this is engineering budget, so it is for you to decide. Caleb needs an answer before the course is booked out.", "2025-08-21 13:05")
    h4 = handover(w, "ethan.coleman@cultivacore.com", "Custom SLA wording for a prospect",
             "Hi Deborah,\n\na prospect wants 99.95% uptime written into the contract instead of our standard wording. Can you tell me if we can commit to that?\n\nEthan",
             "2025-09-04 16:20", "grace.watson@cultivacore.com",
             "Grace, uptime commitments are an operations call. Can you answer Ethan directly?", "2025-09-05 09:10")
    h5 = handover(w, "jackson.carter@cultivacore.com", "On-call rota change in November",
             "Deborah,\n\nI would like to swap my on-call week in November (the 10th) with somebody. Who has to agree to that - you?\n\nJackson",
             "2025-09-18 08:48", "richard.foster@cultivacore.com",
             "Richard, the rota is yours. Jackson wants to swap his week of 10 November.", "2025-09-18 09:30")
    h6 = handover(w, "madison.gomez@cultivacore.com", "Parental leave: how do I apply?",
             "Hi Deborah,\n\nI would like to take parental leave from January. Do I apply through you, and what do you need from me?\n\nThanks,\nMadison",
             "2025-09-30 11:15", "olivia.anderson@cultivacore.com",
             "Olivia, could you walk Madison through the application? I am happy with the dates, the rest is with HR.", "2025-09-30 14:50")
    h7 = handover(w, "isaac.white@cultivacore.com", "Export of the support tickets for Q3",
             "Hi Deborah,\n\nfor the quarterly review I need an export of all support tickets of Q3 with their categories. Can you send it to me?\n\nIsaac",
             "2025-10-07 13:27", "daniel.hall@cultivacore.com",
             "Daniel, you have the ticket exports. Could you send Isaac the Q3 one? He needs it for the quarterly review.", "2025-10-08 08:15")

    # ---- 2. What the request needs ---------------------------------------------------------------
    # The renewal of the SecureNet contract: two quotes from the account manager, both answered.
    q1 = outside(w, "Dana Whitfield", "dana.whitfield@securenetinc.com", "Renewal quote for 2026 - CultivaCore",
                 "Hi Deborah,\n\nplease find our renewal quote for 2026 below.\n\nQuote SN-Q-4417\n60 seats, 12 months from 1 January 2026\nTotal: USD 21,600\n\n"
                 "The quote is valid until 31 October.\n\nBest regards,\nDana Whitfield\nAccount Manager, SecureNet Inc", "2025-10-06 09:20")
    answer(w, "dana.whitfield@securenetinc.com", "Re: Renewal quote for 2026 - CultivaCore",
           "Hi Dana,\n\nthank you. We only need 40 seats next year - could you send a quote for that?\n\nDeborah", "2025-10-07 10:05", q1)
    q2 = outside(w, "Dana Whitfield", "dana.whitfield@securenetinc.com", "Re: Renewal quote for 2026 - CultivaCore",
                 "Hi Deborah,\n\nof course. Here is the revised quote, it replaces the first one.\n\nQuote SN-Q-4431\n40 seats, 12 months from 1 January 2026\nTotal: USD 14,400\n\n"
                 "Valid until 31 October as before.\n\nBest regards,\nDana Whitfield\nAccount Manager, SecureNet Inc", "2025-10-09 08:41", reply_to=q1)
    answer(w, "dana.whitfield@securenetinc.com", "Re: Renewal quote for 2026 - CultivaCore",
           "Hi Dana,\n\nthat works for us, we accept the revised quote. You will get the purchase order from our side shortly.\n\nDeborah",
           "2025-10-10 09:15", q2)
    # A colleague's request about it that is not hers to handle.
    request = w.mail.add_mail(
        "Purchase order for the SecureNet renewal",
        "Hi Deborah,\n\nI saw in the forecast that the SecureNet contract is renewed for next year. Finance cannot release the payment without a purchase order. "
        "Could you raise one before the end of the month? I do not have the quote, so I cannot tell you the amount.\n\nThanks,\nDavid",
        "david.washington@cultivacore.com", ME, sent="2025-10-13 10:32", read=True)
    # h1..h7: the originals of the past handovers (each is also the id of its conversation).
    return {"request": request, "quote1": q1, "quote2": q2, "h1": h1, "h2": h2, "h3": h3, "h4": h4, "h5": h5, "h6": h6, "h7": h7}
