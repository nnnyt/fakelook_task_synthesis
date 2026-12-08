CALEB = "caleb.cooper@cultivacore.com"

# The folders of the company's projects, in General of the All Company drive, in the order they started.
COMPANY_PROJECTS = (
    ("01_Office_Relocation", "isaac.white@cultivacore.com", "2024-09-03 08:41", "2025-01-17 15:02"),
    ("02_ERP_Migration", "michelle.coleman@cultivacore.com", "2024-11-19 13:15", "2025-06-30 09:48"),
    ("03_Brand_Refresh", "joseph.moore@cultivacore.com", "2025-01-28 10:07", "2025-05-09 16:20"),
    ("04_ISO_Certification", "isaac.white@cultivacore.com", "2025-03-24 09:30", "2025-09-12 11:11"),
    ("05_Customer_Portal", "mark.peterson@cultivacore.com", "2025-06-05 14:52", "2025-10-02 10:36"),
    ("06_Hybrid_Work_Rollout", "thomas.mitchell@cultivacore.com", "2025-08-21 11:26", "2025-10-09 08:55"),
)
# The same in the drives of two teams (the project folders of Product are in its folder 'projects',
# those of Marketing in 'campaigns').
TEAM_PROJECTS = (
    ("Product", "projects", (
        ("01_Mobile_App_V2", "deborah.hamilton@cultivacore.com", "2024-10-14 09:05", "2025-04-02 13:40"),
        ("02_Search_Improvements", "deborah.hamilton@cultivacore.com", "2025-02-11 15:33", "2025-07-18 10:12"),
        ("03_Onboarding_Revamp", "deborah.hamilton@cultivacore.com", "2025-05-20 10:48", "2025-09-25 16:05"),
        ("04_Pricing_Page_Test", "deborah.hamilton@cultivacore.com", "2025-09-08 08:17", "2025-10-06 14:29"),
    )),
    ("Marketing", "campaigns", (
        ("01_Spring_Webinar_Series", CALEB, "2025-01-09 09:22", "2025-04-30 12:00"),
        ("02_Partner_Newsletter", "dorothy.bryant@cultivacore.com", "2025-04-15 14:10", "2025-08-01 09:35"),
        ("03_Trade_Fair_Autumn", "lisa.white@cultivacore.com", "2025-07-29 11:45", "2025-10-07 17:03"),
    )),
)
# Files of the wins folder that were moved from one working folder to another (name -> the day of the move).
MOVED_WITHIN = {
    "Q4_Meeting_Agenda.pdf": "2024-09-02 08:14",
    "HR_Employee_Training_Policy.pdf": "2025-04-22 13:51",
    "Monthly_Budget_Analysis.xlsx": "2025-07-01 09:27",
    "Sales_Performance_Tracker.xlsx": "2024-11-12 16:40",
    "Product_Feature_Specifications.docx": "2025-09-19 10:03",
}

REQUEST = """Hi Deborah,

the leadership team approved the Website Relaunch on Friday, so it is a company project as of this week. Two things on the All Company drive, where you have the rights and I am never sure of them:

1. Could you create the folder for the project? It belongs in General, where the other company projects have theirs. The agency briefs arrive on Thursday and I would like to put them straight in.

2. The old Website_Revamp_Project_Plan.pdf from 2023 is still lying in Documents under wins, and people keep quoting dates from it. The relaunch replaces it. Please move it into the Archive folder of wins so that nobody works from it any more.

Thanks a lot,
Caleb
"""


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------

    # Project folders: the company's in General of All Company, and those of two teams.
    for name, author, created, modified in COMPANY_PROJECTS:
        w.drive.add_folder("All Company", "General", name, author=author, created=created, modified=modified)
    for team, place, folders in TEAM_PROJECTS:
        for name, author, created, modified in folders:
            w.drive.add_folder(team, place, name, author=author, created=created, modified=modified)

    # Every file that lies in an Archive folder, in every drive: it was put there some time after it
    # was made.
    archived = w.q("select f.id, f.name, f.createdDateTime from drive_items f join drive_items p on p.id = f.parentId "
                   "where f.itemType = 'file' and p.itemType = 'folder' and p.name = 'Archive' order by f.id")
    for f in archived:
        moved = w.shift(f["createdDateTime"], days=25 + (f["id"] * 37) % 240, minutes=(f["id"] * 53) % 600)
        if moved > "2025-10-10T00:00:00Z":
            moved = w.shift("2025-09-15 09:00", days=f["id"] % 24, minutes=(f["id"] * 53) % 480)
        w.update("drive_items", "id = ?", (f["id"],), name="ARCHIVED_" + f["name"], lastModifiedDateTime=moved)
    assert len(archived) > 200

    # Files that went from one working folder to another: nothing but the time of the move.
    wins = w.one("select i.id from drive_items i join drive_items r on r.id = i.parentId "
                 "where i.name = 'wins' and r.parentId is null and i.driveId = 9")["id"]
    for name, moved in MOVED_WITHIN.items():
        f = w.one("select id from drive_items where name = ? and (parentId = ? or parentId in "
                  "(select id from drive_items where parentId = ? and name = 'Documents'))", name, wins, wins)
        w.update("drive_items", "id = ?", (f["id"],), lastModifiedDateTime=w.iso(moved))

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("Website Relaunch: project folder and the old plan", REQUEST, CALEB,
                              [w.me["email"]], sent="2025-10-13 15:42")
    plan = w.one("select f.id from drive_items f join drive_items p on p.id = f.parentId "
                 "where f.name = 'Website_Revamp_Project_Plan.pdf' and p.name = 'Documents' and p.parentId = ?", wins)["id"]
    general = w.one("select i.id from drive_items i join drive_items r on r.id = i.parentId "
                    "where i.name = 'General' and r.parentId is null and i.driveId = 9")["id"]
    archive = w.one("select id from drive_items where name = 'Archive' and parentId = ?", wins)["id"]
    documents = w.one("select id from drive_items where name = 'Documents' and parentId = ?", wins)["id"]
    other_archive = w.one("select a.id from drive_items a join drive_items p on p.id = a.parentId join drive_items r on r.id = p.parentId "
                          "where a.name = 'Archive' and p.name = 'Announcements' and r.parentId is null and a.driveId = 9")["id"]
    return {"request": request, "plan": plan, "general": general, "wins": wins,
            "wins_archive": archive, "wins_documents": documents, "announcements_archive": other_archive}
