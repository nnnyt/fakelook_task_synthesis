"""The world of t044: Deborah's month folders for outside correspondence, her forwards to Customer Service and to
other teams since July, the requests of colleagues she handed over, and three open matters of Global Solutions Inc."""
import json
from datetime import datetime

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
JACOB = "jacob.levy" + D            # Customer Service, Support Specialist
STEPH = "s.wilson" + D              # Customer Service, Support Engineer
KELLY = "matthew.kelly" + D         # Customer Service, VP
STEPH_SALES = "stephanie.wilson" + D  # Sales, Senior Account Executive (the other Stephanie Wilson)


def apply(w):
    def outside(name, address, subject, body, sent, folder=None, to=ME, reply_to=None, read=True):
        """A mail of a person outside the company; Deborah's copy is in `folder`, or in the Inbox."""
        return w.mail.add_mail(subject, body, address, to, sent=sent, folder=folder, reply_to=reply_to, read=read,
                               sender_name=name, from_name=name)

    def answer(to, subject, body, sent, reply_to):
        """Deborah's answer; it stays in her Sent Items."""
        return w.mail.add_mail(subject, body, ME, to, sent=sent, reply_to=reply_to)

    def forward(original, note, to, sent, sender=ME):
        """A forward as forward_email stores it: 'Fwd: <subject>', the note, then the quoted original."""
        o = w.one("select * from messages where id = ?", original)
        t = datetime.strptime(o["sentDateTime"][:16], "%Y-%m-%dT%H:%M")
        when = f"{t:%a, %b} {t.day}, {t.year}, {t.hour % 12 or 12}:{t:%M} {'AM' if t.hour < 12 else 'PM'}"
        names = ", ".join(r["emailAddress"].get("name") or r["emailAddress"]["address"] for r in json.loads(o["toRecipients"]))
        body = (f"{note}\n    <br/><br/>\n    <hr/>\n    <div>\n"
                f"      <strong>From:</strong> {o['sender_name']}<br/>\n"
                f"      <strong>Sent:</strong> {when}<br/>\n"
                f"      <strong>To:</strong> {names}<br/>\n"
                f"      <strong>Subject:</strong> {o['subject']}<br/>\n"
                f"    </div>\n    <br/>\n    {o['body_content']}\n  ")
        return w.mail.add_mail("Fwd: " + o["subject"], body, sender, to, sent=sent, reply_to=original,
                               read=True, body_contentType="html")

    # ---- 1. The history ----------------------------------------------------------------------------
    # 1a. Her Archive holds only requests of colleagues that she handed over: the Looker reports of colleagues
    # that the base data keeps there are mails she read, and they are in the Inbox like all the others.
    w.update("email_folders", "userId = 24 and folderId = 175", folderId=169)
    w.run("update messages set parentFolderId = 169 where parentFolderId = 175")

    # 1b. Her folders for the outside correspondence she has dealt with, one for each month it arrived in.
    months = {m: w.mail.add_folder(m) for m in ("2025-03", "2025-04", "2025-07", "2025-08", "2025-09", "2025-10")}

    def file_base(mail, month):
        w.update("email_folders", "userId = 24 and emailId = ? and folderId = 169", (mail,), folderId=months[month])
        w.update("messages", "id = ?", (mail,), parentFolderId=months[month])

    # The job candidates' mails about their interviews (base data), long dealt with.
    file_base(2372, "2025-03")
    for m in (2357, 2369, 2396):
        file_base(m, "2025-04")
    file_base(2375, "2025-07")
    for m in (2327, 2402):
        file_base(m, "2025-08")

    # Mails of customers and partners that she dealt with herself.
    m = outside("William Rodriguez", "william.rodriguez409@salesforce.com", "Kick-off notes for the reporting rollout",
                "Hi Deborah,\n\nthanks for the kick-off on Monday. My notes are below: the finance users go first in August, "
                "the regional teams follow in September. Please let me know if I missed anything.\n\n"
                "Best regards,\nWilliam Rodriguez\nClient Success Manager, Global Solutions Inc", "2025-07-09 10:14", "2025-07")
    answer("william.rodriguez409@salesforce.com", "Re: Kick-off notes for the reporting rollout",
           "Hi William,\n\nthe notes are complete, thank you. The order works for us.\n\nDeborah", "2025-07-09 15:32", m)
    outside("Jane Hernandez", "jane.hernandez@oracle.com", "Your entry in our partner directory",
            "Dear Deborah,\n\nyour product entry in our partner directory is live now. If the description should change, "
            "just send me the new text.\n\nKind regards,\nJane Hernandez\nSales Director, Business Partners Ltd",
            "2025-07-22 08:47", "2025-07")
    m = outside("Linda Chang", "linda.chang@slack.com", "Training needs of our finance users",
                "Hi Deborah,\n\nour finance users would like a short training on the report builder before they start. "
                "Could your team offer one in the first week of September?\n\nBest,\nLinda Chang\nConsultant, Global Solutions Inc",
                "2025-08-20 13:26", "2025-08")
    answer("linda.chang@slack.com", "Re: Training needs of our finance users",
           "Hi Linda,\n\nyes, we can do 4 September in the afternoon. I will send the invitation.\n\nDeborah", "2025-08-21 09:05", m)
    m = outside("George Harris", "george.harris@dropbox.com", "Case study: final text for approval",
                "Hello Deborah,\n\nbelow is the final version of the joint case study (two pages). "
                "Could you approve it by Friday?\n\nThanks,\nGeorge Harris\nPartnership Manager, Cloud Services Inc",
                "2025-09-23 11:02", "2025-09")
    answer("george.harris@dropbox.com", "Re: Case study: final text for approval",
           "Hello George,\n\napproved, thank you for the careful work.\n\nDeborah", "2025-09-24 08:40", m)
    outside("William Rodriguez", "william.rodriguez409@salesforce.com", "Regional teams are live",
            "Hi Deborah,\n\na short update: the regional teams started on the report builder this week, all 140 users "
            "have their access. Thank you for the smooth rollout.\n\nBest regards,\nWilliam Rodriguez\n"
            "Client Success Manager, Global Solutions Inc", "2025-09-12 15:21", "2025-09")
    outside("Katherine Rice", "katherine.rice@slack.com", "Thank you for the roadmap session",
            "Hi Deborah,\n\nthank you for taking us through the roadmap last week. The team found the preview of the "
            "scheduling features very useful.\n\nBest regards,\nKatherine Rice\nSales Director, Business Partners Ltd",
            "2025-10-06 14:18", "2025-10")

    # 1c. Mails of outside people that she passed on: to Customer Service with the head of the team in `to`,
    # to colleagues of other teams to them alone. The originals are dealt with and lie in their month's folder.
    o = outside("Emily Anderson", "emily.anderson@zoom.us", "Bulk user import stops at row 500",
                "Hi Deborah,\n\nwhen we import our user list, the import stops at row 500 without an error message. "
                "The file has 1,240 rows. Is there a limit we do not know about?\n\n"
                "Kind regards,\nEmily Anderson\nClient Success Manager, Retail Solutions Inc", "2025-08-11 15:40", "2025-08")
    forward(o, "Jacob, an import problem at Retail Solutions. Could you open a ticket and get back to Emily?",
            [JACOB, KELLY], "2025-08-12 08:55")
    o = outside("William Rodriguez", "william.rodriguez409@salesforce.com", "Two users locked out after the password reset",
                "Hi Deborah,\n\ntwo of our finance users cannot sign in since the password reset on Monday; they get "
                "'account disabled'. Could somebody have a look today? They need the reports for the month end.\n\n"
                "Best regards,\nWilliam Rodriguez\nClient Success Manager, Global Solutions Inc", "2025-08-27 08:12", "2025-08")
    forward(o, "Stephanie, two Global Solutions users are locked out since their password reset. Could you help them today?",
            [STEPH, KELLY], "2025-08-27 09:05")
    o = outside("Sarah Smith", "sarah.smith@salesforce.com", "Reseller pricing for 2026",
                "Dear Deborah,\n\nwe would like to resell your product to our cloud customers next year. Who on your side "
                "can talk to us about reseller pricing and margins?\n\nBest,\nSarah Smith\nAccount Manager, Cloud Services Inc",
                "2025-09-03 09:30", "2025-09")
    forward(o, "Stephanie, Cloud Services would like to resell us. This is one for you.",
            [STEPH_SALES], "2025-09-04 10:12")
    o = outside("Miguel Mitchell", "miguel.mitchell@apple.com", "Dashboards not loading since the weekend",
                "Hello Deborah,\n\nsince Saturday our project dashboards stay empty for most of the team; only two users "
                "see data. Nothing changed on our side. Can someone look into it?\n\n"
                "Regards,\nMiguel Mitchell\nProject Manager, Enterprise Software Co", "2025-09-15 07:52", "2025-09")
    forward(o, "Stephanie, Enterprise Software Co cannot see their dashboards since Saturday. Can you take a look?",
            [STEPH, KELLY], "2025-09-15 09:20")
    zoe = o = outside("Zoe Gray", "zoe.gray@apple.com", "Audit log missing entries for September",
                "Hi Deborah,\n\nour compliance officer noticed that the audit log has no entries between 18 and 20 September. "
                "We need a complete log for our quarterly review. Can the entries be restored?\n\n"
                "Best,\nZoe Gray\nAccount Manager, Healthcare Solutions", "2025-10-01 16:05", "2025-10")
    forward(o, "Jacob, Stephanie: Healthcare Solutions are missing three days of their audit log. Who of you can take this?",
            [JACOB, STEPH, KELLY], "2025-10-02 08:30")
    o = outside("Jessica Lopez", "jessica.lopez@gmail.com", "Second invoice for the same quarter",
                "Hello Deborah,\n\nwe received two invoices for Q3, numbers 2025-3318 and 2025-3342, with the same amount. "
                "I assume one of them is a mistake?\n\nRegards,\nJessica Lopez\nAccount Manager, Data Analytics Firm",
                "2025-10-07 12:44", "2025-10")
    forward(o, "William, a duplicate invoice for Data Analytics Firm, I think. Could you check and answer her?",
            ["william.fernandez" + D], "2025-10-08 09:03")

    # What colleagues passed on to her: in Customer Service the head of the team gets outside mails too,
    # in other teams nobody besides the person it is meant for; colleagues' mails go to that person only.
    o = outside("Sharon Chavez", "sharon.chavez@google.com", "Group sync with our identity provider",
                "Hi Jacob,\n\nwe would like the groups of our identity provider to be synced automatically, so that new "
                "analysts get the right access on their first day. Is that possible today?\n\n"
                "Thanks,\nSharon Chavez\nProject Manager, Data Analytics Firm", "2025-09-08 14:10", to=JACOB)
    forward(o, "Deborah, a feature question from Data Analytics Firm. Is this on the roadmap?",
            [ME, KELLY], "2025-09-09 09:41", sender=JACOB)
    o = outside("Michael Williams", "michael.williams@yahoo.com", "Pilot extension until December",
                "Hi Mary,\n\nour pilot ends on 30 September, and we would like to extend it until December before we decide. "
                "Would that be possible on the same terms?\n\nBest,\nMichael Williams\nOperations Manager, Enterprise Software Co",
                "2025-09-23 16:37", to="mary.williams" + D)
    forward(o, "Deborah, can the product side support a longer pilot for Enterprise Software Co?",
            [ME], "2025-09-24 10:15", sender="mary.williams" + D)
    o = w.mail.add_mail("Ticket export for the support review",
                        "Hi Jacob,\n\nfor the support review I need the ticket counts per product area for Q3. "
                        "Could you send them by Friday?\n\nDaniel", "daniel.hall" + D, [JACOB], sent="2025-09-25 11:20")
    forward(o, "Deborah, Daniel's question touches the product areas. Can you tell me which areas you want to see?",
            [ME], "2025-09-26 08:50", sender=JACOB)
    o = outside("Amanda Brown", "amanda.brown@marketing.com", "Longer retention of our raw data",
                "Hello Stephanie,\n\nfor our yearly reporting we need to keep the raw event data for 24 months instead of 12. "
                "Is that something you offer?\n\nKind regards,\nAmanda Brown\nProject Manager, Tech Innovations LLC",
                "2025-10-06 10:25", to=STEPH)
    forward(o, "Deborah, Tech Innovations asks for 24 months of raw data. Is that a product decision?",
            [ME, KELLY], "2025-10-07 13:02", sender=STEPH)

    # 1d. Requests of colleagues that were not hers: she passed each on to the colleague who took it over,
    # and the original is in her Archive.
    handovers = [
        ("isaac.white" + D, "Customer asks about a missed SLA in July",
         "Hi Deborah,\n\none of our customers says the response time on their ticket from 3 July was above the SLA. "
         "Can you find out what happened and whether they get a credit?\n\nIsaac", "2025-07-15 10:02",
         [JACOB], "Jacob, the ticket history is with you. Could you look into it and answer Isaac?", "2025-07-15 13:25"),
        ("lisa.white" + D, "A speaker from support for the customer webinar",
         "Hi Deborah,\n\nfor the customer webinar in September we would like somebody who can show the most common support "
         "questions and their answers. Could you do that?\n\nThanks,\nLisa", "2025-07-29 09:40",
         [STEPH], "Stephanie, this is much better coming from support than from me. Would you do the slot for Lisa?",
         "2025-07-29 11:15"),
        ("caleb.murphy" + D, "Budget for the report builder training",
         "Hi Deborah,\n\nHR would like to book the external report builder training for eight people (600 each). "
         "Can you approve the budget?\n\nCaleb", "2025-08-19 14:22",
         ["george.nelson" + D], "George, training budgets are approved by Finance. Can you take this on for Caleb?",
         "2025-08-20 08:35"),
        ("ethan.coleman" + D, "Uptime figure for an RFP",
         "Deborah,\n\na prospect's RFP asks for our measured uptime over the last twelve months. Do you have the number?\n\nEthan",
         "2025-09-02 15:48", ["grace.watson" + D], "Grace, the uptime figures are with operations. Could you give Ethan the number?",
         "2025-09-03 09:10"),
        ("amelia.hill" + D, "Escalation path for weekend incidents",
         "Hi Deborah,\n\nwho should engineering call when a customer incident comes in on a weekend? We would like a "
         "written escalation path before the next on-call rota starts.\n\nAmelia", "2025-09-30 10:05",
         [JACOB, STEPH], "Jacob, Stephanie: the escalation path is yours to write. Can you agree it with Amelia?",
         "2025-10-01 08:20"),
        ("madison.gomez" + D, "Parental leave from January",
         "Hi Deborah,\n\nI would like to take parental leave from January. Do I apply through you?\n\nThanks,\nMadison",
         "2025-10-07 16:30", ["olivia.anderson" + D], "Olivia, could you walk Madison through the application? "
         "I am happy with the dates.", "2025-10-08 10:45"),
    ]
    handed = []
    for sender, subject, body, received, taker, note, sent in handovers:
        original = w.mail.add_mail(subject, body, sender, ME, sent=received, folder="Archive")
        forward(original, note, taker, sent)
        handed.append(original)

    # ---- 2. What the request needs: three open matters of Global Solutions Inc ---------------------
    # The onboarding workshop with Linda Chang, settled in two exchanges that Deborah answered.
    l1 = outside("Linda Chang", "linda.chang@slack.com", "Onboarding workshop: agenda and room",
                 "Hi Deborah,\n\nfor the onboarding workshop on 2 October I suggest this agenda: the report builder in the "
                 "morning, sharing and permissions after lunch. We have booked our large meeting room for the day. "
                 "Does that work for you?\n\nBest,\nLinda Chang\nConsultant, Global Solutions Inc", "2025-09-26 08:15")
    answer("linda.chang@slack.com", "Re: Onboarding workshop: agenda and room",
           "Hi Linda,\n\nthe agenda works. I will bring two colleagues for the afternoon.\n\nDeborah", "2025-09-26 11:48", l1)
    l2 = outside("Linda Chang", "linda.chang@slack.com", "Re: Onboarding workshop: agenda and room",
                 "Hi Deborah,\n\nthank you again for the workshop yesterday. The slides and the list of attendees are below "
                 "for your records; nothing else is needed from your side.\n\nBest,\nLinda Chang\nConsultant, Global Solutions Inc",
                 "2025-10-03 09:05", reply_to=l1)
    answer("linda.chang@slack.com", "Re: Onboarding workshop: agenda and room",
           "Hi Linda,\n\nthank you, it was a good day for us too.\n\nDeborah", "2025-10-03 10:20", l1)
    # A customer's problem for support.
    request_out = outside("Rahul Lewis", "rahul.lewis@legal.com", "Scheduled exports failing since Friday",
                          "Hi Deborah,\n\nsince Friday our scheduled exports to the data warehouse fail every night with "
                          "'timeout while preparing file'. The manual export still works. Our month-end reports depend on "
                          "these files, so we would be grateful for a quick look.\n\n"
                          "Best regards,\nRahul Lewis\nAccount Manager, Global Solutions Inc", "2025-10-13 08:52", read=False)
    # A colleague's request that is not hers to handle.
    request_in = w.mail.add_mail(
        "Ticket summary for the Global Solutions renewal",
        "Hi Deborah,\n\nthe renewal meeting with Global Solutions is on 28 October, and they would like to see a summary "
        "of their support tickets this year: how many, how fast they were solved, what is still open. Could you put that "
        "together for me?\n\nThanks,\nMason", "mason.hamilton" + D, ME, sent="2025-10-13 11:20")
    return {"request_out": request_out, "request_in": request_in, "linda1": l1, "linda2": l2,
            "conv_cs_out": zoe, "h1": handed[0], "h2": handed[1], "h5": handed[4], "h6": handed[5]}
