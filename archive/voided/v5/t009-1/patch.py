"""The world of t009: the intranet migration kickoff of 13 October (All Company drive, Deborah's to-do lists)."""

GRACE = "grace.watson@cultivacore.com"
OLIVIA = "olivia.anderson@cultivacore.com"
AMELIA = "amelia.levy@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"
ETHAN = "ethan.murphy@cultivacore.com"
LUCAS = "lucas.wilson@cultivacore.com"
EMILY = "emily.bailey@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"

PLAN_V3 = """Intranet Migration Plan - version 3 (revised at the kickoff)

Phase 1  Content audit and owners per section      until 31 October
Phase 2  Content freeze on the old intranet        10 to 14 November
Phase 3  Pilot wave (two users per department)     17 to 21 November
Phase 4  Cutover to the new platform               Monday 24 November
Phase 5  Old intranet read-only, then switched off 19 December

Changes to the plan before: cutover one week later, pilot wave added.
"""

NOTES = """Intranet migration kickoff

Present: Grace Watson, Deborah Hamilton, Ethan Murphy, Olivia Anderson

1. Scope: all department pages and the document library go over; the old wiki does not.
2. Timeline: cutover is now Monday 24 November, one week later than planned, with a pilot wave the week before.
3. Each department names two pilot users.

Action items
- Deborah Hamilton: confirm the content freeze window with the Product PMs
- Deborah Hamilton: review the navigation structure draft that Ethan sends round
- Deborah Hamilton: nominate two Product pilot users for the first wave
- Ethan Murphy: send round the navigation structure draft
- Olivia Anderson: draft the staff announcement
- Grace Watson: book the training rooms for cutover week
"""


def apply(w):
    # ---- 1. The history ----------------------------------------------------------------------
    # 1a. Versioned documents. In both drives the account can open, a working folder holds one
    #     version of a document; the versions before it lie in one folder below the root.
    #     (name, working folder, [(version, author, created, size)]) - the last version is the current one.
    w.drive.add_folder("All Company", "", "Old_Versions", author=AMELIA, created="2024-09-02 08:15")
    w.drive.add_folder("All Company", "General", "Archive", author=AMELIA, created="2024-02-12 10:40")
    w.drive.add_folder("Product", "", "Old_Versions", author=LUCAS, created="2024-09-03 13:05")
    documents = [
        ("All Company", "General", "Intranet_Migration_Plan_v{}.docx",
         [(1, GRACE, "2025-09-22 13:10", 48211), (2, GRACE, "2025-10-02 09:45", 51877)]),
        ("All Company", "General", "Office_Relocation_Budget_v{}.xlsx",
         [(1, LOGAN, "2025-07-08 11:20", 88140), (2, LOGAN, "2025-08-19 15:02", 90655), (3, AMELIA, "2025-09-30 16:31", 93020)]),
        ("All Company", "General", "Hybrid_Work_Guidelines_v{}.docx",
         [(1, OLIVIA, "2025-06-17 08:50", 35410), (2, OLIVIA, "2025-09-11 14:24", 37962)]),
        ("All Company", "General/Policies", "Travel_Expense_Policy_v{}.pdf",
         [(1, OLIVIA, "2025-03-11 10:05", 210334), (2, OLIVIA, "2025-06-24 12:47", 214870), (3, AMELIA, "2025-09-09 09:12", 219005)]),
        ("All Company", "General/Resources", "Brand_Guidelines_v{}.pdf",
         [(1, LOGAN, "2025-05-06 16:40", 1520771), (2, LOGAN, "2025-08-27 10:33", 1611204)]),
        ("Product", "planning", "Pricing_Proposal_v{}.docx",
         [(1, EMILY, "2025-07-15 09:30", 61020), (2, EMILY, "2025-08-21 13:55", 64413), (3, None, "2025-10-01 11:08", 66790)]),
        ("Product", "ship-it", "Launch_Checklist_v{}.xlsx",
         [(1, OLIVER, "2025-08-05 14:12", 27300), (2, OLIVER, "2025-09-24 10:26", 29118)]),
        ("Product", "projects", "Beta_Program_Brief_v{}.docx",
         [(1, None, "2025-06-10 15:45", 40772), (2, EMILY, "2025-09-16 09:03", 43950)]),
    ]
    made = {}
    for drive, folder, name, versions in documents:
        for i, (n, author, created, size) in enumerate(versions):
            last = i == len(versions) - 1
            # A version that is not the current one was put into Old_Versions a few minutes after the next one came.
            made[name.format(n)] = w.drive.add_file(
                drive, folder if last else "Old_Versions", name.format(n), author=author, created=created,
                modified=None if last else w.shift(versions[i + 1][2], minutes=4 + 3 * i), size=size)

    # 1b. Notes of meetings in the All Company drive. The notes that exist get the day of their meeting;
    #     new ones go where the notes of company-wide meetings are kept (General/Meetings).
    for item, name in [(1289, "Client_Meeting_Notes_20240409.docx"), (1257, "Project_Kickoff_Notes_20251003.pdf"),
                       (1269, "Client_Engagement_Notes_20240905.docx"), (1323, "Team_Meeting_Notes_20240430.docx"),
                       (1353, "Team_Meeting_Notes_20241112.docx"), (1368, "Client_Meeting_Notes_20240815.docx")]:
        w.update("drive_items", "id = ? and driveId = 9", (item,), name=name)
    for name, author, created, size in [
        ("All_Hands_Notes_20250807.docx", OLIVIA, "2025-08-07 16:20", 31544),
        ("Leadership_Sync_Notes_20250826.pdf", AMELIA, "2025-08-27 08:05", 118300),
        ("All_Hands_Notes_20250904.docx", OLIVIA, "2025-09-04 17:02", 29871),
        ("Benefits_Review_Notes_20250918.docx", OLIVIA, "2025-09-19 09:40", 26405),
        ("Leadership_Sync_Notes_20250930.pdf", AMELIA, "2025-09-30 15:15", 121752),
        ("All_Hands_Notes_20251002.docx", GRACE, "2025-10-03 10:12", 33090),
        ("Office_Relocation_Planning_Notes_20251008.txt", LOGAN, "2025-10-08 14:48", 4212),
    ]:
        w.drive.add_file("All Company", "General/Meetings", name, author=author, created=created, size=size)
    w.drive.add_file("All Company", "General/Meetings", "All_Hands_Agenda_October.docx", author=OLIVIA, created="2025-09-29 11:30", size=18220)

    # 1c. The Product team files the notes of its meetings without the day.
    w.drive.add_file("Product", "General/Meetings", "Roadmap_Review_Notes.docx", author=LUCAS, created="2025-09-18 15:30", size=24410)
    w.drive.add_file("Product", "General/Meetings", "Design_Sync_Notes_October.docx", author=EMILY, created="2025-10-07 11:55", size=19836)

    # 1d. Deborah's to-do lists: the standing ones, and one for each project she ran this year.
    lists = [
        ("Tasks", "2025-01-06 08:30", [("Book the dentist for November", "2025-10-09 08:10", None, None),
                                       ("Expense report for the Lisbon trip", "2025-10-02 17:40", "2025-10-17 17:00", None)]),
        ("Reading", "2025-01-06 08:32", [("Continuous Discovery Habits, chapters 6 to 9", "2025-08-11 07:55", None, None),
                                         ("Lucas's memo on pricing experiments", "2025-10-06 12:20", None, None)]),
        ("2025-03 Pricing page redesign", "2025-03-04 09:10", [
            ("Collect the support tickets about plan confusion", "2025-03-04 09:14", "2025-03-14 17:00", "2025-03-13 15:20"),
            ("Review the copy with Marketing", "2025-03-18 10:02", "2025-04-04 17:00", "2025-04-03 11:45"),
            ("Sign off the final design", "2025-04-09 14:30", "2025-04-25 17:00", "2025-04-24 16:05")]),
        ("Errands", "2025-03-20 18:05", [("Renew the parking permit", "2025-09-29 18:30", "2025-10-31 12:00", None)]),
        ("2025-05 Partner API launch", "2025-05-12 10:25", [
            ("Agree the rate limits with Engineering", "2025-05-12 10:31", "2025-05-30 17:00", "2025-05-28 09:50"),
            ("Draft the partner announcement", "2025-06-16 13:12", "2025-07-04 17:00", "2025-07-02 14:40"),
            ("Launch retrospective", "2025-07-21 09:05", "2025-08-01 17:00", "2025-07-31 16:30")]),
        ("2025-06 Customer advisory board", "2025-06-03 15:40", [
            ("Shortlist twelve customers with Sales", "2025-06-03 15:44", "2025-06-20 17:00", "2025-06-19 10:15"),
            ("Send the invitations", "2025-06-23 09:20", "2025-07-11 17:00", "2025-07-09 12:00"),
            ("Write up the findings of the first session", "2025-09-15 11:10", "2025-10-24 17:00", None)]),
        ("2025-08 Checkout redesign rollout", "2025-08-18 11:00", [
            ("Define the rollout cohorts", "2025-08-18 11:06", "2025-08-29 17:00", "2025-08-28 13:25"),
            ("Check the conversion numbers after the second cohort", "2025-09-22 09:45", "2025-10-20 17:00", None)]),
        ("2025-09 Onboarding revamp", "2025-09-02 09:35", [
            ("Map the current onboarding steps", "2025-09-02 09:41", "2025-09-19 17:00", "2025-09-18 17:10"),
            ("Interview five new customers", "2025-09-10 14:15", "2025-10-17 17:00", None),
            ("First draft of the new checklist", "2025-10-01 10:30", "2025-11-07 17:00", None)]),
        ("2025-09 Analytics dashboard beta", "2025-09-23 13:50", [
            ("Pick the beta customers", "2025-09-23 13:56", "2025-10-03 17:00", "2025-10-02 15:35"),
            ("Collect feedback from the beta group", "2025-10-07 09:15", "2025-11-14 17:00", None)]),
    ]
    for name, created, tasks in lists:
        w.todo.add_list(name, created=created, default=name == "Tasks")
        for title, made_at, due, done in tasks:
            w.todo.add_task(title, list=name, created=made_at, due=due, completed=done)

    # ---- 2. What the request needs -----------------------------------------------------------
    # The kickoff of Monday 13 October, and Grace's mail of that afternoon with her notes and the revised plan.
    w.calendar.add_event("Intranet Migration Kickoff", "2025-10-13 09:30", "2025-10-13 10:30",
                         attendees=[w.me["email"], ETHAN, OLIVIA], organizer=GRACE, created="2025-10-06 14:20",
                         responses={w.me["email"]: "accepted", ETHAN: "accepted", OLIVIA: "accepted"},
                         description="Kickoff of the migration to the new intranet platform: scope, timeline, who does what.")
    request = w.mail.add_mail(
        "Intranet migration kickoff: my notes and the revised plan",
        "Hi Deborah,\n\n"
        "thanks for coming to the kickoff this morning. Attached are my notes of the meeting and the plan as we revised it "
        "in the room (v3, with the later cutover and the pilot wave).\n\n"
        "Could you put both into the All Company drive for me? I am out at the vendor's until Thursday and cannot get at the "
        "drive from there. The plan lives in General, and the notes go into Meetings under General, "
        "with the notes of the other company-wide meetings.\n\n"
        "Your action items and everybody else's are at the end of the notes.\n\n"
        "Thanks a lot,\nGrace",
        GRACE, [w.me["email"]], sent="2025-10-13 15:42",
        attachments=[("Intranet_Migration_Plan_v3.docx", PLAN_V3), ("Kickoff notes.docx", NOTES)])

    return {"request": request,
            "plan_v2": made["Intranet_Migration_Plan_v2.docx"],
            "old_versions": w.one("select id from drive_items where driveId = 9 and parentId = 40 and name = 'Old_Versions'")["id"],
            "general": 41, "meetings": 158,
            "general_archive": w.one("select id from drive_items where driveId = 9 and parentId = 41 and name = 'Archive'")["id"]}
