"""World of t034: the All Company drive (pictures, documents with version numbers), Deborah's
to-do lists, and Caleb Cooper's kickoff mail for the brand refresh."""

ME = "deborah.hamilton@cultivacore.com"
CALEB = "caleb.cooper@cultivacore.com"
ELLA = "ella.rodriguez@cultivacore.com"
OLIVIA = "olivia.anderson@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"
LISA_W = "lisa.white@cultivacore.com"
OWEN = "owen.walker@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
ARIA = "aria.cooper@cultivacore.com"
LUCAS = "lucas.wilson@cultivacore.com"
RICHARD = "richard.bennett@cultivacore.com"

# Documents with a version number in the All Company drive:
# (working folder, stem, extension, author, [the time each version was made], size)
DOCUMENTS = (
    ("Announcements", "Brand_Refresh_Rollout_Plan", "docx", CALEB, ["2025-09-08 11:20", "2025-09-29 09:40"], 58210),
    ("Announcements", "Office_Reopening_Plan", "docx", ELLA, ["2025-06-11 10:05", "2025-08-05 15:30", "2025-09-17 14:10"], 77410),
    ("Announcements", "Parental_Leave_Guide", "pdf", OLIVIA, ["2025-07-14 09:00", "2025-08-27 11:05"], 241870),
    ("Announcements", "Expense_Policy", "pdf", WILLIAM, ["2025-03-03 13:10", "2025-05-19 10:45", "2025-09-04 16:20"], 132406),
    ("wins", "Customer_Story_Deck", "pptx", LISA_W, ["2025-08-12 15:00", "2025-10-02 15:50"], 3120554),
    ("System Announcements", "Maintenance_Window_Policy", "pdf", LOGAN, ["2025-05-06 08:30", "2025-08-19 12:15"], 96310),
)

# Pictures of the last weeks, and on the same days other files of the same people.
PICTURES = (
    ("screenshot_418230.png", CALEB, "2025-09-29 10:02", 164220),
    ("image_207714.jpg", ELLA, "2025-09-17 14:25", 1288315),
    ("screenshot_630951.png", OLIVIA, "2025-08-27 11:18", 98144),
    ("image_318865.jpg", WILLIAM, "2025-09-04 16:41", 902377),
    ("image_552083.jpg", LISA_W, "2025-10-02 16:05", 1730662),
    ("screenshot_771406.png", OWEN, "2025-10-08 09:30", 141907),
)
OTHER_FILES = (
    ("random", "Vendor_Contact_List.xlsx", OWEN, "2025-10-08 09:12", 38415),
    ("Announcements", "Town_Hall_Questions.csv", ELLA, "2025-09-17 14:31", 6120),
)

# Deborah's to-do lists: (name, created, [(title, created, due, completed, important)])
STANDING = [
    ("Errands", "2024-10-01 08:40", [
        ("Pick up the dry cleaning", "2025-10-06 18:10", None, None, False),
        ("Renew the parking permit", "2025-09-22 08:15", "2025-10-31 17:00", None, False),
        ("Buy a birthday present for Mum", "2025-08-28 19:30", "2025-09-12 17:00", "2025-09-11 20:05", False),
    ]),
    ("Reading", "2025-01-06 08:30", [
        ("Inspired, chapters 7 to 10", "2025-03-11 19:20", None, "2025-04-02 20:05", False),
        ("Annual SaaS benchmarks report", "2025-06-24 12:10", None, None, False),
        ("Escaping the Build Trap", "2025-10-07 18:30", None, None, False),
    ]),
]

PROJECTS = [
    ("Q4-24 Partner portal pilot", "2024-11-05 10:15", [
        ("Pick the three pilot partners", "2024-11-05 10:30", "2024-11-15 17:00", "2024-11-14 16:20", True),
        ("Write the pilot FAQ", "2024-11-12 14:05", "2024-12-06 17:00", "2024-12-05 11:40", False),
        ("Collect pilot feedback", "2024-12-09 09:20", "2025-01-17 17:00", "2025-01-20 10:00", False),
    ]),
    ("Q1-25 Pricing page refresh", "2025-01-20 09:10", [
        ("Collect the plan comparison tables from Sales", "2025-01-20 09:25", "2025-01-31 17:00", "2025-01-30 15:02", False),
        ("Agree the new tier names with Finance", "2025-01-22 13:40", "2025-02-14 17:00", "2025-02-13 10:11", True),
        ("Sign off the page copy", "2025-02-03 08:55", "2025-03-07 17:00", "2025-03-06 16:30", False),
    ]),
    ("Q2-25 Mobile onboarding redesign", "2025-04-22 14:30", [
        ("Review the five onboarding screens with Design", "2025-04-22 14:45", "2025-05-02 17:00", "2025-05-02 12:20", False),
        ("Define the activation metric", "2025-04-28 10:15", "2025-05-16 17:00", "2025-05-15 09:00", True),
        ("Plan the A/B test with Engineering", "2025-05-20 16:05", "2025-06-06 17:00", "2025-06-09 14:40", False),
        ("Write the release note", "2025-06-10 09:35", "2025-06-27 17:00", "2025-06-26 11:15", False),
    ]),
    ("Q2-25 Usage analytics rollout", "2025-06-09 08:45", [
        ("Freeze the list of tracked events", "2025-06-09 09:05", "2025-06-20 17:00", "2025-06-19 17:10", False),
        ("Brief the account managers", "2025-06-16 11:50", "2025-07-04 17:00", "2025-07-03 13:30", False),
    ]),
    ("Q3-25 Admin console migration", "2025-08-18 15:40", [
        ("Line up six admin interviews", "2025-08-18 16:00", "2025-08-29 17:00", "2025-08-28 11:35", False),
        ("Map the permission gaps", "2025-08-25 10:30", "2025-09-19 17:00", "2025-09-22 10:00", False),
        ("Decide the cut-over date", "2025-09-23 09:45", "2025-10-17 17:00", None, True),
        ("Write the migration guide for admins", "2025-10-01 14:10", "2025-11-07 17:00", None, False),
    ]),
    ("Q4-25 Roadmap offsite prep", "2025-10-02 09:30", [
        ("Book the room and catering", "2025-10-02 09:50", "2025-10-10 17:00", "2025-10-09 15:15", False),
        ("Collect the theme proposals from the leads", "2025-10-03 13:25", "2025-10-22 17:00", None, False),
        ("Draft the agenda", "2025-10-08 10:40", "2025-10-28 17:00", None, True),
    ]),
]

INBOX_TASKS = [
    ("Renew the conference pass", "2025-08-12 09:00", "2025-08-29 17:00", "2025-08-27 10:10", False),
    ("Send feedback on Evelyn's PRD draft", "2025-09-17 14:20", "2025-09-24 17:00", "2025-09-23 16:00", False),
    ("Submit September expenses", "2025-10-01 09:05", "2025-10-10 17:00", "2025-10-08 11:30", False),
    ("Reply to the customer advisory board invitation", "2025-10-09 16:45", "2025-10-16 17:00", None, True),
]

PLAN_TEXT = """Brand Refresh Rollout Plan

Changed at the kickoff of 13 October.

Go-live: Monday 1 December, all channels at once.
Wave 1 (by 24 October): slide and document templates, mail signatures.
Wave 2 (by 21 November): product screens, help center, office signage.
Wave 3 (1 December): website, social profiles, press note.
Owners: Marketing (Caleb Cooper), Product (Deborah Hamilton), Operations (Daniel Hall).
"""

SCREENSHOT_TEXT = "PNG screenshot of the login screen with the new logo and colours, mock-up of 13 October (placeholder image data)\n"

MAIL = """Hi Deborah,

thanks for joining the brand refresh core group. The new logo and colours go live across the company on Monday 1 December, and we kicked the work off this morning.

I am travelling until Thursday, so could you put the two attached files on the All Company drive for me?
- The screenshot of the login screen with the new logo, so that everybody can see what is coming. It should go into Announcements.
- The rollout plan with today's changes, now v3. It belongs in Announcements as well; that is where the plan has been since we started.

Who does what:

Deborah
- Review the new logo on the in-app mock-ups and send me your comments, by Friday 24 October.
- Send me the list of product screens and emails that still show the old logo, by Friday 31 October.
- Update the product screenshots in the help center, by Friday 21 November.

Dorothy
- Roll out the new slide template, by Wednesday 22 October.

Daniel
- Replace the signage in the office, by Friday 14 November.

Thanks a lot,
Caleb
"""


def add_tasks(w, list_name, tasks):
    for title, created, due, completed, important in tasks:
        w.todo.add_task(title, list=list_name, created=created, due=due, completed=completed, important=important)


def apply(w):
    def folder(drive, path):
        fid = w.one("select id from drive_items where driveId = ? and parentId is null", drive)["id"]
        for part in [p for p in path.split("/") if p]:
            fid = w.one("select id from drive_items where parentId = ? and name = ? and itemType = 'folder'", fid, part)["id"]
        return fid

    company_root = folder(9, "")

    # ---- 1. The history ---------------------------------------------------------------------

    # All Company: every picture of the drive lies in the folder Media below the root.
    media = w.drive.add_folder("All Company", "", "Media", author=CALEB, created="2025-03-10 09:20")
    taken = set()
    for p in w.q("select id, name from drive_items where driveId = 9 and itemType = 'file' and mimeType like 'image/%' "
                 "and deletedDateTime is null order by id"):
        name = p["name"]
        if name in taken:               # pictures of the same name from different folders
            name = f"screenshot_{(p['id'] * 7919) % 900000 + 100000}.png"
        taken.add(name)
        w.update("drive_items", "id = ?", (p["id"],), parentId=media, name=name)
    pictures = {}
    for name, author, day, size in PICTURES:
        pictures[name] = w.drive.add_file("All Company", "Media", name, content="x", author=author, created=day, size=size)
    others = {}
    for place, name, author, day, size in OTHER_FILES:
        others[name] = w.drive.add_file("All Company", place, name, content="x", author=author, created=day, size=size)

    # All Company: one version of each document in its working folder, the earlier ones in the Archive of that folder.
    ids = {}
    for place, stem, ext, author, days, size in DOCUMENTS:
        for n, day in enumerate(days, 1):
            name = f"{stem}_v{n}.{ext}"
            if n == len(days):
                ids[name] = w.drive.add_file("All Company", place, name, content="x", author=author, created=day,
                                             size=size + 1873 * n)
            else:
                later = w.shift(days[n], minutes=3 + 4 * n)
                ids[name] = w.drive.add_file("All Company", f"{place}/Archive", name, content="x", author=author, created=day,
                                             modified=later[:16].replace("T", " "), size=size + 1873 * n)

    # The objects of the rules' other values: a folder Images in Announcements (no pictures in it),
    # and a folder below the root for papers that were replaced (no versions in it).
    images = w.drive.add_folder("All Company", "Announcements", "Images", author=ARIA, created="2025-04-14 10:40")
    w.drive.add_file("All Company", "Announcements/Images", "Image_Usage_Rights.pdf", content="x", author=CALEB,
                     created="2025-04-14 10:52", size=184330)
    w.drive.add_file("All Company", "Announcements/Images", "Icon_Library.zip", content="x", mime="application/zip",
                     author=ARIA, created="2025-06-03 15:27", size=6210448)
    superseded = w.drive.add_folder("All Company", "", "Superseded", author=GRACE, created="2025-01-09 09:30")
    w.drive.add_file("All Company", "Superseded", "Travel_Policy_2023.pdf", content="x", author=GRACE,
                     created="2025-01-09 09:34", size=210455)
    w.drive.add_file("All Company", "Superseded", "Office_Phone_List_2024.xlsx", content="x", author=GRACE,
                     created="2025-01-21 13:12", size=45412)

    # Product (another team): a picture and two versions of one paper lie next to each other in the root.
    product_photo = w.drive.add_file("Product", "", "Team_Offsite_Group_Photo.jpg", content="x", author=RICHARD,
                                     created="2025-06-26 17:45", size=2841093)
    vision_v1 = w.drive.add_file("Product", "", "Product_Vision_v1.pdf", content="x", author=LUCAS,
                                 created="2025-03-12 11:05", size=318204)
    vision_v2 = w.drive.add_file("Product", "", "Product_Vision_v2.pdf", content="x", author=LUCAS,
                                 created="2025-07-21 15:40", size=342977)

    # Deborah's to-do lists: the default list, standing lists, and one list for each project she took on.
    w.todo.add_list("Tasks", created="2024-10-01 08:20", default=True)
    add_tasks(w, "Tasks", INBOX_TASKS)
    for name, created, tasks in STANDING + PROJECTS:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)
    w.todo.add_list("Someday", created="2025-02-17 21:05")
    add_tasks(w, "Someday", [("Learn basic SQL window functions", "2025-02-17 21:10", None, None, False)])

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("Brand refresh: kickoff, files and owners", MAIL, CALEB, [ME],
                              cc=["dorothy.bryant@cultivacore.com", "daniel.hall@cultivacore.com"],
                              sent="2025-10-13 16:05",
                              attachments=[("login_screen_new_logo.png", SCREENSHOT_TEXT),
                                           ("Brand_Refresh_Rollout_Plan_v3.docx", PLAN_TEXT)])
    w.update("attachments", "source = 'email' and sourceId = ? and name = 'login_screen_new_logo.png'", (request,),
             contentType="image/png")

    return {"request": request, "root": company_root, "media": media, "superseded": superseded,
            "announcements": folder(9, "Announcements"), "announcements_archive": folder(9, "Announcements/Archive"),
            "announcements_images": images, "wins_archive": folder(9, "wins/Archive"),
            "general": folder(9, "General"),
            "plan_v2": ids["Brand_Refresh_Rollout_Plan_v2.docx"], "plan_v1": ids["Brand_Refresh_Rollout_Plan_v1.docx"],
            "office_v1": ids["Office_Reopening_Plan_v1.docx"], "office_v2": ids["Office_Reopening_Plan_v2.docx"],
            "expense_v2": ids["Expense_Policy_v2.pdf"], "leave_v1": ids["Parental_Leave_Guide_v1.pdf"],
            "office_v3": ids["Office_Reopening_Plan_v3.docx"], "leave_v2": ids["Parental_Leave_Guide_v2.pdf"],
            "pic_a": pictures["screenshot_418230.png"], "pic_b": pictures["image_207714.jpg"],
            "pic_c": pictures["screenshot_630951.png"],
            "town_hall": others["Town_Hall_Questions.csv"],
            "product_photo": product_photo, "vision_v1": vision_v1, "vision_v2": vision_v2}
