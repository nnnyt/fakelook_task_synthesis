import re

ME = "deborah.hamilton@cultivacore.com"
EMILY = "emily.bailey@cultivacore.com"
LUCAS = "lucas.wilson@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"

# Release folders, each with the file that was put into it when it was opened and the files that came later.
# (team, place, folder, author, opened, [(file, author, day, size), ...])
RELEASES = (
    ("Product", "ship-it", "Release_4.0", LUCAS, "2025-01-21 10:12", (
        ("QA_Signoff_4.0.xlsx", "lisa.lewis@cultivacore.com", "2025-02-06 15:31", 48112),
        ("Changelog_4.0.md", LUCAS, "2025-02-10 09:02", 6120),
    )),
    ("Product", "ship-it", "Android_Launch", EMILY, "2025-03-11 14:47", (
        ("Store_Listing_Copy.docx", "madison.gomez@cultivacore.com", "2025-03-19 11:20", 23554),
        ("Launch_Runbook.pdf", EMILY, "2025-03-27 16:08", 187300),
        ("Press_Kit.zip", "gabriel.lopez@cultivacore.com", "2025-04-01 08:44", 5320114),
    )),
    ("Product", "ship-it", "Release_4.1", ME, "2025-04-29 09:26", (
        ("Regression_Test_Report.pdf", "lisa.lewis@cultivacore.com", "2025-05-15 13:10", 301277),
    )),
    ("Product", "ship-it", "Partner_API_Launch", OLIVER, "2025-06-24 11:03", (
        ("API_Changelog.md", OLIVER, "2025-07-02 10:15", 9877),
        ("Partner_Mailing.docx", "michelle.garcia@cultivacore.com", "2025-07-08 14:52", 31040),
    )),
    ("Product", "ship-it", "Release_4.2", ME, "2025-08-26 13:38", (
        ("Known_Issues_4.2.xlsx", "evelyn.bailey@cultivacore.com", "2025-09-09 10:27", 27731),
        ("Rollback_Plan.docx", "richard.bennett@cultivacore.com", "2025-09-11 17:05", 40218),
        ("Go_Live_Schedule.pdf", ME, "2025-09-15 08:50", 96402),
    )),
    ("Engineering", "ship-it", "Backend_2025.02", "cameron.wang@cultivacore.com", "2025-02-03 09:15", (
        ("Migration_Scripts.zip", "mark.clark@cultivacore.com", "2025-02-12 18:20", 880231),
    )),
    ("Engineering", "ship-it", "Backend_2025.06", "karen.robinson@cultivacore.com", "2025-06-02 10:40", (
        ("Load_Test_Results.csv", "jackson.carter@cultivacore.com", "2025-06-13 12:01", 150442),
        ("Deployment_Plan.docx", "karen.robinson@cultivacore.com", "2025-06-16 09:33", 35190),
    )),
    ("Engineering", "ship-it", "Backend_2025.09", "amelia.brown@cultivacore.com", "2025-09-01 08:58", (
        ("Schema_Changes.sql", "aria.hamilton@cultivacore.com", "2025-09-10 15:45", 12094),
    )),
    ("All Company", "General/Launches", "Customer_Portal_Go_Live", "mark.peterson@cultivacore.com", "2025-05-27 15:20", (
        ("Customer_Mailing_Plan.xlsx", "caleb.cooper@cultivacore.com", "2025-06-04 10:10", 55870),
        ("Support_Briefing.pptx", "mary.williams@cultivacore.com", "2025-06-10 13:42", 1403220),
    )),
    ("All Company", "General/Launches", "Partner_Program_Launch", "joseph.moore@cultivacore.com", "2025-09-04 09:07", (
        ("Launch_Day_Timeline.xlsx", "joseph.moore@cultivacore.com", "2025-09-12 16:30", 44015),
    )),
)

# The project folders of Product, in its folder 'projects', in the order the projects started.
PRODUCT_PROJECTS = (
    ("2024-01_Mobile_App_V2", ME, "2024-02-06 09:05", "2024-11-22 13:40", ()),
    ("2024-02_Billing_Overhaul", "richard.bennett@cultivacore.com", "2024-05-14 15:33", "2025-01-30 10:12", ()),
    ("2024-03_Search_Improvements", OLIVER, "2024-10-08 10:48", "2025-06-18 16:05",
     (("Search_Relevance_Study.pdf", OLIVER, "2024-11-05 11:30", 412008),)),
    ("2025-01_Onboarding_Revamp", EMILY, "2025-01-14 08:17", "2025-08-19 14:29",
     (("Onboarding_Funnel_Baseline.xlsx", EMILY, "2025-01-23 09:55", 73411),
      ("Interview_Summary.docx", "madison.gomez@cultivacore.com", "2025-02-18 14:02", 28870))),
    ("2025-02_Pricing_Page_Test", "michelle.garcia@cultivacore.com", "2025-03-25 11:26", "2025-07-04 08:55", ()),
    ("2025-03_Admin_Console", ME, "2025-06-10 13:52", "2025-10-02 10:36", ()),
    ("2025-04_Usage_Dashboard", "lisa.lewis@cultivacore.com", "2025-08-19 09:41", "2025-10-09 15:18",
     (("Dashboard_Wireframes.pdf", "lisa.lewis@cultivacore.com", "2025-09-02 10:20", 2210456),)),
)
# The company's project folders, in General of the All Company drive.
COMPANY_PROJECTS = (
    ("Office_Relocation", "isaac.white@cultivacore.com", "2024-09-03 08:41", "2025-01-17 15:02"),
    ("ERP_Migration", "michelle.coleman@cultivacore.com", "2024-11-19 13:15", "2025-06-30 09:48"),
    ("Brand_Refresh", "joseph.moore@cultivacore.com", "2025-01-28 10:07", "2025-05-09 16:20"),
    ("ISO_Certification", "isaac.white@cultivacore.com", "2025-03-24 09:30", "2025-09-12 11:11"),
    ("Hybrid_Work_Rollout", "thomas.mitchell@cultivacore.com", "2025-08-21 11:26", "2025-10-09 08:55"),
)

# Notes of the meetings of the last weeks: (team, file, author, filed, size)
NOTES = (
    ("All Company", "Quarterly_Planning_Session_Notes_20250819.docx", "grace.watson@cultivacore.com", "2025-08-20 09:12", 48211),
    ("All Company", "All_Hands_Notes_20250902.pdf", "caleb.cooper@cultivacore.com", "2025-09-02 16:40", 131874),
    ("All Company", "Leadership_Sync_Notes_20250916.docx", LUCAS, "2025-09-18 08:05", 36520),
    ("All Company", "Budget_Review_Meeting_Notes_20250930.txt", "david.washington@cultivacore.com", "2025-10-01 11:27", 5320),
    ("All Company", "Vendor_Review_Notes_20251007.docx", "owen.walker@cultivacore.com", "2025-10-08 14:51", 41077),
    ("Product", "Roadmap_Review_Notes_20250925.docx", EMILY, "2025-09-26 10:03", 29544),
    ("Product", "Design_Sync_Notes_20251009.pdf", "lisa.lewis@cultivacore.com", "2025-10-09 15:32", 88310),
)

README = "What belongs in this folder before the release ships, and who files it.\n"

NOTES_TEXT = """Go/no-go 4.3

Present: Emily Bailey, Deborah Hamilton, Gabriel Lopez, Lisa Lewis (Product); Mary Williams (Sales); two colleagues from Customer Service

1. Decision: go. 4.3 ships on 18 November.
2. Offline Sync is taken out of 4.3 and continues as a project of its own. Gabriel Lopez leads it and starts on 20 October.
3. QA files the test reports of 4.3 from this week on.
4. Sales gets the list of changes for customers two weeks before the ship date.
5. Open: the date of the customer webinar.
"""

REQUEST = """Hi Deborah,

Friday's go/no-go for 4.3 (10 October, with Sales and Customer Service in the room) ended with a go: 4.3 ships on 18 November. Three things came out of it that have to happen on the drives, and I am at the customer workshop until Thursday. Could you do them?

1. Release 4.3 needs its folder in ship-it on our Product drive. QA wants to start filing their test reports this week.

2. We took Offline Sync out of 4.3: it becomes a project of its own, and Gabriel starts on it on 20 October. It needs a folder in projects on the Product drive.

3. My notes of the meeting are attached. As the other teams were there, they should go to General > Meetings on the All Company drive, where everybody can read them.

Thanks a lot,
Emily
"""


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------

    # Release folders in three teams.
    w.drive.add_folder("All Company", "General", "Launches", author="joseph.moore@cultivacore.com", created="2025-05-27 15:18")
    release_ids = {}
    for team, place, name, author, opened, files in RELEASES:
        release_ids[name] = w.drive.add_folder(team, place, name, author=author, created=opened,
                                               modified=files[-1][2])
        w.drive.add_file(team, f"{place}/{name}", "README.txt", content=README, author=author, created=opened)
        for file, file_author, day, size in files:
            w.drive.add_file(team, f"{place}/{name}", file, content="x", author=file_author, created=day, size=size)

    # Project folders: those of Product, and the company's in the All Company drive.
    for name, author, created, modified, files in PRODUCT_PROJECTS:
        w.drive.add_folder("Product", "projects", name, author=author, created=created, modified=modified)
        for file, file_author, day, size in files:
            w.drive.add_file("Product", f"projects/{name}", file, content="x", author=file_author, created=day, size=size)
    for name, author, created, modified in COMPANY_PROJECTS:
        w.drive.add_folder("All Company", "General", name, author=author, created=created, modified=modified)

    # Meeting notes that exist already, in every drive.
    not_a_meeting = ("Employee_Exit_Interview_Notes.docx", "Product_Development_Notes.docx")
    for f in w.q("select id, name, createdDateTime from drive_items where itemType = 'file' "
                 "and (name like '%Notes%' or name like '%Minutes%') order by id"):
        if f["name"] in not_a_meeting:
            continue
        plain = re.sub(r"_(November|December|2023_Q4|2023_09)(?=\.)", "", f["name"])
        stem, ext = plain.rsplit(".", 1)
        w.update("drive_items", "id = ?", (f["id"],), name=f"{stem}_{f['createdDateTime'][:10].replace('-', '')}.{ext}")
    # and those of the last weeks
    for team, name, author, filed, size in NOTES:
        w.drive.add_file(team, "General/Meetings", name, content="x", author=author, created=filed, size=size)

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("After Friday's go/no-go for 4.3: three things on the drives", REQUEST, EMILY, [ME],
                              sent="2025-10-13 09:18", attachments=[("go-no-go 4.3 notes.docx", NOTES_TEXT)])

    def folder(drive, path):
        fid = w.one("select id from drive_items where driveId = ? and parentId is null", drive)["id"]
        for part in path.split("/"):
            fid = w.one("select id from drive_items where parentId = ? and name = ? and itemType = 'folder'", fid, part)["id"]
        return fid

    return {"request": request,
            "ship_it": folder(2, "ship-it"), "projects": folder(2, "projects"),
            "general": folder(9, "General"), "meetings": folder(9, "General/Meetings"),
            "release_42": release_ids["Release_4.2"], "release_41": release_ids["Release_4.1"],
            "partner_api": release_ids["Partner_API_Launch"], "project_admin": folder(2, "projects/2025-03_Admin_Console")}
