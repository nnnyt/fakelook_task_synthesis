"""The world of t021: the mails Deborah and her colleagues passed on since August, her to-do lists since March, and William Davis's question about more seats."""
import json
from datetime import datetime

D = "@cultivacore.com"
ETHAN = "ethan.coleman" + D


def apply(w):
    me = w.me["email"]

    def forward(original, comment, to, sent, sender=me):
        """A forward as forward_email stores it: 'Fwd: <subject>', the note, then the quoted original."""
        o = w.one("select * from messages where id = ?", original)
        t = datetime.strptime(o["sentDateTime"][:16], "%Y-%m-%dT%H:%M")
        when = f"{t:%a, %b} {t.day}, {t.year}, {t.hour % 12 or 12}:{t:%M} {'AM' if t.hour < 12 else 'PM'}"
        names = ", ".join(r["emailAddress"].get("name") or r["emailAddress"]["address"] for r in json.loads(o["toRecipients"]))
        body = (f"{comment}\n    <br/><br/>\n    <hr/>\n    <div>\n"
                f"      <strong>From:</strong> {o['sender_name']}<br/>\n"
                f"      <strong>Sent:</strong> {when}<br/>\n"
                f"      <strong>To:</strong> {names}<br/>\n"
                f"      <strong>Subject:</strong> {o['subject']}<br/>\n"
                f"    </div>\n    <br/>\n    {o['body_content']}\n  ")
        return w.mail.add_mail("Fwd: " + o["subject"], body, sender, to, sent=sent, reply_to=original,
                               read=True, body_contentType="html")

    def base_mail(subject, sender_name, day):
        """A mail of a colleague that is in Deborah's Inbox already."""
        return w.one("select m.id from messages m join email_folders f on f.emailId = m.id join users u on u.id = f.userId "
                     "where u.email = ? and m.subject = ? and m.sender_name = ? and m.receivedDateTime like ? "
                     "order by m.id limit 1", me, subject, sender_name, day + "%")["id"]

    # ---- 1. The history ---------------------------------------------------------------------
    # 1a. Mails that people outside the company wrote to Deborah, and to whom she passed them on.
    outside = [
        ("Export to our BI tool: field mapping", "emily.anderson@zoom.us", "2025-08-26 14:12",
         "Hi Deborah,\n\nwe have started to load the weekly export into our BI tool. Two of the fields are not clear to us: "
         "is 'active_users' counted per calendar week or per rolling seven days, and does 'region' follow the billing address "
         "or the place of use? A short description of the fields would help our analysts a lot.\n\n"
         "Kind regards,\nEmily Anderson\nClient Success Manager, Retail Solutions Inc",
         "Oliver, this is about the export you own. Can you answer her directly?",
         ["oliver.baker" + D, ETHAN], "2025-08-27 08:40"),
        ("SSO for the pilot users", "christopher.martinez@zoom.us", "2025-09-09 16:05",
         "Hello Deborah,\n\nour IT department asks which identity providers the Admin Portal supports for single sign-on, "
         "and whether we can map our own groups to your roles. We would like to switch the pilot users over before we add "
         "the second department.\n\nBest regards,\nChristopher Martinez\nProject Manager, Enterprise Software Co",
         "Mark, could you tell me what we can promise here? I will answer him once I know.",
         ["mark.peterson" + D, ETHAN], "2025-09-10 09:15"),
        ("Your hosting plan: renewal terms for 2026", "sarah.smith@salesforce.com", "2025-09-23 11:30",
         "Dear Deborah,\n\nyour hosting plan for the analytics sandbox runs out at the end of December. I attach nothing yet, "
         "but I can say that the price per node stays the same if you renew for 24 months, and rises by 6% for 12 months. "
         "Who is the right person on your side to go through the terms with?\n\n"
         "Best,\nSarah Smith\nAccount Manager, Cloud Services Inc",
         "William, this belongs with you rather than with me. The sandbox is ours, the contract is yours.",
         ["william.fernandez" + D, ETHAN], "2025-09-24 10:05"),
        ("Joint case study: draft outline", "jennifer.thomas516@dropbox.com", "2025-10-02 15:48",
         "Hi Deborah,\n\nas promised, here is our outline for the joint case study: the starting point in our clinics, the "
         "rollout in three months, and the numbers after half a year. We would like two quotes from your side, one on the "
         "product and one on the cooperation. Does the outline work for you?\n\n"
         "Warm regards,\nJennifer Thomas\nMarketing Manager, Healthcare Solutions",
         "Caleb, Lisa: the outline for the case study. Caleb, the quotes are yours; Lisa, please check the product facts.",
         ["caleb.cooper" + D, "lisa.lewis" + D, ETHAN], "2025-10-03 09:20"),
        ("Access for our analysts to the reporting workspace", "david.davis@apple.com", "2025-10-08 13:02",
         "Hello Deborah,\n\nthree of our analysts will work on your campaign reports from next month. Can they get read access "
         "to the reporting workspace, and is that covered by our current agreement or does it need an addendum?\n\n"
         "Thanks,\nDavid Davis\nOperations Manager, Digital Marketing Agency",
         "Mary, can you check what their agreement covers? I can arrange the access once that is clear.",
         ["mary.williams" + D, ETHAN], "2025-10-09 08:55"),
    ]
    conv_outside = None
    for subject, sender, sent, body, comment, to, passed in outside:
        original = w.mail.add_mail(subject, body, sender, [me], sent=sent, read=True)
        forward(original, comment, to, passed)
        conv_outside = w.one("select conversationId from messages where id = ?", original)["conversationId"]

    # 1b. Mails of colleagues that she passed on in the same weeks.
    inside = [
        ("Approval Needed for Project X", "Lucas Ward", "2025-09-08",
         "Richard, your view on this before I answer? You know the dependencies better than I do.",
         ["richard.bennett" + D], "2025-09-09 08:30"),
        ("Negative Trend in Retention Metrics", "Thomas Mitchell", "2025-10-02",
         "Luke, does this match what you hear from your accounts?",
         ["luke.thompson" + D], "2025-10-02 11:05"),
        ("Draft Review for Upcoming Proposal", "Nancy Ali", "2025-10-02",
         "Mary, Emily: Nancy's draft is ready for comments. Could you both have a look this week?",
         ["mary.williams" + D, "emily.bailey" + D], "2025-10-03 14:10"),
        ("Reminder: Upcoming Deadline for Feature Release", "Mary Ford", "2025-10-02",
         "Oliver, for your planning: QA has not signed off yet.",
         ["oliver.baker" + D], "2025-10-06 09:45"),
        ("quick scope check on NOTI-18", "Amelia Brown", "2025-10-13",
         "Gabriel, please set up the call Amelia asks for and join it. You wrote the ticket.",
         ["gabriel.lopez" + D], "2025-10-13 14:30"),
    ]
    conv_inside = None
    for subject, sender_name, day, comment, to, passed in inside:
        original = base_mail(subject, sender_name, day)
        forward(original, comment, to, passed)
        conv_inside = conv_inside or w.one("select conversationId from messages where id = ?", original)["conversationId"]

    # 1c. What colleagues of other teams passed on to her: mails from outside, and mails of colleagues.
    received = [
        ("Feature request: approval steps in the portal", "john.garcia@accounting.com", "mary.williams" + D, "2025-09-03 15:20",
         "Hi Mary,\n\nour compliance team asks whether the Admin Portal can require a second approval before a user gets an "
         "admin role. Today anyone with the role can hand it on. Is something like this planned?\n\n"
         "Regards,\nJohn Garcia\nAccount Manager, Acme Corp",
         "Deborah, a request from Acme. Is this on your roadmap?",
         [me, ETHAN], "2025-09-04 09:10"),
        ("Connector for your export API: change in version 3", "jessica.lopez@gmail.com", "mark.peterson" + D, "2025-09-17 17:40",
         "Hello Mark,\n\nwe maintain the connector that several of your customers use to read the export API. Version 3 of your "
         "API drops the field 'account_ref', which our connector needs. Can the field stay, or is there a replacement?\n\n"
         "Best,\nJessica Lopez\nAccount Manager, Data Analytics Firm",
         "Deborah, this is a product decision, not an engineering one. What do you want to do with the field?",
         [me, ETHAN], "2025-09-18 08:25"),
        ("Licence true-up for the analytics add-on", "james.thomas@hubspot.com", "william.fernandez" + D, "2025-10-06 16:15",
         "Dear William,\n\nour yearly count shows 310 active users of the analytics add-on against 250 licences. Before I send "
         "the true-up invoice I would like to confirm the number with you. Does 310 match what you see?\n\n"
         "Kind regards,\nJames Thomas\nAccount Executive, Tech Innovations LLC",
         "Deborah, Lucas: can one of you confirm the user count from the product side?",
         [me, "lucas.wilson" + D, ETHAN], "2025-10-07 10:30"),
        ("Rollback plan for the scheduler release", "karen.robinson" + D, "cameron.wang" + D, "2025-09-15 13:55",
         "Hi Cameron,\n\nthe rollback plan for the scheduler release is in the release folder. The one open point is the data "
         "migration: once it has run we cannot go back without a restore. I suggest we run it a day after the release.\n\n"
         "Karen",
         "Deborah, for your information before the go/no-go.",
         [me], "2025-09-16 09:00"),
        ("Launch webinar: speaker slots", "lisa.white" + D, "caleb.cooper" + D, "2025-10-07 14:35",
         "Hi Caleb,\n\nfor the launch webinar we have three speaker slots of fifteen minutes. I have Joseph for the opening. "
         "Could Product take the other two, one for the demo and one for the roadmap?\n\nThanks,\nLisa",
         "Deborah, Richard: who of you takes which slot?",
         [me, "richard.bennett" + D], "2025-10-08 11:15"),
    ]
    for subject, sender, colleague, sent, body, comment, to, passed in received:
        original = w.mail.add_mail(subject, body, sender, [colleague], sent=sent)
        forward(original, comment, to, passed, sender=colleague)

    # 1d. Her to-do lists.
    w.todo.add_list("Tasks", default=True, created="2025-03-03 08:00")
    someday = w.todo.add_list("Someday", created="2025-03-03 08:05")
    backlog = w.todo.add_list("Backlog", created="2025-04-14 09:30")

    # (title, created, due, completed, important, body)
    working = [
        ("Review H1 churn analysis",                       "2025-06-02 09:10", "2025-06-06 17:00", "2025-06-05 15:40", False, None),
        ("WF Mary: signed NDA for the Brightwater pilot",   "2025-06-11 13:25", "2025-06-18 12:00", "2025-06-17 09:05", False, None),
        ("Send roadmap summary to Lucas",                   "2025-06-24 08:45", "2025-06-27 15:00", "2025-06-27 11:20", True,  None),
        ("WF Cameron: Q2 pipeline numbers by segment",      "2025-07-01 10:05", "2025-07-08 17:00", "2025-07-08 08:30", False, "For the mid-year roadmap review."),
        ("Book travel for the customer summit",             "2025-07-09 16:30", "2025-07-15 18:00", "2025-07-14 10:15", False, None),
        ("Prepare slides for Cameron's QBR",                "2025-07-21 09:00", "2025-07-29 12:00", "2025-07-28 17:45", True,  None),
        ("WF David: updated SSO cost estimate",             "2025-07-30 11:40", "2025-08-05 15:00", "2025-08-06 09:10", True,  None),
        ("Submit Q3 OKR draft",                             "2025-08-04 08:20", "2025-08-08 17:00", "2025-08-08 13:00", True,  None),
        ("Call Mary about the renewal deck",                "2025-08-12 14:15", "2025-08-14 15:00", "2025-08-14 15:30", False, None),
        ("WF Emily: usability test recordings",             "2025-08-19 10:50", "2025-08-26 18:00", "2025-08-25 16:20", False, "Five sessions; the last one is on the 22nd."),
        ("Renew design tool licence",                       "2025-08-27 09:35", "2025-09-01 12:00", "2025-08-29 10:00", False, None),
        ("Write release notes for Admin Portal 2.4",        "2025-09-02 08:55", "2025-09-05 17:00", "2025-09-05 16:10", False, None),
        ("Expense report for September",                    "2025-09-15 09:00", "2025-09-19 18:00", "2025-09-18 11:30", False, None),
        ("WF Mary: answer on the data residency question",  "2025-09-17 13:10", "2025-09-24 12:00", "2025-09-23 14:50", False, None),
        ("Prepare questions for the user interviews",       "2025-09-22 10:25", "2025-09-26 15:00", "2025-09-26 09:00", False, None),
        ("Draft launch FAQ with Caleb",                     "2025-09-29 11:15", "2025-10-03 17:00", "2025-10-02 17:20", False, None),
        ("WF Caleb: revised campaign timeline",             "2025-10-01 09:30", "2025-10-07 18:00", "2025-10-07 10:05", False, None),
        ("Review notification service spec",                "2025-10-02 14:40", "2025-10-09 12:00", "2025-10-09 11:00", True,  None),
        ("Send interview summary to Richard",               "2025-10-06 08:30", "2025-10-10 17:00", "2025-10-10 15:15", False, None),
        ("Finalise agenda for the roadmap planning",        "2025-10-07 16:05", "2025-10-17 15:00", None,               True,  None),
        ("WF David: headcount plan for 2026",               "2025-10-08 10:20", "2025-10-16 17:00", None,               False, "He needs sign-off from George first."),
        ("Approve vendor invoice for the survey tool",      "2025-10-09 09:45", "2025-10-15 12:00", None,               False, None),
        ("WF Emily: updated competitor matrix",             "2025-10-09 15:30", "2025-10-20 18:00", None,               False, None),
        ("Prepare demo script for Luke's customer visit",   "2025-10-10 11:00", "2025-10-28 15:00", None,               False, None),
        ("Feedback form for the feature showcase",          "2025-10-10 16:20", "2025-11-05 17:00", None,               False, None),
    ]
    for title, created, due, completed, important, body in working:
        w.todo.add_task(title, list="Tasks", created=created, due=due, completed=completed, important=important, body=body)

    # (title, created, completed, important, body)
    open_ended = [
        ("Read up on usage-based pricing models",              "2025-03-10 09:20", None,               False, None),
        ("Try the new roadmap template",                       "2025-03-27 14:05", "2025-05-12 10:30", False, None),
        ("Look into a customer advisory board",                "2025-04-08 11:45", None,               True,  "Came up twice in renewal calls. Who would own it?"),
        ("WF Richard: intro to the new analytics vendor",      "2025-04-22 15:25", "2025-06-30 11:00", False, None),
        ("Tidy up the shared drive for the portal team",       "2025-04-29 16:10", "2025-07-03 09:15", False, None),
        ("Ask Lucas about a product offsite",                  "2025-05-15 08:50", None,               False, None),
        ("Compare survey tools",                               "2025-06-03 13:30", "2025-08-20 14:00", False, "Current contract runs until next spring."),
        ("WF Gabriel: his notes from the pricing workshop",    "2025-06-19 10:00", "2025-07-10 16:35", False, None),
        ("Shadow a support shift",                             "2025-07-07 15:25", None,               False, None),
        ("WF Cameron: feedback on the partner programme draft", "2025-07-24 09:15", None,              True,  "He wants to read it with Elizabeth first."),
        ("Write up lessons from the 2.4 launch",               "2025-08-11 09:40", None,               True,  None),
        ("WF Emily: photos from the customer summit",          "2025-08-28 12:15", "2025-09-30 16:45", False, None),
        ("WF Mary: names of reference customers for the case study", "2025-09-11 17:00", None,         False, None),
        ("Sit in on a few sales discovery calls",              "2025-09-25 10:35", None,               False, "Mary offered to bring me along."),
        ("WF Lucas: decision on the planning offsite budget",  "2025-10-02 13:20", None,               False, None),
        ("Think about a public changelog",                     "2025-10-06 14:50", None,               False, None),
    ]
    for title, created, completed, important, body in open_ended:
        w.todo.add_task(title, list="Someday", created=created, completed=completed, important=important, body=body)

    # The project list of the Admin Portal: feature items with their delivery dates.
    portal = [
        ("Admin Portal: bulk user import",        "2025-04-14 09:40", "2025-09-30 17:00", "2025-09-29 12:00"),
        ("Admin Portal: SCIM provisioning",       "2025-04-14 09:42", "2025-08-15 12:00", "2025-08-15 10:20"),
        ("Admin Portal: role templates",          "2025-05-20 11:05", "2025-10-31 17:00", None),
        ("Admin Portal: usage dashboard filters", "2025-08-05 10:10", "2025-11-14 15:00", None),
        ("Admin Portal: dark mode",               "2025-09-16 15:30", "2025-12-05 18:00", None),
    ]
    for title, created, due, completed in portal:
        w.todo.add_task(title, list="Backlog", created=created, due=due, completed=completed)

    # ---- 2. What the request needs: William Davis's two mails ------------------------------
    w.mail.add_mail(
        "Thank you for the workshop",
        "Hi Deborah,\n\nthank you and your colleagues for the reporting workshop on Thursday. The claims team found it very "
        "useful, and the pilot users have started to build their own reports. Nothing needed from your side.\n\n"
        "Best regards,\nWilliam Davis\nProject Manager, Financial Services Group",
        "william.davis@accounting.com", [me], sent="2025-10-06 10:20", read=True)
    request = w.mail.add_mail(
        "Our pilot: 40 more seats",
        "Hi Deborah,\n\nthe pilot is going well in the claims team, and now our underwriting team would like to join. That "
        "would be 40 more seats on top of the 25 we have. Could you let me know what that would cost us, and whether the "
        "pilot terms would still apply to the new seats?\n\n"
        "Best regards,\nWilliam Davis\nProject Manager, Financial Services Group",
        "william.davis@accounting.com", [me], sent="2025-10-13 09:35")
    return {"request": request, "someday": someday, "backlog": backlog,
            "conv_outside": conv_outside, "conv_inside": conv_inside}
