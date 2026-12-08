OLIVIA = "olivia.anderson@cultivacore.com"

# Documents that went from one working folder of a team drive to another:
# (team, document, the folder it was in, the folder it is in now, who moved it, when).
MOVED = (
    # All Company drive: random, General, wins
    ("All Company", "Project_Briefing_Agenda.docx", "random", "wins", "ethan.murphy@cultivacore.com", "2024-11-18 10:42"),
    ("All Company", "Client_Meeting_Notes.docx", "random", "General", "stephanie.wilson@cultivacore.com", "2025-04-02 15:17"),
    ("All Company", "Quarterly_Project_Update.pdf", "random", "System Announcements", "caleb.murphy@cultivacore.com", "2025-08-19 08:55"),
    ("All Company", "Market_Research_Report.pdf", "General", "Announcements", "cameron.bryant@cultivacore.com", "2025-02-25 13:30"),
    ("All Company", "Staff_Meeting_Agenda_October.pdf", "General", "General/Policies", "grace.allen@cultivacore.com", "2025-06-10 11:08"),
    ("All Company", "Annual_Progress_Report.pdf", "wins", "random", "lucas.ward@cultivacore.com", "2025-09-24 16:21"),
    # Product drive
    ("Product", "Project_Timeline_Monitor.xlsx", "planning", "projects", "emily.bailey@cultivacore.com", "2025-03-11 10:26"),
    ("Product", "Quarterly_Business_Review.pdf", "projects", "ship-it", "richard.wilson@cultivacore.com", "2025-07-07 09:40"),
    # Engineering and Sales drives
    ("Engineering", "Project_Phase_One_Documentation.docx", "incidents", "tech-talk", "amelia.brown@cultivacore.com", "2025-05-14 14:12"),
    ("Sales", "Client_Meeting_Agenda.docx", "deals", "pipeline", "mary.williams@cultivacore.com", "2025-08-05 17:03"),
)

REQUEST = """Hi Deborah,

The updated Employee_Conduct_Policy.pdf has ended up in the random folder on the All Company drive. We announce the new policy in the Announcements channel on Monday, and the post will send everyone to that channel's files.

Could you move it from random into the Announcements folder? I mean the channel's folder at the top of the All Company drive, not the Announcements folder inside General. Please leave the file name as it is.

I am in interviews all day today and tomorrow, otherwise I would do it myself.

Thanks,
Olivia
"""


def folder_id(w, team, path):
    drive = w.one("select d.id from drives d join teams t on t.id = d.teamId where t.displayName = ?", team)["id"]
    at = w.one("select id from drive_items where driveId = ? and parentId is null", drive)["id"]
    for part in path.split("/"):
        at = w.one("select id from drive_items where parentId = ? and name = ? and itemType = 'folder'", at, part)["id"]
    return at


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------

    # Documents that went from one working folder of a drive to another, in four teams: the
    # document got the time of the move, and a small text file was put where it had been.
    for team, name, was_in, now_in, who, when in MOVED:
        doc = w.one("select f.id, f.parentId from drive_items f join drives d on d.id = f.driveId "
                    "join teams t on t.id = d.teamId where t.displayName = ? and f.parentId = ? and f.name = ?",
                    team, folder_id(w, team, now_in), name)
        w.update("drive_items", "id = ?", (doc["id"],), lastModifiedDateTime=w.iso(when))
        to = now_in.split("/")[-1]
        w.drive.add_file(team, was_in, name.rpartition(".")[0] + "_MOVED_TO_" + to + ".txt",
                         content=name + " is in the folder " + to + " now.\n", mime="text/plain",
                         author=who, created=when)

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("Employee_Conduct_Policy.pdf on the All Company drive", REQUEST, OLIVIA,
                              [w.me["email"]], sent="2025-10-13 15:47")
    random, announcements = folder_id(w, "All Company", "random"), folder_id(w, "All Company", "Announcements")
    return {
        "request": request,
        "random": random,
        "announcements": announcements,
        "general": folder_id(w, "All Company", "General"),
        "general_announcements": folder_id(w, "All Company", "General/Announcements"),
        "policy": w.one("select id from drive_items where parentId = ? and name = 'Employee_Conduct_Policy.pdf'", random)["id"],
    }
