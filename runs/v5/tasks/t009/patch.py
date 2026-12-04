"""World of t009: the drives where a new version of a document replaces the one before it in the
working folder, the meeting notes of the All Company drive, Deborah's to-do lists, and a mail of
Grace Watson with the notes and the revised plan of the office relocation kickoff."""

ME = "deborah.hamilton@cultivacore.com"


def a(name):
    return name + "@cultivacore.com"


# ---- documents with a version number. (drive, working folder, stem, extension, author,
#      [the day each version was put into the drive: v1, v2, ...]). The highest version lies in
#      the working folder; each version before it left the folder when the next one came.
VERSIONED = [
    ("All Company", "Announcements", "Travel_Expense_Policy", "pdf", a("grace.allen"), ["2024-11-05 10:12", "2025-03-18 14:40", "2025-09-02 09:25"]),
    ("All Company", "Announcements", "Brand_Guidelines", "pdf", a("caleb.cooper"), ["2025-02-11 15:05", "2025-08-14 11:30"]),
    ("All Company", "General", "Employee_Handbook", "docx", a("grace.allen"), ["2024-09-16 09:00", "2025-01-20 13:15", "2025-07-08 16:45"]),
    ("All Company", "General/Policies", "Information_Security_Policy", "pdf", a("logan.foster"), ["2025-04-03 10:50", "2025-09-25 15:20"]),
    ("All Company", "random/Documents", "Remote_Work_Guidelines", "docx", a("ella.rodriguez"), ["2025-05-12 08:35", "2025-10-01 12:10"]),
    ("Product", "planning", "Pricing_Proposal", "docx", a("lucas.wilson"), ["2025-06-04 11:20", "2025-07-22 10:05", "2025-09-30 14:30"]),
    ("Product", "projects/Documents", "Launch_Checklist", "xlsx", a("gabriel.lopez"), ["2025-08-06 09:45", "2025-10-07 16:15"]),
    ("Product", "General/Product_Strategy", "Product_Vision", "pdf", ME, ["2025-03-27 13:00", "2025-09-11 10:40"]),
    ("Sales", "", "Territory_Plan", "xlsx", None, ["2025-02-03 09:30", "2025-06-17 15:10"]),
    ("Marketing", "", "Campaign_Brief", "docx", None, ["2025-05-20 11:00", "2025-09-09 14:25"]),
]

# ---- the notes of meetings in General/Meetings of the All Company drive:
#      (meeting, day of the meeting, extension, the time the notes were put into the drive, author)
NOTES = [
    ("Town_Hall_Notes", "2025-07-10", "pdf", "2025-07-11 09:20", a("ella.rodriguez")),
    ("Leadership_Sync_Notes", "2025-08-18", "docx", "2025-08-18 16:05", a("grace.watson")),
    ("All_Hands_Notes", "2025-08-28", "pdf", "2025-09-01 10:30", a("grace.allen")),
    ("Budget_Planning_Notes", "2025-09-03", "docx", "2025-09-04 08:50", a("owen.walker")),
    ("Leadership_Sync_Notes", "2025-09-15", "docx", "2025-09-16 11:15", a("grace.watson")),
    ("Security_Review_Notes", "2025-09-19", "txt", "2025-09-22 14:40", a("logan.foster")),
    ("Q4_Planning_Session_Notes", "2025-09-24", "docx", "2025-09-24 17:35", ME),
    ("All_Hands_Notes", "2025-09-30", "pdf", "2025-10-02 09:05", a("grace.allen")),
    ("Leadership_Sync_Notes", "2025-10-06", "docx", "2025-10-07 10:45", a("grace.watson")),
    ("Vendor_Review_Notes", "2025-10-08", "docx", "2025-10-10 15:10", a("daniel.hall")),
]

# ---- the notes that the All Company drive has already (base data): (old name, folder, new name)
BASE_NOTES = [
    ("Client_Meeting_Notes.docx", "General", "Client_Meeting_Notes_20240408.docx"),
    ("Project_Kickoff_Notes.pdf", "Announcements", "Project_Kickoff_Notes_20251003.pdf"),
    ("Client_Engagement_Notes.docx", "Documents", "Client_Engagement_Notes_20240904.docx"),
    ("Team_Meeting_Notes.docx", "Resources", "Team_Meeting_Notes_20240430.docx"),
    ("Team_Meeting_Notes_November.docx", "Maintenance", "Team_Meeting_Notes_20250916.docx"),
    ("Client_Meeting_Notes.docx", "Archive", "Client_Meeting_Notes_20240815.docx"),
]

# ---- another team: the notes of the Product drive, in General/Meetings, named as people name files
PRODUCT_NOTES = [
    ("Backlog_Grooming_Notes.docx", "2025-08-26 15:20", a("gabriel.lopez")),
    ("Roadmap_Sync_Notes.docx", "2025-09-09 11:40", ME),
    ("Design_Critique_Notes_Sep2025.pdf", "2025-09-18 16:10", a("emily.bailey")),
    ("Sprint_Planning_Notes_October.docx", "2025-10-02 10:25", a("lucas.wilson")),
    ("Customer_Interview_Debrief_Notes.docx", "2025-10-09 13:55", a("lisa.lewis")),
]

# ---- Deborah's to-do lists, in the order she opened them: (name, opened, [(task, made, due, completed)])
LISTS = [
    ("Tasks", "2024-10-07 08:30", [
        ("Send Lucas the headcount numbers", "2025-10-06 14:30", "2025-10-15 12:00", None),
        ("Renew the design tooling licence", "2025-09-29 11:20", "2025-10-31 17:00", None),
        ("Fill in the expense form for Berlin", "2025-10-01 16:45", "2025-10-10 17:00", "2025-10-09 10:12"),
        ("Reply to the analyst briefing request", "2025-10-09 08:50", None, None),
    ]),
    ("Reading", "2024-10-21 17:40", [
        ("Continuous Discovery Habits, chapters 6 to 9", "2025-07-14 18:00", None, None),
        ("Article on usage-based pricing", "2025-08-21 08:15", None, "2025-09-01 07:40"),
        ("State of product analytics report", "2025-09-08 17:30", None, None),
    ]),
    ("2024-11 Help center relaunch", "2024-11-12 09:10", [
        ("Agree the article structure with Support", "2024-11-12 09:30", "2024-11-20 17:00", "2024-11-19 15:20"),
        ("Review the migrated top 50 articles", "2024-11-25 10:15", "2024-12-06 17:00", "2024-12-05 11:45"),
        ("Announce the new help center in the product", "2024-12-09 14:40", "2024-12-16 12:00", "2024-12-16 09:05"),
    ]),
    ("2025-01 Usage reporting rollout", "2025-01-14 14:20", [
        ("Confirm the rollout waves with Sales", "2025-01-14 14:45", "2025-01-22 17:00", "2025-01-21 13:10"),
        ("Draft the customer announcement", "2025-01-16 11:00", "2025-01-29 17:00", "2025-01-29 09:50"),
        ("Wave 2: go or no-go", "2025-02-11 09:20", "2025-02-18 12:00", "2025-02-18 11:15"),
        ("Hand over to support", "2025-03-03 10:05", "2025-03-14 17:00", "2025-03-12 16:40"),
    ]),
    ("Errands", "2025-02-06 12:15", [
        ("Pick up the conference badges", "2025-09-30 12:10", "2025-10-16 12:00", None),
        ("Renew the parking permit", "2025-10-07 08:40", "2025-10-28 17:00", None),
    ]),
    ("2025-03 Partner API beta", "2025-03-04 09:45", [
        ("Pick the beta partners", "2025-03-04 10:10", "2025-03-12 17:00", "2025-03-11 12:00"),
        ("Publish the beta documentation", "2025-03-10 13:35", "2025-03-28 17:00", "2025-03-27 17:20"),
        ("Hold the partner feedback calls", "2025-04-08 09:15", "2025-05-02 17:00", "2025-04-30 15:00"),
        ("Summarise the beta results for the leads", "2025-05-13 11:50", "2025-05-23 12:00", "2025-05-26 10:20"),
    ]),
    ("2025-06 Mobile app launch", "2025-06-10 11:30", [
        ("Freeze the scope for launch", "2025-06-10 11:50", "2025-06-17 17:00", "2025-06-17 14:30"),
        ("Write the store listing with Marketing", "2025-06-19 15:05", "2025-07-04 17:00", "2025-07-03 11:25"),
        ("Sign off the launch checklist", "2025-07-01 09:40", "2025-07-15 17:00", "2025-07-15 16:10"),
        ("Collect the first month of usage numbers", "2025-07-21 09:10", "2025-08-22 17:00", "2025-08-25 09:30"),
    ]),
    ("Someday", "2025-06-27 16:05", [
        ("Write up the lessons from the mobile launch", "2025-08-27 16:10", None, None),
        ("Visit the support team in Austin", "2025-09-11 15:45", None, None),
    ]),
    ("2025-08 Contoso onboarding", "2025-08-19 13:00", [
        ("Kick-off call with Contoso", "2025-08-19 13:20", "2025-08-26 15:00", "2025-08-26 15:50"),
        ("Send the data import template", "2025-08-27 09:00", "2025-08-29 17:00", "2025-08-29 10:05"),
        ("Agree the training dates", "2025-09-04 14:15", "2025-09-12 17:00", "2025-09-11 16:30"),
        ("Plan the go-live call", "2025-10-06 10:00", "2025-10-30 17:00", None),
    ]),
    ("2025-09 Billing migration", "2025-09-08 10:40", [
        ("Write the one-pager for Finance", "2025-09-08 11:00", "2025-09-15 17:00", "2025-09-15 09:15"),
        ("Get the legal view on the invoice wording", "2025-09-17 15:40", "2025-10-03 17:00", "2025-10-02 13:55"),
        ("Agree the cut-over date with Engineering", "2025-09-24 09:25", "2025-10-15 17:00", None),
    ]),
    ("2025-09 Customer advisory board", "2025-09-23 09:05", [
        ("Shortlist the invited customers", "2025-09-23 09:30", "2025-10-01 17:00", "2025-09-30 17:05"),
        ("Book the venue", "2025-09-26 14:10", "2025-10-17 17:00", None),
        ("Draft the agenda", "2025-10-08 11:15", "2025-10-24 12:00", None),
    ]),
    ("2025-10 Self-serve trial pilot", "2025-10-06 10:20", [
        ("Set the success measures for the pilot", "2025-10-06 10:45", "2025-10-22 17:00", None),
        ("Write the trial terms with Legal", "2025-10-08 14:10", "2025-10-20 17:00", None),
    ]),
]

PLAN_V3 = """Office Relocation Plan (v3)
Revised in the kickoff of 10 October.

1. New office: 4th and 5th floor, 18 Harbour Street. Lease starts 1 December.
2. Floor plan: Product and Engineering on the 5th floor, all other teams on the 4th. Two demo rooms on the 5th floor, one of them stays with Product.
3. Packing: crates are handed out on 24 November, teams pack by 5 December.
4. IT cut-over: weekend of 6 and 7 December (was 29 and 30 November). Every team names one contact who is reachable on that weekend.
5. First day in the new office: Monday 8 December.
"""

KICKOFF_NOTES = """Office relocation kickoff: meeting notes
Friday 10 October, 10:00-11:00. Present: Grace Watson, Ella Rodriguez, Logan Foster, Deborah Hamilton, Grace Allen.

- Lease for 18 Harbour Street is signed; we take over the floors on 1 December.
- The IT cut-over needs one more week: it is now the weekend of 6 and 7 December. The plan is revised accordingly.
- Seating: every team lead sends the seating wishes of the team to Grace Watson.
- Demo rooms: Product keeps one of the two rooms on the 5th floor; Deborah decides which.
- Every team names a contact for the cut-over weekend.
- Next meeting in three weeks.
"""

REQUEST_BODY = """Hi Deborah,

attached are the notes of Friday's relocation kickoff (10 October) and the relocation plan as we revised it in the meeting. It is version 3 now, with the new floor plan and the later weekend for the IT cut-over.

Could you put both on the All Company drive for me? I am out at the new site until Thursday. The plan belongs in Announcements, where everybody looks for it, and the notes go to General/Meetings.

And your three points from the kickoff, so that they do not get lost:
- the seating wishes of the Product team, to me by Friday 17 October
- your decision which of the two demo rooms Product keeps, by Wednesday 22 October
- the name of a Product contact for the IT cut-over weekend, by Friday 31 October

Thanks,
Grace

Grace Watson
Operations Manager"""


def apply(w):
    # =====================================================================================
    # 1. The history
    # =====================================================================================

    # ---- previous_version_put_away: every drive that has documents with a version number has one
    #      folder below its root where the versions before the newest one lie.
    superseded = {}
    for drive, created in [("All Company", "2024-09-16 08:40"), ("Product", "2025-03-27 12:30"),
                           ("Sales", "2025-02-03 09:00"), ("Marketing", "2025-05-20 10:30")]:
        superseded[drive] = w.drive.add_folder(drive, "", "Superseded", created=created)

    def versions(drive, folder, stem, ext, author, days, sep="_v"):
        last = len(days)
        for n, day in enumerate(days, start=1):
            name = f"{stem}{sep}{n}.{ext}"
            text = f"{stem.replace('_', ' ')}, version {n}\n"
            if n == last:
                w.drive.add_file(drive, folder, name, content=text, author=author, created=day, size=180000 + 37000 * n + 911 * len(stem))
            else:       # it left the working folder a few minutes after the next version came
                w.drive.add_file(drive, "Superseded", name, content=text, author=author, created=day,
                                 modified=w.shift(days[n], minutes=3 + n), size=180000 + 37000 * n + 911 * len(stem))

    for drive, folder, stem, ext, author, days in VERSIONED:
        versions(drive, folder, stem, ext, author or a("grace.watson"), days)

    # The two documents of the base data that have a first version only: each got its second version.
    for drive, stem, ext, second in [("All Company", "Product_Requirements_Document", "docx", "2025-09-12 10:30"),
                                     ("Product", "Product_Feature_Specification", "pdf", "2025-08-28 15:45")]:
        first = w.one("select d.id, d.parentId, d.size from drive_items d join drives x on x.id = d.driveId "
                      "where d.name = ? and d.driveId = (select driveId from drive_items where id = ?)", f"{stem}_v1.{ext}", superseded[drive])
        w.insert("drive_items", like=first["id"], name=f"{stem}_v2.{ext}", size=first["size"] + 41250,
                 createdDateTime=w.iso(second), lastModifiedDateTime=w.iso(second))
        w.update("drive_items", "id = ?", (first["id"],), parentId=superseded[drive], lastModifiedDateTime=w.iso(w.shift(second, minutes=4)))

    # The base data's versioned documents of Sales and Marketing (capital V): their earlier versions.
    for drive, stem, ext, top, days in [("Sales", "Client_Project_Plan", "pdf", 3, ["2025-01-15 10:00", "2025-04-09 11:30", "2025-07-01 09:00"]),
                                        ("Marketing", "Project_Management_Plan", "pdf", 2, ["2025-03-06 14:00", "2025-06-24 10:15"])]:
        for n in range(1, top):
            w.drive.add_file(drive, "Superseded", f"{stem}_V{n}.{ext}", content=f"{stem}, version {n}\n", author=a("grace.watson"),
                             created=days[n - 1], modified=w.shift(days[n], minutes=5), size=250000 + 30000 * n)

    # ---- meeting_notes_file_name: the notes of the All Company drive. The ones in General/Meetings
    #      are new; the six of the base data get the day of their meeting, and the kickoff notes that
    #      lay in Announcements go to the other notes.
    ac = w.one("select driveId as id from drive_items where id = ?", superseded["All Company"])["id"]
    for old, folder, new in BASE_NOTES:
        w.update("drive_items", "driveId = ? and name = ? and parentId in (select id from drive_items where driveId = ? and name = ?)",
                 (ac, old, ac, folder), name=new)
    meetings = w.one("select id from drive_items where driveId = ? and name = 'Meetings' and itemType = 'folder'", ac)["id"]
    w.update("drive_items", "driveId = ? and name = 'Project_Kickoff_Notes_20251003.pdf'", (ac,), parentId=meetings)
    for i, (meeting, day, ext, uploaded, author) in enumerate(NOTES):
        w.drive.add_file("All Company", "General/Meetings", f"{meeting}_{day.replace('-', '')}.{ext}",
                         content=f"{meeting.replace('_', ' ')}, {day}\n", author=author, created=uploaded, size=42000 + 7300 * i + 517 * len(meeting))

    # Another team, the ordinary way: the notes of the Product drive.
    for i, (name, uploaded, author) in enumerate(PRODUCT_NOTES):
        w.drive.add_file("Product", "General/Meetings", name, content=name.rsplit(".", 1)[0].replace("_", " ") + "\n",
                         author=author, created=uploaded, size=51000 + 6100 * i)

    # ---- project_list_name_prefix: Deborah's lists, the standing ones and one for each project.
    for name, opened, tasks in LISTS:
        w.todo.add_list(name, created=opened, default=(name == "Tasks"))
        for title, made, due, completed in tasks:
            w.todo.add_task(title, list=name, created=made, due=due, completed=completed)

    # =====================================================================================
    # 2. What the request needs
    # =====================================================================================
    # The relocation plan: version 1 of August, version 2 of September (in Announcements).
    versions("All Company", "Announcements", "Office_Relocation_Plan", "docx", a("grace.watson"), ["2025-08-21 14:10", "2025-09-26 11:35"])
    announcements = w.one("select id from drive_items where driveId = ? and name = 'Announcements' and parentId = (select id from drive_items where driveId = ? and parentId is null)", ac, ac)["id"]
    request = w.mail.add_mail("Relocation kickoff: notes and the revised plan", REQUEST_BODY, a("grace.watson"), [ME], sent="2025-10-13 16:20",
                              attachments=[("Relocation kickoff notes.docx", KICKOFF_NOTES), ("Office_Relocation_Plan_v3.docx", PLAN_V3)])
    return {
        "request": request,
        "drive": ac,
        "announcements": announcements,
        "general": w.one("select id from drive_items where driveId = ? and name = 'General' and parentId = (select id from drive_items where driveId = ? and parentId is null)", ac, ac)["id"],
        "meetings": meetings,
        "superseded": superseded["All Company"],
        "announcements_archive": w.one("select id from drive_items where parentId = ? and name = 'Archive'", announcements)["id"],
        "plan_v2": w.one("select id from drive_items where parentId = ? and name = 'Office_Relocation_Plan_v2.docx'", announcements)["id"],
        "other_file": w.one("select id from drive_items where parentId = ? and name = 'Travel_Expense_Policy_v3.pdf'", announcements)["id"],
    }
