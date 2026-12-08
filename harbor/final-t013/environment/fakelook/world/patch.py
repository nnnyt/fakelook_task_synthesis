"""The world of t013: phone numbers on the cards of outside people, Deborah's answered sign-off requests,
her correspondence with outside people, and the renewal of the analytics workspace."""
import json

ME = "deborah.hamilton@cultivacore.com"
GABRIEL = "gabriel.lopez@cultivacore.com"
TAKESHI = "takeshi.cooper@marketing.com"
AREAS = ["212", "312", "415", "617", "206", "303", "404", "512", "602", "702", "713", "305", "215", "503", "615", "313"]


def business_number(cid):
    return f"{AREAS[cid % len(AREAS)]}.{200 + (cid * 37) % 700:03d}.{(cid * 7919) % 10000:04d}"


def mobile_number(cid):
    return f"+1 ({AREAS[(cid * 5 + 3) % len(AREAS)]}) {300 + (cid * 53) % 600:03d}-{(cid * 6151) % 10000:04d}"


def outside(w, name, address, subject, body, sent, reply_to=None):
    """A mail of a person outside the company to Deborah, read, in her Inbox."""
    return w.mail.add_mail(subject, body, address, ME, sent=sent, reply_to=reply_to, read=True,
                           sender_name=name, from_name=name)


def answer_outside(w, to, subject, body, sent, reply_to):
    """Deborah's answer to a person outside the company."""
    return w.mail.add_mail(subject, body, ME, to, sent=sent, reply_to=reply_to, bcc=[GABRIEL])


def signoff(w, sender, subject, body, sent, answer=None, answered=None):
    """A colleague's request for Deborah's sign-off, and her answer when she gave one."""
    if answer is None:
        return w.mail.add_mail(subject, body, sender, ME, sent=sent, read=False), None
    request = w.mail.add_mail(subject, body, sender, ME, sent=sent, read=True, flagStatus="complete")
    reply = w.mail.add_mail("Re: " + subject, answer, ME, sender, sent=answered, reply_to=request)
    return request, reply


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # Contact cards of people at outside companies: the office number, and for some a mobile number.
    card = w.one("select id from contacts where displayName = 'Takeshi Cooper' and companyName = 'Data Analytics Firm'")["id"]
    for c in w.q("select id, companyName from contacts where department = 'External' order by id"):
        if c["id"] == card:
            continue
        if c["companyName"] == "Data Analytics Firm" or c["id"] % 3 != 0:
            columns = {"businessPhones": json.dumps([business_number(c["id"])])}
            if c["id"] % 4 == 0:
                columns["mobilePhone"] = mobile_number(c["id"])
            w.update("contacts", "id = ?", (c["id"],), **columns)
    # The other cards of people at outside companies have an office number already.
    for c in w.q("select id, businessPhones from contacts where department is null and companyName != 'CultivaCore' "
                 "and businessPhones is not null order by id"):
        digits = "".join(ch for ch in json.loads(c["businessPhones"])[0] if ch.isdigit())[-10:]
        w.update("contacts", "id = ?", (c["id"],), businessPhones=json.dumps([f"{digits[:3]}.{digits[3:6]}.{digits[6:]}"]))

    # Her answers to job candidates, who wrote from private addresses.
    gabriel = w.one("select id from users where email = ?", GABRIEL)["id"]
    gabriel_inbox = w.one("select id from folders where userId = ? and displayName = 'Inbox'", gabriel)["id"]
    for m in w.q("select m.id from messages m where m.sender_address = ? and m.toRecipients like '%@external.com%' and exists "
                 "(select 1 from messages o where o.conversationId = m.conversationId and o.sender_address like '%@external.com' "
                 "and o.receivedDateTime < m.receivedDateTime) order by m.id", ME):
        w.update("messages", "id = ?", (m["id"],),
                 bccRecipients=json.dumps([{"emailAddress": {"name": "Gabriel Lopez", "address": GABRIEL}}]))
        w.insert("email_folders", userId=gabriel, emailId=m["id"], folderId=gabriel_inbox, isRead=1)

    # Correspondence with people of outside companies.
    m = outside(w, "Carol Schulz", "carol.schulz@slack.com", "Workshop notes and next steps",
                "Hi Deborah,\n\nthank you for the workshop last week. The notes are in the shared folder; the open point is who on your side "
                "owns the migration checklist. Could you name somebody?\n\nBest regards,\nCarol Schulz\nClient Success Manager, Professional Services LLC",
                "2025-07-15 08:52")
    answer_outside(w, "carol.schulz@slack.com", "Re: Workshop notes and next steps",
                   "Hi Carol,\n\nthanks for the notes. Lisa Lewis owns the checklist on our side; she will get in touch this week.\n\nDeborah",
                   "2025-07-15 13:27", m)
    m = outside(w, "Anna Baker", "anna.baker@legal.com", "Icon set: second round",
                "Hello Deborah,\n\nthe second round of the icon set is ready. We changed the stroke width as you asked and added the six "
                "missing states. Is Thursday fine for a walkthrough?\n\nKind regards,\nAnna Baker\nProject Manager, Creative Design Studio",
                "2025-08-26 14:10")
    answer_outside(w, "anna.baker@legal.com", "Re: Icon set: second round",
                   "Hello Anna,\n\nThursday is fine, any time after 14:00. Please bring the dark variants as well.\n\nDeborah",
                   "2025-08-27 09:03", m)
    m = outside(w, "Paul Tanaka", "paul.tanaka@dropbox.com", "Pilot of the feedback widget: results",
                "Dear Deborah,\n\nthe four-week pilot of the feedback widget ended on Friday. Response rate 11.4%, median time to answer "
                "38 seconds. I can present the details to your team if that is useful.\n\nRegards,\nPaul Tanaka\nBusiness Development Manager, Tech Innovations LLC",
                "2025-10-07 10:36")
    answer_outside(w, "paul.tanaka@dropbox.com", "Re: Pilot of the feedback widget: results",
                   "Dear Paul,\n\nthank you, those numbers are better than we expected. A presentation would be useful - I will come back to you "
                   "with two dates.\n\nDeborah", "2025-10-08 08:41", m)

    # The analytics workspace of Data Analytics Firm: earlier exchanges with the vendor's contact.
    t1 = outside(w, "Takeshi Cooper", TAKESHI, "Seat usage in your analytics workspace, first half of the year",
                 "Hi Deborah,\n\nour half-year check shows 18 of your 25 seats in active use. Shall we leave the workspace at 25 seats, "
                 "or would you like to reduce it for the rest of the term?\n\nBest regards,\nTakeshi Cooper\nOperations Manager, Data Analytics Firm",
                 "2025-06-17 09:24")
    r1 = answer_outside(w, TAKESHI, "Re: Seat usage in your analytics workspace, first half of the year",
                        "Hi Takeshi,\n\nplease leave it at 25. Two more teams start with the workspace in July.\n\nDeborah", "2025-06-18 11:05", t1)
    t2 = outside(w, "Takeshi Cooper", TAKESHI, "Workspace renewal for 2026: timing",
                 "Hi Deborah,\n\nyour current term ends on 31 December. When would you like to receive our offer for 2026, and for which "
                 "terms should I prepare it?\n\nBest regards,\nTakeshi Cooper\nOperations Manager, Data Analytics Firm", "2025-09-23 15:48")
    r2 = answer_outside(w, TAKESHI, "Re: Workspace renewal for 2026: timing",
                        "Hi Takeshi,\n\nearly October would be good. Please quote 25 seats for 12 and for 24 months, so that we can compare.\n\nDeborah",
                        "2025-09-24 08:19", t2)
    m = outside(w, "Takeshi Cooper", TAKESHI, "Re: Workspace renewal for 2026: timing",
                "Hi Deborah,\n\nwill do. Should the quotes include the export add-on that you tried in spring?\n\nBest regards,\nTakeshi Cooper\n"
                "Operations Manager, Data Analytics Firm", "2025-09-25 10:02", reply_to=t2)
    r3 = answer_outside(w, TAKESHI, "Re: Workspace renewal for 2026: timing",
                        "Hi Takeshi,\n\nno add-on, thank you. We did not use it enough.\n\nDeborah", "2025-09-26 12:44", m)

    # Requests of colleagues for her sign-off.
    w.update("messages", "id = 988 and subject = 'Approval Needed for Project X'", flagStatus="complete")
    david_old, david_old_reply = signoff(
        w, "david.washington@cultivacore.com", "Sign-off needed: Q3 user research panel budget",
        "Hi Deborah,\n\nthe research panel for Q3 is budgeted at USD 6,200 on the Product line. Could you review the attached breakdown "
        "and sign it off, so that I can release the first instalment?\n\nThanks,\nDavid", "2025-07-08 09:31",
        "Hi David,\n\nreviewed, the breakdown is right. Signed off from my side.\n\nDeborah", "2025-07-09 08:12")
    signoff(w, "lisa.lewis@cultivacore.com", "For your sign-off: release notes for the August update",
            "Hi Deborah,\n\nthe release notes for the August update are in the drive, eleven items. Could you read them and give your "
            "sign-off before they go to Marketing on Thursday?\n\nLisa", "2025-07-29 10:47",
            "Hi Lisa,\n\nread them. Item 7 should say 'export' and not 'download'; with that change they can go out.\n\nDeborah", "2025-07-29 16:20")
    signoff(w, "george.nelson@cultivacore.com", "Product tooling forecast 2026 - your sign-off",
            "Deborah,\n\nfor the 2026 plan I have the Product tooling line at USD 96,000, 4% above this year. Please review the forecast "
            "and let me have your sign-off or your corrections by Friday.\n\nGeorge", "2025-08-20 07:58",
            "George,\n\nthe forecast is fine with me. The only open item is the analytics workspace, which we renew in the autumn; the "
            "amount in the plan is a fair estimate.\n\nDeborah", "2025-08-22 09:35")
    signoff(w, "david.washington@cultivacore.com", "Sign-off needed: usability lab invoice",
            "Hi Deborah,\n\nthe usability lab sent their invoice for the August sessions, USD 3,450 for six sessions. Does that match what "
            "you ordered? I need your sign-off to pay it.\n\nThanks,\nDavid", "2025-09-03 11:14",
            "Hi David,\n\nyes, six sessions, the amount is right. Please pay it.\n\nDeborah", "2025-09-03 14:02")
    signoff(w, "richard.bennett@cultivacore.com", "Pricing page wording: sign-off before Friday?",
            "Hi Deborah,\n\nI rewrote the plan comparison on the pricing page after the tier change. Could you look through it and sign off "
            "before Friday? The draft is linked in the ticket.\n\nRichard", "2025-09-18 13:22",
            "Hi Richard,\n\nlooks good. Please take out the footnote on seat minimums, it no longer applies. Otherwise approved.\n\nDeborah",
            "2025-09-19 09:50")
    signoff(w, "william.fernandez@cultivacore.com", "Sign-off needed: Q4 travel reforecast for Product",
            "Hello Deborah,\n\nwe have reforecast travel for Q4. Product comes down from USD 14,000 to USD 9,500 after the two cancelled "
            "conferences. Please confirm that this is right, I need the sign-off of every budget owner.\n\nWilliam", "2025-09-30 15:05",
            "Hello William,\n\nconfirmed, USD 9,500 is enough for Q4.\n\nDeborah", "2025-10-01 08:33")
    signoff(w, "emily.bailey@cultivacore.com", "Onboarding survey plan for sign-off",
            "Hi Deborah,\n\nhere is the plan for the onboarding survey: 12 questions, sent on day 7, sample of 400 new accounts. "
            "Can I have your sign-off so that we can start on the 20th?\n\nEmily", "2025-10-08 09:16",
            "Hi Emily,\n\ngood plan. Twelve questions are too many for day 7 - please cut it to eight, then you can start.\n\nDeborah",
            "2025-10-09 10:28")
    signoff(w, "oliver.baker@cultivacore.com", "Sign-off on the beta invite list",
            "Hi Deborah,\n\nthe invite list for the beta is ready, 60 accounts across the three segments. Could you review it and sign off "
            "this week?\n\nOliver", "2025-10-13 16:40")

    # ---- 2. What the request needs ---------------------------------------------------------------
    quotes = outside(w, "Takeshi Cooper", TAKESHI, "Renewal quotes for 2026",
                     "Hi Deborah,\n\nas promised, our two quotes for your analytics workspace, 25 seats each:\n\n"
                     "Quote DAF-Q-2291: 12 months from 1 January 2026, USD 18,400\n"
                     "Quote DAF-Q-2292: 24 months from 1 January 2026, USD 33,100\n\n"
                     "Both are valid until 31 October. Could you let me know by 17 October which one you would like? I will then send the order form.\n\n"
                     "One more thing: we changed our phone system last week and the old numbers are gone. My office line is now (312) 555-0187.\n\n"
                     "Best regards,\nTakeshi Cooper\nOperations Manager, Data Analytics Firm", "2025-10-09 14:26")
    david_request = w.mail.add_mail(
        "Sign-off needed: analytics workspace renewal 2026",
        "Hi Deborah,\n\nprocurement passed me the two quotes that Takeshi Cooper of Data Analytics Firm sent you for the analytics workspace. "
        "The 24-month quote does not work for us: we cannot commit 2027 money before the board has approved the plan. "
        "The 12-month quote at USD 18,400 fits the Product tooling line for 2026.\n\n"
        "As the budget owner you have to sign it off before I can raise the purchase order. Could you review and confirm?\n\nThanks,\nDavid",
        "david.washington@cultivacore.com", ME, sent="2025-10-13 10:12", read=True)
    return {"david_request": david_request, "quotes": quotes, "card": card, "t1": t1, "t2": t2,
            "r1": r1, "r2": r2, "r3": r3, "david_old": david_old, "david_old_reply": david_old_reply}
