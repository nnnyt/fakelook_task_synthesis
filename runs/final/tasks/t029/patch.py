OLIVER = "oliver.baker@cultivacore.com"

# Documents of the Product drive that went from one working folder to another:
# (document, the folder it was in, the folder it is in now, who moved it, when).
MOVED = (
    ("Project_Timeline_Monitor.xlsx", "planning", "projects", "emily.bailey@cultivacore.com", "2025-03-11 10:26"),
    ("Stakeholder_Meeting_Notes.pdf", "planning", "General/Resources", "lisa.lewis@cultivacore.com", "2025-05-19 14:03"),
    ("User_Onboarding_Feature_Spec.pdf", "planning", "ship-it", "gabriel.lopez@cultivacore.com", "2025-07-22 08:48"),
    ("Project_Deployment_Plan.docx", "projects", "planning", "michelle.garcia@cultivacore.com", "2025-01-14 16:12"),
    ("Annual_Performance_Report.docx", "projects", "planning", "oliver.baker@cultivacore.com", "2025-08-27 11:35"),
    ("Q1_Feature_Prioritization.docx", "projects", "ship-it", "evelyn.bailey@cultivacore.com", "2025-10-06 09:17"),
)
# Files of the wins folder of the All Company drive that came there from another working folder
# (name -> when).
MOVED_ALL_COMPANY = {
    "Project_Briefing_Agenda.docx": "2024-05-06 13:20",
    "Quarterly_Profit_Analysis.pdf": "2025-06-02 09:44",
    "User_Experience_Research.pdf": "2025-09-11 15:31",
}

REQUEST = """Hi Deborah,

Q4 planning closed on Friday, and three files are now in the wrong place. I am at the partner workshop until Thursday and cannot get to the drives from here. Could you put them where they belong?

1. Q3_Feature_Backlog.pptx in planning on our Product drive. Planning is done with it; from this week the projects channel works from it. It should lie in projects, directly in the folder, beside their other working files.

2. Q4_2023_Product_Roadmap.docx in projects. That is the roadmap from two years ago, and people still open it by mistake. Into the Archive folder of projects with it.

3. The same for the deck that was made from it for the whole company, Q4_2023_Feature_Roadmap.pptx in wins on the All Company drive: into the Archive folder of wins, please.

Thanks a lot,
Oliver
"""


def folder_id(w, team, path):
    drive = w.one("select d.id from drives d join teams t on t.id = d.teamId where t.displayName = ?", team)["id"]
    at = w.one("select id from drive_items where driveId = ? and parentId is null", drive)["id"]
    for part in path.split("/"):
        at = w.one("select id from drive_items where parentId = ? and name = ? and itemType = 'folder'", at, part)["id"]
    return at


def later(w, f):
    """A time some weeks after the file was made and before last Friday: when it was put away."""
    moved = w.shift(f["createdDateTime"], days=25 + (f["id"] * 37) % 240, minutes=(f["id"] * 53) % 600)
    if moved > "2025-10-10T00:00:00Z":
        moved = w.shift(f["createdDateTime"], days=1 + f["id"] % 4, minutes=(f["id"] * 53) % 480)
    if moved > "2025-10-10T00:00:00Z":
        moved = w.shift(f["createdDateTime"], minutes=95 + f["id"] % 120)
    return moved


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------

    # Every file that lies in an Archive folder of the Product drive was moved there from the
    # working folder above it.
    archived = w.q("select f.id, f.name, f.createdDateTime from drive_items f join drive_items p on p.id = f.parentId "
                   "join drives d on d.id = f.driveId join teams t on t.id = d.teamId "
                   "where f.itemType = 'file' and p.itemType = 'folder' and p.name = 'Archive' and t.displayName = 'Product' order by f.id")
    assert len(archived) == 21, len(archived)
    for f in archived:
        stem, dot, ext = f["name"].rpartition(".")
        w.update("drive_items", "id = ?", (f["id"],), name=stem + "_OLD" + dot + ext, lastModifiedDateTime=later(w, f))

    # Documents that went from one working folder of the Product drive to another.
    for name, was_in, now_in, who, when in MOVED:
        doc = w.one("select f.id, f.parentId from drive_items f join drives d on d.id = f.driveId join teams t on t.id = d.teamId "
                    "where t.displayName = 'Product' and f.name = ?", name)
        assert doc["parentId"] == folder_id(w, "Product", now_in), name
        w.update("drive_items", "id = ?", (doc["id"],), lastModifiedDateTime=w.iso(when))
        to = now_in.split("/")[-1]
        w.drive.add_file("Product", was_in, name.rpartition(".")[0] + "_MOVED_TO_" + to + ".txt",
                         content=name + " is in the folder " + to + " now.\n", mime="text/plain",
                         author=who, created=when)

    # The All Company drive, the ordinary way: the files of its Archive folders were put there
    # some time after they were made, and three files of wins came from another working folder.
    others = w.q("select f.id, f.name, f.createdDateTime from drive_items f join drive_items p on p.id = f.parentId "
                 "join drives d on d.id = f.driveId join teams t on t.id = d.teamId "
                 "where f.itemType = 'file' and p.itemType = 'folder' and p.name = 'Archive' and t.displayName = 'All Company' order by f.id")
    assert len(others) == 36, len(others)
    for f in others:
        w.update("drive_items", "id = ?", (f["id"],), lastModifiedDateTime=later(w, f))
    wins = folder_id(w, "All Company", "wins")
    for name, when in MOVED_ALL_COMPANY.items():
        w.update("drive_items", "parentId = ? and name = ?", (wins, name), lastModifiedDateTime=w.iso(when))

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("Q4 planning is closed: three files in the wrong place", REQUEST, OLIVER,
                              [w.me["email"]], sent="2025-10-13 16:08")
    planning, projects = folder_id(w, "Product", "planning"), folder_id(w, "Product", "projects")
    file_id = lambda parent, name: w.one("select id from drive_items where parentId = ? and name = ?", parent, name)["id"]
    return {
        "request": request,
        "planning": planning,
        "projects": projects,
        "projects_archive": folder_id(w, "Product", "projects/Archive"),
        "planning_archive": folder_id(w, "Product", "planning/Archive"),
        "projects_documents": folder_id(w, "Product", "projects/Documents"),
        "wins": wins,
        "wins_archive": folder_id(w, "All Company", "wins/Archive"),
        "backlog": file_id(planning, "Q3_Feature_Backlog.pptx"),
        "roadmap": file_id(projects, "Q4_2023_Product_Roadmap.docx"),
        "deck": file_id(wins, "Q4_2023_Feature_Roadmap.pptx"),
    }
