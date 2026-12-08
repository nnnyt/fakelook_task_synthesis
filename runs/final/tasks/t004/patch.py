import re

STEPHANIE = "stephanie.wilson@cultivacore.com"
OLD = "Previous_Versions"

NOTES_TEXT = """Kickoff call with Healthcare Solutions

Present: Stephanie Wilson, Luke Thompson, Deborah Hamilton (CultivaCore); Zoe Gray, Kevin Daniels (Healthcare Solutions)

1. Goals: a pilot in two clinics from January, full rollout decided in March.
2. Healthcare Solutions sends their data export format by the end of the month.
3. Weekly call on Thursdays, Kevin Daniels runs the project on their side.
4. Open: who signs the data processing agreement on their side.
"""

PROPOSAL_TEXT = """Partnership proposal: CultivaCore and Healthcare Solutions

Reworked after the kickoff call.

Scope: pilot in two clinics (January to March), then rollout to all sites.
Pricing: pilot at cost, rollout per site and month as in the attached schedule.
Support: named contact on both sides, weekly call during the pilot.
Term: 24 months from the start of the rollout.
"""


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------

    # Meeting notes that exist already, in every drive.
    not_a_meeting = ("Employee_Exit_Interview_Notes.docx", "Product_Development_Notes.docx")
    for f in w.q("select id, name, createdDateTime from drive_items where itemType = 'file' "
                 "and (name like '%Notes%' or name like '%Minutes%') order by id"):
        if f["name"] in not_a_meeting:
            continue
        plain = re.sub(r"_(November|December|2023_Q4|2023_09)(?=\.)", "", f["name"])
        w.update("drive_items", "id = ?", (f["id"],), name=f"{f['createdDateTime'][:10]}_{plain}")

    # Notes of the last weeks in the Meetings folder of All Company.
    for name, author, created, size in (
        ("2025-08-19_Quarterly_Planning_Session_Notes.docx", "grace.watson@cultivacore.com", "2025-08-20 09:12", 48211),
        ("2025-09-02_All_Hands_Notes.pdf", "caleb.cooper@cultivacore.com", "2025-09-02 16:40", 131874),
        ("2025-09-16_Leadership_Sync_Notes.docx", "lucas.wilson@cultivacore.com", "2025-09-18 08:05", 36520),
        ("2025-09-30_Budget_Review_Meeting_Notes.txt", "david.washington@cultivacore.com", "2025-10-01 11:27", 5320),
        ("2025-10-07_Vendor_Review_Notes.docx", "owen.walker@cultivacore.com", "2025-10-08 14:51", 41077),
    ):
        w.drive.add_file("All Company", "General/Meetings", name, content="notes", author=author, created=created, size=size)
    # and in Product
    w.drive.add_file("Product", "General/Meetings", "2025-09-25_Roadmap_Review_Notes.docx", content="notes",
                     author="emily.bailey@cultivacore.com", created="2025-09-26 10:03", size=29544)
    w.drive.add_file("Product", "General/Meetings", "2025-10-09_Design_Sync_Notes.pdf", content="notes",
                     author="lisa.lewis@cultivacore.com", created="2025-10-09 15:32", size=88310)

    # Documents with a version number: the one in use lies in its folder, the ones before it elsewhere.
    old_folder = w.drive.add_folder("All Company", "", OLD, author="amelia.levy@cultivacore.com", created="2025-02-03 09:00")
    archive = w.drive.add_folder("All Company", "General/Stakeholder_Communications", "Archive",
                       author="stephanie.wilson@cultivacore.com", created="2025-01-14 10:20")
    w.drive.add_file("All Company", "General/Stakeholder_Communications/Archive", "Stakeholder_Survey_Results_2023.xlsx",
                     content="x", author=STEPHANIE, created="2025-01-14 10:24", size=210455)
    w.drive.add_file("All Company", "General/Stakeholder_Communications/Archive", "Investor_Briefing_Spring_2024.pdf",
                     content="x", author="elizabeth.foster@cultivacore.com", created="2025-01-14 10:26", size=954120)

    old_ids = {}
    documents = (
        # folder of the document, stem, extension, author, [the day each version was made], size
        ("General/Stakeholder_Communications", "Stakeholder_Update_Deck", "pptx", "elizabeth.foster@cultivacore.com",
         ["2025-06-10 13:15", "2025-07-29 09:48", "2025-09-18 15:02"], 2204113),
        ("General/Stakeholder_Communications", "Healthcare_Solutions_Partnership_Proposal", "docx", STEPHANIE,
         ["2025-09-22 11:30", "2025-10-02 16:44"], 61208),
        ("General/Policies", "Travel_Expense_Policy", "pdf", "david.washington@cultivacore.com",
         ["2025-03-04 08:55", "2025-08-26 10:10"], 318442),
        ("General/Resources", "Brand_Guidelines", "pdf", "caleb.cooper@cultivacore.com",
         ["2025-02-11 14:00", "2025-05-20 09:31", "2025-07-08 17:12", "2025-09-29 11:46"], 5120988),
        ("Announcements/Documents", "Office_Reopening_Plan", "docx", "ella.rodriguez@cultivacore.com",
         ["2025-08-05 12:20", "2025-09-12 09:05"], 77410),
    )
    proposal_v2 = None
    for folder, stem, ext, author, days, size in documents:
        for n, day in enumerate(days, 1):
            name = f"{stem}_v{n}.{ext}"
            if n == len(days):
                fid = w.drive.add_file("All Company", folder, name, content="x", author=author, created=day, size=size + 1873 * n)
                if stem.startswith("Healthcare"):
                    proposal_v2 = fid
            else:
                put_away = w.iso(w.shift(days[n].replace(" ", "T") + ":00Z", minutes=4 + 3 * n))
                old_ids[name] = w.drive.add_file("All Company", OLD, name, content="x", author=author, created=day,
                                                 modified=put_away[:16].replace("T", " "), size=size + 1873 * n)
    # and in Product
    product_old = w.drive.add_folder("Product", "", OLD, author="lucas.wilson@cultivacore.com", created="2025-03-24 09:30")
    w.drive.add_file("Product", OLD, "Pricing_Model_v1.xlsx", content="x", author="oliver.baker@cultivacore.com",
                     created="2025-06-17 10:00", modified="2025-08-12 14:26", size=88120)
    w.drive.add_file("Product", OLD, "Pricing_Model_v2.xlsx", content="x", author="oliver.baker@cultivacore.com",
                     created="2025-08-12 14:20", modified="2025-10-01 09:14", size=90233)
    w.drive.add_file("Product", "planning", "Pricing_Model_v3.xlsx", content="x", author="oliver.baker@cultivacore.com",
                     created="2025-10-01 09:10", size=93871)

    # Channels of the last months.
    channels = {}
    for team, name, description, creator, created, kind in (
        ("All Company", "acme-rollout", "Rollout at our customer Acme Corp: questions, dates, who does what", "mary.williams@cultivacore.com", "2025-06-11 09:30", "shared"),
        ("All Company", "q4-planning", "Planning for the fourth quarter across the teams", "amelia.levy@cultivacore.com", "2025-08-20 13:00", "standard"),
        ("All Company", "enterprise-software-integration", "The integration project with Enterprise Software Co", "richard.bennett@cultivacore.com", "2025-08-05 10:45", "shared"),
        ("All Company", "office-move", "Everything about the move to the new floor in November", "logan.foster@cultivacore.com", "2025-09-09 15:10", "standard"),
        ("All Company", "manufacturing-partners", "Supply and delivery topics with Manufacturing Partners", "owen.walker@cultivacore.com", "2025-09-24 08:20", "shared"),
        ("Product", "cloud-services-migration", "Hosting migration together with Cloud Services Inc", "oliver.baker@cultivacore.com", "2025-07-15 11:00", "shared"),
        ("Product", "beta-program", "Running the autumn beta", "emily.bailey@cultivacore.com", "2025-09-03 09:40", "standard"),
    ):
        channels[name] = w.teams.add_channel(team, name, description=description, creator=creator, created=created, membershipType=kind)

    # ---- 2. What the request needs -------------------------------------------------------------
    request = w.mail.add_mail(
        "Healthcare Solutions kickoff: three things for the All Company space",
        "Hi Deborah,\n\n"
        "Monday's kickoff call with Healthcare Solutions (13 October) went well, and they want to start right away. "
        "I am at their site for the rest of the week, so could you set up three things in All Company for me?\n\n"
        "1. A channel in the All Company team for the Healthcare Solutions work.\n"
        "2. The notes of the kickoff call are attached. They belong in the All Company drive, in General > Meetings.\n"
        "3. I reworked the partnership proposal after the call, v3 is attached. It goes into "
        "General > Stakeholder_Communications in the same drive, where the proposal is kept.\n\n"
        "Thanks a lot,\nStephanie",
        STEPHANIE, ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 16:20",
        attachments=[("Kickoff_Notes_Healthcare_Solutions.docx", NOTES_TEXT),
                     ("Healthcare_Solutions_Partnership_Proposal_v3.docx", PROPOSAL_TEXT)])

    return {"request": request, "proposal_v2": proposal_v2, "old_folder": old_folder, "archive_folder": archive, "product_old_folder": product_old,
            "old_deck_v1": old_ids["Stakeholder_Update_Deck_v1.pptx"], "old_deck_v2": old_ids["Stakeholder_Update_Deck_v2.pptx"],
            "old_proposal_v1": old_ids["Healthcare_Solutions_Partnership_Proposal_v1.docx"],
            "old_policy_v1": old_ids["Travel_Expense_Policy_v1.pdf"],
            "ch_acme": channels["acme-rollout"], "ch_enterprise": channels["enterprise-software-integration"],
            "ch_manufacturing": channels["manufacturing-partners"], "ch_office": channels["office-move"],
            "ch_q4": channels["q4-planning"]}
