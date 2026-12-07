"""World of t003: Deborah answers outside people in HR's hiring business (candidates, a recruiter)
and in Product's own business (research vendors); a candidate asks to move her interview."""
import json

ME = "deborah.hamilton@cultivacore.com"
OLIVIA = "olivia.anderson@cultivacore.com"      # HR Manager
MARK = "mark.alexander@cultivacore.com"         # VP of HR
CALEB = "caleb.murphy@cultivacore.com"          # HR Specialist
EMILY = "emily.bailey@cultivacore.com"          # Senior Product Manager

# Outside people who are not in the base data: (name, address)
MARCUS = ("Marcus Feldman", "marcus.feldman@proton.me")
DANA = ("Dana Whitfield", "dana.whitfield@northbridgetalent.com")
INES = ("Ines Carvalho", "ines.carvalho@gmail.com")
TARA = ("Tara Okafor", "tara.okafor@outlook.com")
# Outside people of the base data (users of type EXTERNAL)
LOPEZ = ("Jessica Lopez", "jessica.lopez@gmail.com")            # Data Analytics Firm
MILLER = ("Michael Miller", "michael.miller@adobe.com")         # Cloud Services Inc
DAVIS = ("Sarah Davis", "sarah.davis@consulting.com")           # Creative Design Studio


def _named(*people):
    return json.dumps([{"emailAddress": {"name": n, "address": a}} for n, a in people])


def apply(w):
    def inbound(person, subject, body, sent, to=ME, cc=()):
        """A mail of an outside person."""
        return w.mail.add_mail(subject, body, person[1], to, sent=sent, cc=cc, read=True,
                               sender_name=person[0], from_name=person[0])

    def answer(original, person, body, sent, sender=ME, cc=(), bcc=()):
        """A reply to a mail of an outside person."""
        subject = "Re: " + w.one("select subject from messages where id = ?", original)["subject"]
        return w.mail.add_mail(subject, body, sender, person[1], sent=sent, cc=cc, bcc=bcc, reply_to=original,
                               read=True, toRecipients=_named(person))

    def thread(sender, subject, question, sent, reply, replied):
        """A colleague's mail to Deborah and her reply."""
        first = w.mail.add_mail(subject, question, sender, ME, sent=sent, read=True)
        return w.mail.add_mail("Re: " + subject, reply, ME, sender, sent=replied, reply_to=first)

    ids = {}

    # ---- 1. The history ----------------------------------------------------------------------
    # 1a. The base data: Deborah's answers to the candidates who chose an interview time. They are
    # replies in fact; they get the subject of a reply and the third recipient.
    caleb = w.one("select id, displayName from users where email = ?", CALEB)
    caleb_inbox = w.one("select id from folders where userId = ? and displayName = 'Inbox'", caleb["id"])["id"]
    keeper = _named((caleb["displayName"], CALEB))
    for n, reply in enumerate((2373, 2358, 2370, 2397, 2376, 2328, 2403)):
        conv = w.one("select conversationId from messages where id = ? and sender_address = ?", reply, ME)["conversationId"]
        asked = w.one("select subject from messages where conversationId = ? and sender_address like '%@external.com'", conv)
        w.update("messages", "id = ?", (reply,), subject="Re: " + asked["subject"], bccRecipients=keeper)
        w.insert("email_folders", userId=caleb["id"], emailId=reply, folderId=caleb_inbox, isRead=1)
        ids[f"base{n}"] = reply
    # Three of her first mails to a candidate are stamped later than the candidate's answer: put them before it.
    for first, when in ((2401, "2025-08-18T15:00:00Z"), (2395, "2025-04-21T11:15:00Z"), (2374, "2025-07-29T11:00:00Z")):
        w.update("messages", "id = ?", (first,), sentDateTime=when, receivedDateTime=when, createdDateTime=when)

    # 1b. Later hiring mail of outside people, answered by Deborah.
    m = inbound(MARCUS, "Interview on Friday: arrival and parking",
                "Dear Ms Hamilton,\n\nI am looking forward to Friday. Two practical questions: is there visitor parking at the office, "
                "and whom should I ask for at the front desk?\n\nKind regards,\nMarcus Feldman", "2025-09-17 08:40")
    ids["marcus"] = answer(m, MARCUS,
                "Hi Marcus,\n\nThere are four visitor bays to the left of the main entrance; if they are taken, the car park on Dale Street "
                "is two minutes away. Ask for me at the front desk and I will come down.\n\nSee you on Friday,\nDeborah",
                "2025-09-17 12:10", bcc=[CALEB])
    m = inbound(DANA, "Interview slots for the two Product Analyst finalists",
                "Hi Deborah,\n\nBoth finalists are available in the week of 6 October. Could you give me two slots of an hour each? "
                "One of them cannot do mornings.\n\nThanks,\nDana Whitfield\nNorthbridge Talent", "2025-09-30 15:20")
    ids["dana"] = answer(m, DANA,
                "Hi Dana,\n\nTuesday 7 October at 15:00 and Thursday 9 October at 13:30 work for the panel. Please give the Tuesday slot "
                "to the one who cannot do mornings, so that the other keeps a choice.\n\nBest,\nDeborah", "2025-10-01 09:05", bcc=[CALEB])
    m = inbound(INES, "Interview feedback: when to expect a decision",
                "Dear Deborah,\n\nThank you again for the conversation last week. Could you tell me roughly when I can expect to hear back? "
                "I have another process running and would like to plan.\n\nBest regards,\nInes Carvalho", "2025-10-06 10:15")
    ids["ines"] = answer(m, INES,
                "Dear Ines,\n\nThank you for asking. The panel meets on Friday, and you will hear from us at the start of the week after, "
                "whatever the outcome.\n\nBest regards,\nDeborah", "2025-10-07 16:30", bcc=[CALEB])

    # 1c. The same business, answered by members of the HR team, with Deborah among the recipients.
    m = inbound(MARCUS, "Interview travel expenses",
                "Dear Ms Anderson,\n\nMay I send you the train tickets for last Friday, and is there a form for it?\n\nKind regards,\nMarcus Feldman",
                "2025-09-22 09:30", to=OLIVIA, cc=[ME])
    ids["olivia_reply"] = answer(m, MARCUS,
                "Dear Marcus,\n\nYes, please send the tickets to me as a PDF; there is no form. We refund within two weeks.\n\nBest regards,\nOlivia Anderson",
                "2025-09-22 14:45", sender=OLIVIA, cc=[ME], bcc=[CALEB])
    m = inbound(DANA, "Interview debrief call for the Product Analyst search",
                "Hi Mark,\n\nCould we have twenty minutes this week to go through the panel's notes on both finalists? "
                "Deborah is welcome to join.\n\nThanks,\nDana", "2025-10-08 11:00", to=MARK, cc=[ME])
    ids["mark_reply"] = answer(m, DANA,
                "Hi Dana,\n\nFriday at 9:30 suits me. I will call you; Deborah joins if her morning allows.\n\nRegards,\nMark Alexander",
                "2025-10-09 08:50", sender=MARK, cc=[ME], bcc=[CALEB])

    # 1d. Hiring mail of colleagues, answered by Deborah.
    ids["to_mark"] = thread(MARK, "Debrief notes from the Software Engineer interviews",
                "Deborah, could you send me your notes from the two interviews of this week before Friday? A few lines each are enough.",
                "2025-08-13 10:20",
                "Mark, both are in the shared scorecard now. Short version: the first is strong on system design, the second needs a second look on testing.",
                "2025-08-14 09:15")
    ids["to_olivia"] = thread(OLIVIA, "Panel for the Product Analyst interviews",
                "Hi Deborah, who from Product should sit on the panel besides you? I need two names by Wednesday.",
                "2025-09-29 11:05",
                "Hi Olivia, Emily Bailey and Lisa Lewis. Emily has done the case exercise before, so she can lead that part.",
                "2025-09-29 13:40")
    ids["to_emily"] = thread(EMILY, "Question bank for the analyst interviews",
                "Deborah, I drafted eight questions for the case part. Do you want all of them, or shall I cut to five?",
                "2025-10-02 14:30",
                "Five is plenty for forty minutes. Keep the funnel one and the pricing one; drop the two estimation questions.",
                "2025-10-02 16:05")

    # 1e. Product's own mail with outside people (user research), answered by Deborah.
    m = inbound(DAVIS, "Discussion guide for the admin portal interviews",
                "Hi Deborah,\n\nAttached in my last mail was the draft guide for the eight customer interviews. Could you confirm the three "
                "topics you want us to spend most time on?\n\nBest,\nSarah Davis\nCreative Design Studio", "2025-08-20 13:10")
    ids["davis"] = answer(m, DAVIS,
                "Hi Sarah,\n\nRole setup, bulk user import and the audit log, in that order. Please keep pricing out of it.\n\nThanks,\nDeborah",
                "2025-08-21 10:25")
    m = inbound(LOPEZ, "Customer interview panel: revised quote",
                "Hello Deborah,\n\nFor twelve participants instead of eight the recruitment fee comes to 3,900. Shall I go ahead on that basis?\n\n"
                "Regards,\nJessica Lopez\nData Analytics Firm", "2025-09-24 16:45")
    ids["lopez"] = answer(m, LOPEZ,
                "Hello Jessica,\n\nYes, please go ahead with twelve. We need at least four of them to be admins of accounts with more than fifty seats.\n\n"
                "Best,\nDeborah", "2025-09-25 09:30")
    m = inbound(MILLER, "User interview recordings: storage quota",
                "Hi Deborah,\n\nThe recordings of the September interviews have filled your project space to 90 percent. Do you want me to extend it, "
                "or archive the raw video?\n\nMichael Miller\nCloud Services Inc", "2025-10-07 08:55")
    ids["miller"] = answer(m, MILLER,
                "Hi Michael,\n\nPlease archive the raw video and keep the transcripts and the highlight clips online. No extension needed.\n\nThanks,\nDeborah",
                "2025-10-08 11:40")

    # ---- 2. What the request needs -----------------------------------------------------------
    # Deborah's calendar decides the day: on Tuesday 21 October she has a meeting from 14:30 (base data).
    w.one("select id from calendar_events where id = 637 and startDateTime = '2025-10-21T14:30:00Z'")
    ids["candidate"] = w.mail.add_mail(
        "Interview on 16 October: could we move it?",
        "Dear Deborah,\n\nI am due to come in for the Product Analyst interview this Thursday, 16 October, at 14:00. I am sorry to say "
        "that I have to be out of town that day. Could we move it to next week? I can do Tuesday 21 October or Wednesday 22 October, "
        "at 14:00 on either day.\n\nApologies for the trouble, and thank you.\n\nBest regards,\nTara Okafor",
        TARA[1], ME, sent="2025-10-13 09:20", read=True, sender_name=TARA[0], from_name=TARA[0])
    ids["request"] = w.mail.add_mail(
        "Tara Okafor's interview",
        "Hi Deborah,\n\nTara Okafor wrote to you this morning about moving Thursday's interview; she rang me as well. I am at the benefits "
        "fair until Friday and will not get to it. Could you answer her?\n\nEmily and I can do both of the days she offers, so take the one "
        "on which you are free at 14:00 for the hour. Same room as planned, Meeting Room Beta. I will send her the new calendar invitation "
        "myself when I am back.\n\nThanks,\nOlivia",
        OLIVIA, ME, sent="2025-10-13 15:40", read=True)
    return ids
