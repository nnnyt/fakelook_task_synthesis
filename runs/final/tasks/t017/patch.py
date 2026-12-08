"""The world of t017: Deborah's mailbox with her own mail folders for earlier projects, and the start of the Lantern study."""

ME = "deborah.hamilton@cultivacore.com"
INBOX = 169

# The earlier projects, in the order in which she made their folders: the folder, and the base conversation of
# the project whose mails she received (her own mails of the conversation stay in Sent Items).
PROJECTS = [
    ("01 EngageOverflow", 1515660048),    # 'Coordinating Launch Messaging and Timing for the EngageOverflow Feature', January 2025
    ("02 Guardian Portal", 2142253912),   # 'Designing Experiment for the Guardian Portal Feature', June 2025
    ("03 SmartTime", 2142253886),         # 'Coordinating on Launch Messaging for the SmartTime Feature', August 2025
    ("04 Review Manager", 1461115612),    # 'Status Update on Review Manager Feature', October 2025
]


def file_received(w, folder_id, where, params=()):
    """Puts Deborah's Inbox copies of the base mails that `where` picks into one of her folders, read."""
    ids = [r["id"] for r in w.q(f"select m.id from messages m join email_folders ef on ef.emailId = m.id "
                                f"where ef.userId = 24 and ef.folderId = {INBOX} and {where} order by m.id", *params)]
    assert ids, where
    marks = ",".join(str(i) for i in ids)
    w.update("email_folders", f"userId = 24 and folderId = {INBOX} and emailId in ({marks})", folderId=folder_id, isRead=1)
    w.update("messages", f"id in ({marks})", parentFolderId=folder_id)
    return ids


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # Her custom folders in the order she made them: two that are not for a project (the weekly digests of
    # Industry Insights; the service updates of SecureNet), and one for each project she has run.
    made = {}
    for name in ("Newsletters", PROJECTS[0][0], PROJECTS[1][0], "SecureNet Inc", PROJECTS[2][0], PROJECTS[3][0]):
        made[name] = w.mail.add_folder(name)
    file_received(w, made["Newsletters"], "m.sender_address = 'newsletter@industryinsights.com'")
    file_received(w, made["SecureNet Inc"], "m.sender_address = 'updates@securenetinc.com'")
    for name, conversation in PROJECTS:
        file_received(w, made[name], "cast(m.conversationId as text) = ?", (str(conversation),))

    # ---- 2. What the request needs ---------------------------------------------------------------
    # The first mails of the new study, from HR, and the mail that makes it official. The study grows out of
    # the base thread 'Onboarding New Product Manager for Feature Enhancements' of last week, which stays as it is.
    caleb = w.mail.add_mail(
        "Lantern - interview plan, first draft",
        "Hi Deborah,\n\nhere is how I would run the interviews for Lantern, assuming it goes ahead: twelve product managers who joined "
        "in the last eighteen months, forty-five minutes each, the same eight questions for everybody, and a second round "
        "with their managers in November. I would start with the three people who joined this year, because they remember "
        "their first weeks best.\n\nTell me what you would change.\n\nCaleb",
        "caleb.murphy@cultivacore.com", ME, sent="2025-10-09 14:20", read=True)
    mark = w.mail.add_mail(
        "Budget for the onboarding study",
        "Deborah,\n\nOlivia asked me what Lantern may cost. From the HR budget I can cover the interview time of Caleb and Olivia "
        "and up to 4,000 for transcription until the end of the year. Anything beyond that would have to come from Product.\n\n"
        "Mark",
        "mark.alexander@cultivacore.com", ME, cc=["olivia.anderson@cultivacore.com"], sent="2025-10-10 11:05", read=True)
    request = w.mail.add_mail(
        "Lantern is official",
        "Hi Deborah,\n\nGrace signed off on Friday, so Lantern is official: the study of how new product managers find their feet "
        "in their first ninety days, with you leading it and Caleb and me doing the interviews on the HR side.\n\n"
        "So that we both start from the same pile, this is what belongs to Lantern so far:\n"
        "- this mail,\n"
        "- Caleb's interview plan from Thursday,\n"
        "- Mark's note on the budget from Friday,\n"
        "- the answers you got from Richard, Isaac and Penelope in last week's thread 'Onboarding New Product Manager for "
        "Feature Enhancements' - that is our first material. The two older onboarding threads from last November are not part of it.\n\n"
        "I will send a proposal for a first working session next week.\n\nOlivia",
        "olivia.anderson@cultivacore.com", ME, cc=["caleb.murphy@cultivacore.com"], sent="2025-10-13 09:48", read=True)
    return {"request": request, "caleb": caleb, "mark": mark}
