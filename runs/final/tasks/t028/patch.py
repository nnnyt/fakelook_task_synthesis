"""The world of t028: the status mails of the company's projects, as every team sends them, and William Fernandez's
request for the one on SmartBudget."""

ME = "deborah.hamilton@cultivacore.com"

# Threads of the base data in which Deborah asks her people where a feature stands. They are questions about a
# project and no reports; their subjects are restated so that they say what the mails are.
QUESTIONS = {
    "Status Update on Review Manager Feature": "Review Manager Feature: drop in engagement this week",
    "Product Status Update: Smart Tagging Feature": "Smart Tagging Feature: tagging accuracy is down",
    "Product Status Update on the User Feedback Dashboard": "User Feedback Dashboard: any blockers before the launch?",
    "Product Status Update: Smart Filter Integration": "Smart Filter Integration: where are we with the delay?",
    "Urgent: Status Update on the Customer Experience Sync Feature": "Urgent: Customer Experience Sync Feature and the account data discrepancies",
}


# The epics of the base data's bi-weekly status mails, by the key that some of their subjects use instead of the name.
EPICS = {
    "MICR-104": "Service Mesh Implementation for Improved Microservices Communication",
    "MOBI-28": "Offline Data Sync for Enhanced Mobile User Experience",
    "DEVO-86": "Automate Continuous Integration Pipeline for Enhanced Deployment Efficiency",
    "DEVO-4": "Investigate: Integration of monitoring tools for continuous deployment pipeline",
    "ANAL-10": "[Q4] Implement advanced data visualization features for user analytics",
}


def user(w, first, last):
    """The mail address of the colleague with this name."""
    return w.one("select email from users where givenName = ? and surname = ? and user_type = 'INTERNAL'", first, last)["email"]


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # The periodic status mails of the base data (the epics of the product managers, Deborah's among them), and
    # the answers in their threads.
    old = "Status update — "
    roots = w.q("select id, subject, sentDateTime from messages where subject like ? order by sentDateTime, id", old + "%")
    for m in roots:
        w.update("messages", "id = ?", (m["id"],), subject=f"Status {m['subject'][len(old):]} ({m['sentDateTime'][:10]})")
    for r in w.q("select id, subject, sentDateTime from messages where subject like ? order by id", "Re: " + old + "%"):
        before = [m for m in roots if m["subject"] == r["subject"][4:] and m["sentDateTime"] <= r["sentDateTime"]]
        root = before[-1] if before else [m for m in roots if m["subject"] == r["subject"][4:]][0]
        w.update("messages", "id = ?", (r["id"],), subject=f"Re: Status {root['subject'][len(old):]} ({root['sentDateTime'][:10]})")

    # The mails of the same series that the base data wrote with a subject of their own ('Bi-weekly update: ...
    # (MICR-104) progress', 'Quick update on ANAL-10 progress and risks'): the same form, with the name of the epic.
    loose = w.q("select id, subject, sentDateTime, conversationId from messages where id between 4500 and 4613 "
                "and subject not like 'Re:%' and (lower(subject) like '%bi-weekly update%' or subject like 'Quick update on %')")
    if len(loose) != 13:
        raise ValueError(f"expected 13 status mails with a free subject, found {len(loose)}")
    for m in loose:
        (name,) = [n for key, n in EPICS.items() if key in m["subject"]]
        now = f"Status {name} ({m['sentDateTime'][:10]})"
        w.update("messages", "id = ?", (m["id"],), subject=now)
        if w.q("select 1 from messages where subject = ? and conversationId = ?", "Re: " + m["subject"], m["conversationId"]):
            w.update("messages", "subject = ? and conversationId = ?", ("Re: " + m["subject"], m["conversationId"]), subject="Re: " + now)

    # The reports of the project management mailbox.
    w.run("update messages set subject = 'Status ' || substr(subject, length('Project Status Report - ') + 1) "
          "|| ' (' || substr(sentDateTime, 1, 10) || ')' where subject like 'Project Status Report - %'")

    # The threads that ask for an update.
    for was, now in QUESTIONS.items():
        w.update("messages", "subject = ?", (was,), subject=now)
        if w.q("select 1 from messages where subject = ?", "Re: " + was):
            w.update("messages", "subject = ?", ("Re: " + was,), subject="Re: " + now)

    george, david, william = user(w, "George", "Nelson"), user(w, "David", "Washington"), user(w, "William", "Fernandez")
    donna, lucas, caleb, owen = user(w, "Donna", "Ford"), user(w, "Lucas", "Ward"), user(w, "Caleb", "Cooper"), user(w, "Owen", "Walker")
    joseph, cameron, kelly = user(w, "Joseph", "Moore"), user(w, "Cameron", "Bryant"), user(w, "Matthew", "Kelly")
    ella, amelia, olivia, jacob = user(w, "Ella", "Rodriguez"), user(w, "Amelia", "Levy"), user(w, "Olivia", "Anderson"), user(w, "Jacob", "Levy")

    # Product: Deborah's own status mails of the last weeks, in her Sent Items.
    w.mail.add_mail(
        "Status Guided Navigation (2025-08-26)",
        "Hi all,\n\nthe status update for Guided Navigation.\n\nDone: the tour for new accounts is live for 20% of sign-ups since "
        "Monday. Completion of the first three steps is at 61%.\nNext: the tour for the reporting module, design review on "
        "2 September.\nRisk: translations for the tour texts are not ordered yet.\n\nDeborah",
        ME, [kelly, cameron, jacob], sent="2025-08-26 14:45")
    w.mail.add_mail(
        "Status Autocomplete Feature (2025-09-12)",
        "Hi,\n\nwhere the Autocomplete Feature stands this week:\n\n- Search suggestions are in the beta for 14 customers; median "
        "response time 180 ms.\n- The ranking still prefers old records. Donna's team has a fix in review.\n- General release "
        "stays planned for the October release.\n\nThe next status update follows in about two weeks.\n\nBest,\nDeborah",
        ME, [lucas, donna, caleb], sent="2025-09-12 11:20")
    w.mail.add_mail(
        "Status User Insights Dashboard (2025-09-24)",
        "Hello,\n\nshort status update on the User Insights Dashboard. The success metrics are agreed (weekly active viewers and "
        "exports per account). The pilot with customer service starts on 29 September; Jacob has the list of accounts. "
        "Nothing blocks us at the moment.\n\nDeborah",
        ME, [kelly, cameron, jacob, joseph], sent="2025-09-24 09:35")
    w.mail.add_mail(
        "Status Autocomplete Feature (2025-10-09)",
        "Hi,\n\nthe status update for the Autocomplete Feature:\n\n- The ranking fix is merged; beta customers see it since Tuesday.\n"
        "- Release notes are with marketing for review.\n- Open: suggestions for archived records, decision next week.\n\n"
        "We are on track for the October release.\n\nBest,\nDeborah",
        ME, [lucas, donna, caleb], sent="2025-10-09 16:10")

    # Finance.
    w.mail.add_mail(
        "Status Expense Tool Migration (2025-09-22)",
        "Hi everyone,\n\nstatus update on the move to the new expense tool. All cost centres are set up, and the approval chains "
        "of product, operations and HR are imported. Old claims stay readable in the old tool until the end of the year. "
        "Training sessions for approvers are on 30 September and 2 October.\n\nRegards,\nDavid",
        david, [ME, owen, olivia], cc=[william], sent="2025-09-22 10:05")
    w.mail.add_mail(
        "Status FY26 Planning Model (2025-10-07)",
        "All,\n\nthe planning model for FY26: revenue and headcount sheets are complete, the cost sheets of engineering and "
        "operations are still missing two cost centres each. We freeze the structure on 17 October; after that only numbers "
        "change. This is the last status update before the freeze.\n\nWilliam",
        william, [george, ME, lucas, amelia], sent="2025-10-07 17:30")
    w.mail.add_mail(
        "Status Expense Tool Migration (2025-10-08)",
        "Hi everyone,\n\nboth training sessions are done, 41 approvers took part. First claims went through the new tool last "
        "week without problems. Still open: the card feed of the travel agency, promised for the 20th. I will send the next "
        "status update when the feed runs.\n\nRegards,\nDavid",
        david, [ME, owen, olivia], cc=[william], sent="2025-10-08 08:50")

    # Engineering.
    w.mail.add_mail(
        "Status Billing Service Migration (2025-09-03)",
        "Hi,\n\nstatus update for the Billing Service Migration.\n\nInvoices of 9 of 12 regions run on the new service. The "
        "remaining three need the tax rounding change, which is in test. No customer-facing incidents so far. Cut-over of "
        "the last regions is planned for the week of 22 September.\n\nCheers,\nDonna",
        donna, [ME, david, lucas], sent="2025-09-03 13:15")
    w.mail.add_mail(
        "Status Data Platform Upgrade (2025-10-10)",
        "Team,\n\nthe upgrade of the data platform is half way: staging runs on the new cluster since Wednesday, production "
        "follows on 28 October in the maintenance window. Dashboards will be read-only for about two hours that evening. "
        "More in the next status update.\n\nLucas",
        lucas, [ME, donna, owen, kelly], sent="2025-10-10 15:40")

    # Marketing and Operations.
    w.mail.add_mail(
        "Status Autumn Webinar Series (2025-09-18)",
        "Hi all,\n\nstatus update on the Autumn Webinar Series: four of five speakers are confirmed, 312 registrations for the "
        "first session on 2 October. We still look for a customer speaker for the session on reporting. Slides are due a "
        "week before each date.\n\nThanks,\nCaleb",
        caleb, [ME, joseph, cameron], sent="2025-09-18 12:00")
    w.mail.add_mail(
        "Status Support Desk Consolidation (2025-10-01)",
        "Hello,\n\nwhere the Support Desk Consolidation stands: the two queues are merged since Monday, and first response "
        "time held at 3.5 hours. The old mailbox forwards until the end of October. Next step is the common macro library. "
        "I will send a status update again in two weeks.\n\nOwen",
        owen, [ME, kelly, ella], sent="2025-10-01 09:10")

    # ---- 2. What the request needs ---------------------------------------------------------------
    request = w.mail.add_mail(
        "SmartBudget before Thursday's budget round",
        "Hi Deborah,\n\nGeorge asked me this morning where SmartBudget stands. Finance will be the first team to use it "
        "internally, and he wants it on the table at Thursday's budget round.\n\nCould you send the status update for "
        "SmartBudget tomorrow? It should go to George Nelson, David Washington and me. Evelyn told me that she started a "
        "thread about the launch messaging with you and two engineers this morning; please put the three of them on it "
        "too, so that all of us read the same thing.\n\nWhat we need in it: the launch date as it stands today, and what is "
        "still open before the launch. Two or three lines each are enough.\n\nThanks,\nWilliam",
        william, [ME], sent="2025-10-13 16:40")
    return {"request": request}
