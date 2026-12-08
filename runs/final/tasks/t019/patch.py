"""The world of t019: Deborah's to-do lists (things she does, things that come round, things colleagues owe her),
mails that go round to many colleagues, and Donna Ford's mail about the beta of the reporting export."""

ME = "deborah.hamilton@cultivacore.com"
GREEN = ("Green category",)


def people(w, *groups):
    """Mail addresses of colleagues: for each (department, first, count) the users of the department by id,
    `count` of them from position `first`. Deborah herself is never among them."""
    out = []
    for department, first, count in groups:
        rows = w.q("select email from users where department = ? and user_type = 'INTERNAL' and email != ? order by id",
                   department, ME)
        chosen = [r["email"] for r in rows[first:first + count]]
        if len(chosen) != count:
            raise ValueError(f"{department} has no {count} users from position {first}")
        out += chosen
    return out


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # Her to-do lists. The base data has none.
    w.todo.add_list("Tasks", created="2025-06-02 08:00", default=True)
    admin = w.todo.add_list("Admin & people", created="2025-06-02 08:05")
    t = w.todo.add_task

    # 'Tasks': what comes round.
    t("Prepare the Tuesday product review", created="2025-08-11 08:20", due="2025-10-14 09:00", important=True,
      recurrence="weekly", categories=GREEN)
    t("Clear the feedback inbox", created="2025-08-18 09:05", recurrence="weekdays", categories=GREEN)
    t("Update the roadmap board", created="2025-09-01 08:40", due="2025-10-17 16:00", recurrence="weekly", categories=GREEN,
      body="Move what shipped, check the dates of the next two releases.")
    t("Support ticket digest (from Stephanie)", created="2025-09-08 10:15", recurrence="weekly", categories=GREEN,
      body="Top ten ticket topics of the week, for the Tuesday review.")
    t("Release notes sign-off", created="2025-09-29 11:30", due="2025-10-27 12:00", recurrence="monthly", categories=GREEN)
    # 'Tasks': what colleagues owe her.
    t("Q3 churn numbers (from Lisa)", created="2025-09-22 14:10", completed="2025-10-02 09:30")
    t("Signed pilot agreement for Northfield (from Cameron)", created="2025-10-06 09:50", due="2025-10-17 17:00")
    t("Answer on the export row limit (from Mark)", created="2025-10-09 15:20", important=True)
    t("Recordings of the September interviews (from Emily)", created="2025-09-15 13:05", completed="2025-09-19 16:45")
    t("Cost estimate for the single sign-on work (from Lucas)", created="2025-10-13 10:25", due="2025-10-22 12:00",
      body="He wanted to talk to the platform team first.")
    t("Translated onboarding texts (from Caleb)", created="2025-08-27 11:00", completed="2025-09-12 10:10")
    t("Legal wording for the pilot terms (from George)", created="2025-10-01 16:30", important=True, due="2025-10-15 12:00")
    # 'Tasks': what she does herself.
    t("Call Lisa about the pricing tiers", created="2025-10-10 09:15", due="2025-10-15 11:00")
    t("Prepare slides for Richard's customer day", created="2025-10-07 13:40", due="2025-10-20 17:00", important=True)
    t("Send Gabriel the interview notes", created="2025-09-30 10:05", completed="2025-10-01 15:20")
    t("Write the decision paper on packaging", created="2025-10-08 08:55", due="2025-10-24 17:00", important=True,
      steps=("Compare the three options", "Numbers from the two reference customers", "Draft for Lucas"))
    t("Review Emily's spec for the dashboard filters", created="2025-10-13 14:35")
    t("Book a room for the design review", created="2025-10-03 09:25", completed="2025-10-03 11:00")
    t("Draft the Q4 OKRs", created="2025-09-18 08:30", due="2025-09-30 17:00", completed="2025-09-29 18:05", important=True)
    t("Read the postmortem of the September outage", created="2025-09-25 17:10")
    t("Ask Mark whether the audit log is in scope", created="2025-10-02 12:20", completed="2025-10-06 10:40")
    t("Reply to Northfield about the pilot dates", created="2025-09-10 15:45", due="2025-09-12 12:00", completed="2025-09-11 09:15")
    t("Collect questions for the customer advisory call", created="2025-08-20 10:30", completed="2025-09-03 14:00")

    # 'Admin & people': the same three sorts.
    a = lambda title, **k: t(title, list="Admin & people", **k)
    a("Submit expenses", created="2025-07-01 08:15", due="2025-10-31 17:00", recurrence="monthly", categories=GREEN)
    a("Approve the team's timesheets", created="2025-07-07 08:30", recurrence="weekly", categories=GREEN, important=True)
    a("Headcount tracker for product (from William)", created="2025-09-03 09:40", due="2025-11-03 12:00",
      recurrence="monthly", categories=GREEN)
    a("Look through tomorrow's calendar", created="2025-08-04 17:20", recurrence="daily", categories=GREEN)
    a("Signed travel request for the offsite (from Michelle)", created="2025-09-09 11:10", completed="2025-09-15 09:05")
    a("Date for the laptop replacement (from Owen)", created="2025-10-08 14:00")
    a("Comments on my mentoring plan (from Oliver)", created="2025-09-24 16:15", due="2025-10-16 17:00")
    a("Book flights for the planning offsite", created="2025-09-05 10:00", due="2025-09-12 17:00", completed="2025-09-08 13:30")
    a("Renew the conference membership", created="2025-10-02 09:10", due="2025-10-30 17:00")
    a("Complete the security training", created="2025-09-26 08:50", due="2025-10-17 17:00", important=True)
    a("Write peer feedback for Madison", created="2025-10-10 15:30", due="2025-10-21 17:00")
    a("Order a second monitor", created="2025-10-13 09:00")
    a("Plan the 1:1 with Ethan about his move to analytics", created="2025-09-17 13:25", completed="2025-09-23 10:00")

    # The mails that colleagues wrote to a large group in the base data (sprint retros and the like, Deborah's
    # and other people's; their replies stay as they are).
    w.update("messages",
             "json_array_length(toRecipients) >= 6 and coalesce(isDraft, 0) = 0 "
             "and subject not like 'Re:%' and subject not like 'Fw%' "
             "and sender_address in (select email from users where user_type = 'INTERNAL')",
             importance="low")
    m = w.mail.add_mail

    # Deborah's own mails to a large group, in her Sent Items.
    m("Beta customers for the reporting export: final list",
      "Hi all,\n\nthe eight pilot customers for the export beta are fixed; the list with the contact person of each is on "
      "the launch page. Sales owns the communication with the customer, product owns the feedback sessions. Tell me this "
      "week if one of your accounts should not be on it.\n\nDeborah",
      ME, people(w, ("Sales", 0, 5), ("Customer Service", 0, 3), ("Product", 0, 3)), sent="2025-10-13 16:40", importance="low")
    m("Design review moved to the large meeting room",
      "Hi everyone,\n\nThursday's design review of the dashboard filters takes place in the large meeting room on the "
      "second floor, same time. The call link in the invitation stays as it is for those who join from home.\n\nDeborah",
      ME, people(w, ("Product", 2, 4), ("Engineering", 1, 3)), sent="2025-10-13 08:35", importance="low")
    m("Notes from the customer advisory call",
      "Hi,\n\nthe notes from Thursday's advisory call are in the shared folder. Three things came up more than once: "
      "export to spreadsheets, single sign-on for the reporting module, and slower dashboards since the September "
      "release. If one of your accounts raised the same, add it to the notes so that we can count it.\n\nBest,\nDeborah",
      ME, people(w, ("Sales", 2, 4), ("Customer Service", 0, 2)), sent="2025-10-10 16:50", importance="low")
    m("Q4 OKR drafts: where to put them",
      "Hi all,\n\nI am collecting the Q4 OKR drafts of the engineering and operations leads for the planning session. "
      "The folder is 'Planning Q4' on the product drive: three objectives at most, and for each one how we will "
      "measure it. A rough version is fine, we will sharpen them together.\n\nThanks,\nDeborah",
      ME, people(w, ("Engineering", 18, 5), ("Operations", 0, 4)), sent="2025-10-10 14:10", importance="low")
    m("Product office hours: new time",
      "Hi all,\n\nthe open office hours of the product managers move to Wednesday, 14:00 to 15:00, from next week on. "
      "Bring questions on the roadmap, on a feature request of a customer, or on how to write up an idea. No "
      "registration needed.\n\nBest,\nDeborah",
      ME, people(w, ("Engineering", 10, 8), ("Sales", 0, 4), ("Marketing", 0, 2)), sent="2025-10-10 11:05", importance="low")
    m("Research repository has moved",
      "Hi,\n\nthe interview recordings and the research summaries are now in the folder 'Research' of the product drive; "
      "the old location is read-only until the end of the month. Links in older documents will break, so please update "
      "the ones in your own specs when you come across them.\n\nDeborah",
      ME, people(w, ("Product", 3, 5), ("Marketing", 2, 3)), sent="2025-09-24 10:15", importance="low")
    m("Planning offsite: agenda and reading",
      "Hi everyone,\n\nthe agenda for the planning offsite on 30 September is attached to the invitation. Please read the "
      "two customer research summaries before we meet; they are short. We start at 09:30 and end at 16:00, lunch is "
      "ordered.\n\nSee you there,\nDeborah",
      ME, people(w, ("Product", 0, 7), ("Engineering", 3, 4)), sent="2025-09-16 09:48", importance="low")

    # Her mails to a few people in the same days.
    m("Pricing workshop: who takes which follow-up",
      "Hi,\n\nthanks for this morning. The follow-ups as I noted them: Lisa compares the three packaging options, "
      "Richard asks the two reference customers, and I write up the decision paper. Shout if I got one wrong.\n\nDeborah",
      ME, people(w, ("Product", 1, 3), ("Sales", 0, 2)), sent="2025-10-13 11:10")
    m("Slots for the walkthrough of the dashboard filters",
      "Hi,\n\nI have two slots for the walkthrough: Wednesday 15:00 or Thursday 10:30. Which one suits the five of you "
      "better?\n\nDeborah",
      ME, people(w, ("Product", 4, 2), ("Engineering", 4, 3)), sent="2025-10-10 13:30")
    m("Audit log: open questions before the spec review",
      "Hi,\n\nbefore the spec review I need an answer on two points: how long we keep the entries, and whether an "
      "export is logged with its filter. Can you sort that out between you until Thursday?\n\nThanks,\nDeborah",
      ME, people(w, ("Engineering", 20, 2), ("Operations", 1, 2)), sent="2025-10-10 10:20")

    # Mails of colleagues in other teams to a large group that Deborah was part of, and to a few people.
    m("On-call rota for the fourth quarter",
      "Hi everyone,\n\nthe on-call rota for October to December is on the engineering wiki. Product managers are on the "
      "list as second contact for their own areas, one week each. Swaps are fine as long as both of you enter them in "
      "the rota.\n\nLucas",
      "lucas.ward@cultivacore.com", [ME] + people(w, ("Engineering", 0, 9), ("Product", 0, 4)),
      sent="2025-10-07 08:55", read=True, importance="low")
    m("Customer references for the pipeline review",
      "Hi all,\n\nfor the pipeline review I need one customer reference per region that we can name in proposals. "
      "Please send me your candidate and the contact who agreed, until the end of next week.\n\nCameron",
      "cameron.bryant@cultivacore.com", [ME] + people(w, ("Sales", 0, 5), ("Marketing", 0, 2)),
      sent="2025-10-10 09:35", read=True, importance="low")
    m("Expense claims: cut-off for September",
      "Dear budget holders,\n\nexpense claims for September have to be approved in the tool by Wednesday 15 October. "
      "Claims that are approved later are booked in October.\n\nKind regards,\nWilliam",
      "william.fernandez@cultivacore.com",
      [ME] + people(w, ("Product", 0, 2), ("Engineering", 22, 2), ("Sales", 6, 2), ("Operations", 6, 2)),
      sent="2025-10-09 09:20", read=True, importance="low")
    m("Webinar series in November: speakers wanted",
      "Hello,\n\nmarketing plans four customer webinars in November, one per product area. I am looking for a speaker "
      "for each, 20 minutes plus questions. Reply to me if you would like to take one, or if you know who should.\n\nCaleb",
      "caleb.cooper@cultivacore.com", [ME] + people(w, ("Product", 0, 6), ("Sales", 1, 3)),
      sent="2025-10-02 13:10", read=True, importance="low")
    m("Second contact for the reporting module",
      "Hi Deborah,\n\ncan you be second contact for the reporting module in the week of 3 November? Gabriel is out "
      "that week.\n\nLucas",
      "lucas.ward@cultivacore.com", [ME, "gabriel.lopez@cultivacore.com", "richard.bennett@cultivacore.com"],
      sent="2025-10-07 11:30", read=True)
    m("Reference customer for the export beta",
      "Hi Deborah,\n\nwould one of the pilot customers agree to be named as a reference once the beta is over? "
      "Elizabeth knows two of them well and can ask.\n\nCameron",
      "cameron.bryant@cultivacore.com", [ME, "elizabeth.foster@cultivacore.com"], sent="2025-10-09 16:45", read=True)

    # ---- 2. What the request needs --------------------------------------------------------------
    request = m(
        "Reporting export beta: freeze and weekly numbers",
        "Hi Deborah,\n\n"
        "two things on the beta of the reporting export, as we said on Friday.\n\n"
        "1. The freeze. The beta opens to the pilot customers on Thursday 23 October, so the code freeze for the export "
        "is Tuesday 21 October at 18:00. After that only fixes that I have signed off go in. Could you tell the engineers "
        "who work on it? It is your launch, and they should hear from you what is in and what is out: everything in the "
        "'Beta scope' column of the board is in, anything else waits for November. Questions about the freeze come to me.\n\n"
        "The people working on the export are Karen Robinson, Cameron Wang, Andrew Torres, Susan Adams, Jessica Fernandez, "
        "Nancy Ali, James Henderson and Isaac Watson. Isaac is on leave until 3 November, so leave him out; he gets a "
        "handover from me when he is back.\n\n"
        "2. The numbers. Once the beta runs I will send you the crash and usage numbers of the export every Monday "
        "morning, the first time on 27 October, so that you have them for your Tuesday review. You said you want to "
        "keep an eye on whether they really arrive, so here it is in writing.\n\n"
        "Thanks,\nDonna",
        "donna.ford@cultivacore.com", ME, sent="2025-10-13 15:10")
    return {"request": request, "admin_list": admin}
