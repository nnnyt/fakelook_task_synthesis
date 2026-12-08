"""The world of t031: the papers that the Finance team sends by mail, Deborah's answered approval requests,
her correspondence with people outside the company, and the renewal of the usability sandbox at Cloud Services Inc."""
import json

ME = "deborah.hamilton@cultivacore.com"
ETHAN = "ethan.bryant@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
GEORGE = "george.nelson@cultivacore.com"
BRENDA = "brenda.simmons@ibm.com"


def outside(w, name, address, subject, body, sent, reply_to=None):
    """A mail of a person outside the company to Deborah, read, in her Inbox."""
    return w.mail.add_mail(subject, body, address, ME, sent=sent, reply_to=reply_to, read=True,
                           sender_name=name, from_name=name)


def answer_outside(w, to, subject, body, sent, reply_to, attachments=()):
    """Deborah's answer to a person outside the company."""
    return w.mail.add_mail(subject, body, ME, to, sent=sent, reply_to=reply_to, bcc=[ETHAN], attachments=attachments)


def approval(w, sender, subject, body, sent, answer=None, answered=None):
    """A colleague's request for Deborah's approval, and her answer when she gave one."""
    if answer is None:
        return w.mail.add_mail(subject, body, sender, ME, sent=sent, read=False), None
    request = w.mail.add_mail(subject, body, sender, ME, sent=sent, read=True, flagStatus="flagged")
    reply = w.mail.add_mail("Re: " + subject, answer, ME, sender, sent=answered, reply_to=request)
    return request, reply


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # Her answers to job candidates, who wrote from private addresses.
    ethan = w.one("select id from users where email = ?", ETHAN)["id"]
    ethan_inbox = w.one("select id from folders where userId = ? and displayName = 'Inbox'", ethan)["id"]
    for m in w.q("select m.id from messages m where m.sender_address = ? and m.toRecipients like '%@external.com%' and exists "
                 "(select 1 from messages o where o.conversationId = m.conversationId and o.sender_address like '%@external.com' "
                 "and o.receivedDateTime < m.receivedDateTime) order by m.id", ME):
        w.update("messages", "id = ?", (m["id"],),
                 bccRecipients=json.dumps([{"emailAddress": {"name": "Ethan Bryant", "address": ETHAN}}]))
        w.insert("email_folders", userId=ethan, emailId=m["id"], folderId=ethan_inbox, isRead=1)

    # Correspondence with people of outside companies.
    m = outside(w, "Katherine Rice", "katherine.rice@slack.com", "Partner webinar in September: your slot",
                "Hi Deborah,\n\nwe would like to give you the second slot of the partner webinar on 18 September, 20 minutes plus questions. "
                "Does that work, and what should the title of your part be?\n\nBest,\nKatherine Rice\nSales Director, Business Partners Ltd",
                "2025-08-05 13:18")
    answer_outside(w, "katherine.rice@slack.com", "Re: Partner webinar in September: your slot",
                   "Hi Katherine,\n\nthe second slot works. Title: 'What we learned from 200 onboarding interviews'. I will send slides a week before.\n\nDeborah",
                   "2025-08-06 09:40", m)
    m = outside(w, "Akiko Henry", "akiko.henry@consulting.com", "Research panel Q3: order details for our records",
                "Dear Deborah,\n\nbefore we recruit the Q3 panel our office needs the details of your order in writing: order number, amount, "
                "cost centre and billing address. Could you send them over?\n\nKind regards,\nAkiko Henry\nClient Success Manager, Strategic Consulting Group",
                "2025-08-27 15:02")
    d1 = answer_outside(w, "akiko.henry@consulting.com", "Re: Research panel Q3: order details for our records",
                   "Dear Akiko,\n\nattached is the order summary that our Finance team made out for the panel. Billing questions go to David Washington there.\n\nDeborah",
                   "2025-08-28 10:15", m,
                   attachments=[("Purchase_Order_Summary_20250828.pdf", "Order PO-2025-0388, research panel Q3, USD 6,200, cost centre 4410 Product. "
                                 "Bill to: CultivaCore, Finance, accounts payable.")])
    m = outside(w, "Miguel Mitchell", "miguel.mitchell@apple.com", "Joint pilot: who pays for what?",
                "Hello Deborah,\n\nour controller asks how the cost of the joint pilot is divided between us before he releases our share. "
                "Is there something from your side that I can give him?\n\nRegards,\nMiguel Mitchell\nProject Manager, Enterprise Software Co",
                "2025-09-29 11:47")
    d2 = answer_outside(w, "miguel.mitchell@apple.com", "Re: Joint pilot: who pays for what?",
                   "Hello Miguel,\n\nyes: William Fernandez of our Finance team worked the split out, it is attached. Hosting is ours, the integration work is shared.\n\nDeborah",
                   "2025-09-30 08:26", m,
                   attachments=[("Pilot_Cost_Split_20250930.xlsx", "Hosting: CultivaCore 100%. Integration work: 50/50. Support during the pilot: Enterprise Software Co 100%.")])
    m = outside(w, "Kevin Gonzalez", "kevin.gonzalez@slack.com", "Churn interviews: what do you ask?",
                "Hi Deborah,\n\nwe start recruiting the twelve former customers next week. To brief them we need to know what the conversation "
                "will be about - do you have the guide for the interviews already?\n\nBest regards,\nKevin Gonzalez\nProject Manager, Digital Marketing Agency",
                "2025-10-03 16:21")
    p_guide = answer_outside(w, "kevin.gonzalez@slack.com", "Re: Churn interviews: what do you ask?",
                   "Hi Kevin,\n\nthe guide is attached, 40 minutes in four blocks. Please do not pass the last block on to the participants.\n\nDeborah",
                   "2025-10-06 09:12", m,
                   attachments=[("Churn_Interview_Guide.pdf", "Block 1: how they used the product. Block 2: the moment they decided to leave. "
                                 "Block 3: what they use now. Block 4: what would bring them back.")])

    # The usability sandbox that Cloud Services Inc hosts for Product: earlier exchanges with its contact.
    t1 = outside(w, "Brenda Simmons", BRENDA, "Usability sandbox: usage in the first half of the year",
                 "Hi Deborah,\n\nyour sandbox ran at 61% of the booked capacity from January to June. Would you like to keep the four "
                 "environments, or go down to three for the rest of the term?\n\nBest regards,\nBrenda Simmons\nPartnership Manager, Cloud Services Inc",
                 "2025-06-24 10:08")
    r1 = answer_outside(w, BRENDA, "Re: Usability sandbox: usage in the first half of the year",
                        "Hi Brenda,\n\nplease keep all four. The churn study in autumn needs the fourth one.\n\nDeborah", "2025-06-25 08:51", t1)
    t2 = outside(w, "Brenda Simmons", BRENDA, "Usability sandbox: renewal for 2026",
                 "Hi Deborah,\n\nthe term of your sandbox ends on 31 December. We can renew for 2026 with the same four environments at "
                 "USD 38,400 for the year, or with three at USD 30,900. Which one shall I prepare?\n\nBest regards,\nBrenda Simmons\n"
                 "Partnership Manager, Cloud Services Inc", "2025-09-16 14:33")
    r2 = answer_outside(w, BRENDA, "Re: Usability sandbox: renewal for 2026",
                        "Hi Brenda,\n\nfour environments again, USD 38,400. Our Finance team will come back on the order.\n\nDeborah",
                        "2025-09-17 09:05", t2)
    m = outside(w, "Brenda Simmons", BRENDA, "Re: Usability sandbox: renewal for 2026",
                "Hi Deborah,\n\nthank you. One question for the setup: do you want to move to the new region in Frankfurt with the renewal? "
                "It means one weekend of migration.\n\nBest regards,\nBrenda Simmons\nPartnership Manager, Cloud Services Inc",
                "2025-09-18 11:20", reply_to=t2)
    r3 = answer_outside(w, BRENDA, "Re: Usability sandbox: renewal for 2026",
                        "Hi Brenda,\n\nyes, we move to Frankfurt. Any weekend in January is fine.\n\nDeborah", "2025-09-19 15:44", m)

    # Requests of colleagues for her approval.
    w.update("messages", "subject = 'Approval Needed for Project X' and sender_address = 'lucas.ward@cultivacore.com' "
             "and receivedDateTime like '2025-09-08%'", flagStatus="flagged")
    thread = w.one("select conversationId from messages where subject = 'Approval Needed for Project X' and receivedDateTime like '2025-09-08%' "
                   "and sender_address = 'lucas.ward@cultivacore.com'")["conversationId"]
    w.update("messages", "conversationId = ? and receivedDateTime > '2025-09-08T16:00'", (thread,), subject="Re: Approval Needed for Project X")
    # A bug report that went to Lisa Lewis and is closed as a duplicate.
    w.update("messages", "subject like 'high-priority bug PMGT-212%' and sender_address = 'richard.bennett@cultivacore.com' "
             "and receivedDateTime like '2025-10-13T12:18%'", flagStatus="notFlagged")

    william_old, william_old_reply = approval(
        w, WILLIAM, "For approval: conference travel of Product in Q3",
        "Hello Deborah,\n\nthree of your people are booked for the two conferences in September, USD 7,300 together. That is USD 1,100 "
        "above the travel line of Product. Do you approve the trips as booked?\n\nWilliam", "2025-07-15 09:27",
        "Hello William,\n\napproved. Both conferences matter for the launch; I take the difference out of the tooling line.\n\nDeborah",
        "2025-07-16 08:14")
    approval(w, "lisa.lewis@cultivacore.com", "Release notes for the August update - your approval",
             "Hi Deborah,\n\nthe release notes for the August update are in the drive, eleven items. Could you read them and approve them "
             "before they go to Marketing on Thursday?\n\nLisa", "2025-07-30 10:47",
             "Hi Lisa,\n\nread them. Item 7 should say 'export' and not 'download'; with that change they can go.\n\nDeborah", "2025-07-30 16:20")
    approval(w, GEORGE, "Approval needed: Product tooling forecast 2026",
             "Deborah,\n\nfor the 2026 plan I have the Product tooling line at USD 96,000, 4% above this year. Please review the forecast "
             "and approve it or send me your corrections by Friday.\n\nGeorge", "2025-08-19 07:58",
             "George,\n\nthe forecast is fine with me. The one open item is the usability sandbox, which we renew in the autumn; the amount "
             "in the plan is a fair estimate.\n\nDeborah", "2025-08-21 09:35")
    approval(w, "oliver.baker@cultivacore.com", "Beta invite list for approval",
             "Hi Deborah,\n\nthe invite list for the beta is ready, 60 accounts across the three segments. Could you look through it and "
             "approve it this week?\n\nOliver", "2025-09-02 13:22",
             "Hi Oliver,\n\nlooks right. Please take the two accounts in legal dispute off the list, then send it.\n\nDeborah", "2025-09-03 09:50")
    approval(w, DAVID, "For approval: invoice of the usability lab, August sessions",
             "Hi Deborah,\n\nthe usability lab sent their invoice for the August sessions, USD 3,450 for six sessions. Does that match what "
             "you ordered? I need your approval to pay it.\n\nThanks,\nDavid", "2025-09-17 11:14",
             "Hi David,\n\nyes, six sessions, the amount is right. Please pay it.\n\nDeborah", "2025-09-17 14:02")
    approval(w, WILLIAM, "For approval: Q4 travel reforecast for Product",
             "Hello Deborah,\n\nwe have reforecast travel for Q4. Product comes down from USD 14,000 to USD 9,500 after the two cancelled "
             "conferences. Please confirm that this is right, I need the approval of every budget owner.\n\nWilliam", "2025-09-29 15:05",
             "Hello William,\n\nconfirmed, USD 9,500 is enough for Q4.\n\nDeborah", "2025-09-30 08:33")
    approval(w, "emily.bailey@cultivacore.com", "Onboarding survey plan - need your approval",
             "Hi Deborah,\n\nhere is the plan for the onboarding survey: 12 questions, sent on day 7, sample of 400 new accounts. "
             "Can I have your approval so that we can start on the 20th?\n\nEmily", "2025-10-08 09:16",
             "Hi Emily,\n\ngood plan. Twelve questions are too many for day 7 - please cut it to eight, then you can start.\n\nDeborah",
             "2025-10-09 10:28")
    approval(w, "richard.bennett@cultivacore.com", "Pricing page wording for approval",
             "Hi Deborah,\n\nI rewrote the plan comparison on the pricing page after the tier change. Could you look through it and approve it "
             "before Friday? The draft is linked in the ticket.\n\nRichard", "2025-10-13 16:40")

    # Papers that the Finance team sent round.
    f1 = w.mail.add_mail("Cost centre report Product, first half-year",
                    "Hi Deborah,\n\nthe half-year report of your cost centre is attached, with a page of notes on the three lines that moved most. "
                    "Tell me if a booking looks wrong to you.\n\nDavid", DAVID, ME, sent="2025-07-10 14:20", read=True,
                    attachments=["Cost_Centre_Report_Product_H1_20250710.xlsx",
                                 ("Cost_Centre_Report_Notes_20250710.txt", "Tooling +8%: two licences bought early. Travel -12%. Research +3%.")])
    f2 = w.mail.add_mail("Budget round 2026: calendar and rules",
                    "All,\n\nthe budget round for 2026 starts on 1 September. The calendar and the rules for the round are attached; "
                    "the dates are fixed.\n\nGeorge", GEORGE,
                    [ME, "lucas.wilson@cultivacore.com", "donna.ford@cultivacore.com", "caleb.cooper@cultivacore.com"], sent="2025-08-21 08:05", read=True,
                    attachments=["Budget_Calendar_2026_20250821.pdf", "Budget_Rules_20250821.pdf"])
    f3 = w.mail.add_mail("Travel cost: what changes in Q4",
                    "Hello Deborah,\n\nfrom October the daily rates change and trips above USD 2,000 need the budget owner before booking. "
                    "A summary and the new rates are attached.\n\nWilliam", WILLIAM, [ME, "richard.bennett@cultivacore.com"], sent="2025-09-04 16:48", read=True,
                    attachments=["Travel_Cost_Summary_20250904.pdf", "Travel_Cost_Rates_20250904.xlsx"])
    f4 = w.mail.add_mail("Open orders on the Product cost centre",
                    "Hi Deborah,\n\nseven orders on your cost centre are still open, list attached. Could you tell me by the end of the month "
                    "which of them can be closed?\n\nDavid", DAVID, ME, sent="2025-09-24 10:31", read=True,
                    attachments=["Cost_Centre_Open_Orders_20250924.xlsx"])
    f5 = w.mail.add_mail("Forecast for Q4: template",
                    "Hello all,\n\nthe template for the Q4 forecast is attached, with a short guide. One sheet per cost centre, please.\n\nWilliam",
                    WILLIAM, [ME, "oliver.baker@cultivacore.com", "michelle.garcia@cultivacore.com"], sent="2025-10-07 09:12", read=True,
                    attachments=["Forecast_Template_Q4_20251007.xlsx", "Forecast_Guide_20251007.html"])

    # Documents that other teams, and Deborah for Product, sent round.
    p1 = w.mail.add_mail("Release notes August, draft",
                    "Hi Deborah,\n\nthe draft of the release notes for August is attached, eleven items so far.\n\nLisa",
                    "lisa.lewis@cultivacore.com", ME, sent="2025-07-22 11:36", read=True,
                    attachments=[("Release_Notes_August.txt", "1. Export to CSV. 2. Saved filters. 3. New onboarding checklist.")])
    p2 = w.mail.add_mail("Roadmap review: notes and priorities",
                    "Hi both,\n\nmy notes of yesterday's roadmap review and the priority table as we left it are attached. "
                    "Shout if I got something wrong.\n\nDeborah", ME, ["lisa.lewis@cultivacore.com", "emily.bailey@cultivacore.com"], sent="2025-08-12 17:02",
                    attachments=[("Roadmap_Review_Notes.txt", "Offline sync moves to Q1. Admin portal stays first."), "Feature_Priorities.xlsx"])
    p3 = w.mail.add_mail("Retro of sprint 41",
                    "Hi all,\n\nthe write-up of the sprint 41 retro is attached. Two actions are with Product.\n\nDonna",
                    "donna.ford@cultivacore.com", [ME, "lisa.lewis@cultivacore.com", "lucas.ward@cultivacore.com"], sent="2025-09-11 15:19", read=True,
                    attachments=["Sprint_Retro_Writeup.pdf"])
    p4 = w.mail.add_mail("Launch messaging, second draft",
                    "Hi Deborah,\n\nsecond draft of the launch messaging attached, with the campaign dates. Comments by Tuesday would be great.\n\nCaleb",
                    "caleb.cooper@cultivacore.com", ME, sent="2025-09-26 12:44", read=True,
                    attachments=["Launch_Messaging_Draft.html", "Launch_Campaign_Dates.xlsx"])
    p5 = w.mail.add_mail("Checklist for onboarding new vendors",
                    "Hello Deborah,\n\nyou asked what we need from a new vendor before the first order: the checklist is attached.\n\nOwen",
                    "owen.walker@cultivacore.com", ME, sent="2025-10-09 08:57", read=True,
                    attachments=[("Vendor_Onboarding_Checklist.txt", "Company registration. Tax number. Bank details on letterhead. Security questionnaire.")])

    # ---- 2. What the request needs ---------------------------------------------------------------
    brenda = outside(w, "Brenda Simmons", BRENDA, "Usability sandbox 2026: two things for the order",
                     "Hi Deborah,\n\nwe are ready to write the order for 2026 (four environments, USD 38,400). Two things are still missing:\n\n"
                     "1. Our accounts team needs your payment plan - when you pay which amount - as a document that I can hand on to them.\n"
                     "2. For the move to Frankfurt in January I need the name and the mail address of the person on your side who runs the migration with us.\n\n"
                     "Could I have both by Friday, 17 October?\n\nBest regards,\nBrenda Simmons\nPartnership Manager, Cloud Services Inc",
                     "2025-10-10 13:52")
    william = w.mail.add_mail(
        "For approval: payment plan for the Cloud Services renewal 2026",
        "Hello Deborah,\n\nBrenda Simmons of Cloud Services Inc asked you for a payment plan for the usability sandbox in 2026. This is what I propose:\n\n"
        "Order PO-2026-0147, USD 38,400 in four instalments of USD 9,600:\n"
        "- 15 January 2026\n- 15 April 2026\n- 15 July 2026\n- 15 October 2026\n"
        "Each by bank transfer, 30 days after their invoice.\n\n"
        "It is your budget, so I need your approval before it leaves the house. If you agree, please send the plan to Brenda yourself, in your answer "
        "to her mail: she is your contact, and I am at the auditors' until Thursday. It is a paper of Finance, so she should get it as a document "
        "that she can pass on, not as text in the mail.\n\nWilliam",
        WILLIAM, ME, sent="2025-10-13 09:38", read=True)
    return {"william": william, "brenda": brenda, "t1": t1, "t2": t2, "r1": r1, "r2": r2, "r3": r3,
            "william_old": william_old, "william_old_reply": william_old_reply,
            "f1": f1, "f2": f2, "f3": f3, "f4": f4, "f5": f5, "d1": d1, "d2": d2,
            "p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "p_guide": p_guide}
