"""World of t034: the All Company drive with its pictures in one place and the earlier versions of its
documents put away, the Product drive done the ordinary way, Deborah's to-do lists, and Lucas Wilson's
kickoff mail for the partner portal launch."""

ME = "deborah.hamilton@cultivacore.com"
LUCAS = "lucas.wilson@cultivacore.com"
GABRIEL = "gabriel.lopez@cultivacore.com"
EMILY = "emily.bailey@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"
MADISON = "madison.gomez@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
CALEB = "caleb.cooper@cultivacore.com"
OLIVIA = "olivia.anderson@cultivacore.com"
OWEN = "owen.walker@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
ELLA = "ella.rodriguez@cultivacore.com"
JACOB = "jacob.levy@cultivacore.com"

# Pictures that people of every team put on the All Company drive in the last weeks:
# (file, author, uploaded, size). They lie in Media, below the root.
COMPANY_PICTURES = (
    ("screenshot_318604.png", GRACE, "2025-08-27 10:14", 154210),
    ("image_772051.jpg", CALEB, "2025-09-09 15:37", 1284410),
    ("screenshot_406192.png", OLIVIA, "2025-09-24 09:02", 98322),
    ("image_239847.jpg", OWEN, "2025-10-02 13:48", 2210875),
    ("screenshot_559310.png", JACOB, "2025-10-08 16:21", 121907),
)
# Documents of the same people and weeks, in the working folders themselves: (team, folder, file, author, uploaded, size)
COMPANY_DOCUMENTS = (
    ("All Company", "General/Resources", "Visitor_Registration_Form.pdf", GRACE, "2025-08-27 10:09", 210554),
    ("All Company", "General/Resources", "Brand_Tone_Of_Voice.docx", CALEB, "2025-09-09 15:31", 66120),
    ("All Company", "General/Resources", "Parental_Leave_Overview.pdf", OLIVIA, "2025-09-24 08:55", 184003),
    ("All Company", "General/Resources", "Support_Escalation_Contacts.csv", JACOB, "2025-10-08 16:15", 4210),
    ("All Company", "Announcements/Documents", "Parking_Changes_October.docx", OWEN, "2025-10-02 13:40", 38711),
)

# Documents with a version number: (team, working folder, stem, extension, author, [the day each version was made], size).
# All Company keeps the newest one in the working folder and the earlier ones in the Archive folder of that folder;
# Product keeps all of them side by side.
VERSIONED = (
    ("All Company", "General/Resources", "Expense_Policy_Guide", "pdf", DAVID,
     ["2025-03-04 09:20", "2025-06-10 14:05", "2025-09-16 11:42"], 412330),
    ("All Company", "General/Resources", "Travel_Booking_Guide", "docx", ELLA, ["2025-05-21 10:12", "2025-08-19 16:30"], 81244),
    ("All Company", "General/Resources", "IT_Security_Checklist", "xlsx", OWEN,
     ["2025-02-11 08:45", "2025-05-27 13:10", "2025-07-29 09:55", "2025-10-06 15:18"], 52610),
    ("All Company", "Announcements", "Office_Relocation_Plan", "docx", GRACE,
     ["2025-06-30 11:05", "2025-09-02 10:48"], 129870),
    ("Product", "ship-it", "Launch_Checklist", "xlsx", EMILY, ["2025-07-15 09:26", "2025-08-26 11:58", "2025-10-07 14:02"], 39870),
    ("Product", "ship-it", "Release_Readiness_Review", "pdf", OLIVER, ["2025-08-12 10:30", "2025-09-30 16:12"], 188420),
)

# Pictures in ship-it of the Product drive, next to its documents: (file, author, uploaded, size)
PRODUCT_PICTURES = (
    ("screenshot_664120.png", MADISON, "2025-08-28 11:20", 133098),
    ("image_480335.jpg", EMILY, "2025-09-18 10:05", 1677302),
    ("screenshot_905517.png", OLIVER, "2025-10-07 14:10", 140511),
)

# Deborah's to-do lists. (list name, created, [(title, created, due, completed, important)])
PROJECT_LISTS = [
    ("Q1-25 Pricing page refresh", "2025-01-20 09:10", [
        ("Collect the plan comparison tables from Sales", "2025-01-20 09:25", "2025-01-31 17:00", "2025-01-30 15:02", False),
        ("Agree the new tier names with Finance", "2025-01-22 13:40", "2025-02-14 17:00", "2025-02-13 10:11", True),
        ("Sign off the page copy", "2025-02-03 08:55", "2025-03-07 17:00", "2025-03-06 16:30", False),
    ]),
    ("Q2-25 Usage analytics beta", "2025-04-08 14:30", [
        ("Shortlist the beta customers", "2025-04-08 14:50", "2025-04-18 17:00", "2025-04-17 12:20", True),
        ("Write the beta terms with Legal", "2025-04-10 10:15", "2025-05-02 17:00", "2025-05-05 09:00", False),
        ("Gather feedback from the first three customers", "2025-05-27 09:35", "2025-07-11 17:00", "2025-07-10 11:15", False),
        ("Decide on general availability", "2025-06-16 13:20", "2025-07-25 17:00", None, True),
    ]),
    ("Q2-25 Admin console redesign", "2025-05-19 08:45", [
        ("Freeze the list of admin pain points", "2025-05-19 09:05", "2025-05-30 17:00", "2025-05-29 17:10", False),
        ("Review the clickable prototype", "2025-06-04 11:50", "2025-06-20 17:00", "2025-06-20 13:30", False),
    ]),
    ("Q3-25 Notification settings rollout", "2025-07-07 10:20", [
        ("Confirm the rollout waves with Engineering", "2025-07-07 10:40", "2025-07-18 17:00", "2025-07-16 09:25", True),
        ("Draft the release note", "2025-07-14 14:15", "2025-08-01 17:00", "2025-07-31 16:45", False),
        ("Check opt-out numbers after wave one", "2025-08-05 09:10", "2025-08-22 17:00", "2025-08-25 08:50", False),
    ]),
    ("Q3-25 SSO migration", "2025-08-25 15:40", [
        ("Line up the pilot customers for SSO", "2025-08-25 16:00", "2025-09-05 17:00", "2025-09-04 11:35", False),
        ("Write the migration guide for admins", "2025-09-08 10:30", "2025-10-17 17:00", None, True),
        ("Agree the cut-over date with Support", "2025-10-01 14:10", "2025-10-31 17:00", None, False),
    ]),
    ("Q4-25 Roadmap offsite prep", "2025-10-02 09:30", [
        ("Book the room and catering", "2025-10-02 09:50", "2025-10-10 17:00", "2025-10-09 15:15", False),
        ("Collect the theme proposals from the leads", "2025-10-03 13:25", "2025-10-22 17:00", None, False),
        ("Draft the agenda", "2025-10-08 10:40", "2025-10-28 17:00", None, True),
    ]),
]
STANDING_LISTS = [
    ("Reading", "2025-01-06 08:30", [
        ("Continuous Discovery Habits", "2025-03-11 19:20", None, "2025-04-02 20:05", False),
        ("Annual SaaS benchmarks report", "2025-06-24 12:10", None, None, False),
        ("Article on partner ecosystems that Lucas sent", "2025-09-15 08:40", None, None, False),
    ]),
    ("Errands", "2025-02-03 18:05", [
        ("Renew the parking permit", "2025-02-03 18:10", "2025-02-28 17:00", "2025-02-25 08:30", False),
        ("Pick up the framed prints", "2025-09-29 17:45", None, None, False),
    ]),
]
INBOX_TASKS = [
    ("Renew the conference pass", "2025-08-12 09:00", "2025-08-29 17:00", "2025-08-27 10:10", False),
    ("Send feedback on Evelyn's PRD draft", "2025-09-17 14:20", "2025-09-24 17:00", "2025-09-23 16:00", False),
    ("Submit September expenses", "2025-10-01 09:05", "2025-10-10 17:00", "2025-10-08 11:30", False),
    ("Reply to the customer advisory board invitation", "2025-10-09 16:45", "2025-10-16 17:00", None, True),
]

FAQ_TEXT = """Partner Portal launch: questions and answers (v2)

What is the Partner Portal? One place where our partners register deals, download sales material and open support cases.
When does it go live? Tuesday 18 November, for all partners at once.
Who can log in? Every partner company with a signed agreement; each gets two admin accounts.
What happens to the old partner pages? They stay readable until the end of the year and then point to the portal.
Where do partners get help? Customer Service answers portal questions from the first day (answers reviewed by Jacob Levy).
"""

PORTAL_SHOT = "PNG screenshot of the new Partner Portal home page (placeholder image data)\n"
DASHBOARD_SHOT = "PNG screenshot of the partner portal launch dashboard in the release tool (placeholder image data)\n"

REQUEST = """Hi Deborah,

thanks again for taking the partner portal launch. We kicked it off this afternoon; go-live stays Tuesday 18 November. Three files are attached, could you put them on the drives?

1. Partner_Portal_Launch_FAQ_v2.docx: the FAQ with the answers from Customer Service. It goes into General > Resources on the All Company drive, where v1 of the FAQ is, so that everybody answers partners the same way.
2. portal_home.png: the screenshot of the new home page. Also General > Resources on the All Company drive, so that people can see what is coming.
3. launch_dashboard.png: the screenshot of our launch dashboard. That one is for us only: ship-it on the Product drive.

Who does what until go-live:

Deborah
- Sign off the FAQ answers with Customer Service, by Friday 24 October.
- Brief the account managers on the portal, by Thursday 6 November.
- Write the launch announcement for the partner newsletter, by Monday 17 November.

Gabriel
- Create the test accounts for the five pilot partners, by Friday 31 October.

I will keep the launch plan and the budget.

Best,
Lucas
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

    company, product = 9, 2

    # ---- 1. The history ---------------------------------------------------------------------

    # All Company: every picture lies in Media below the root of the drive, whatever folder it was put for.
    media = w.drive.add_folder("All Company", "", "Media", author=GRACE, created="2025-02-17 09:40")
    pictures = w.q("select d.id, d.name, p.name as folder from drive_items d join drive_items p on p.id = d.parentId "
                   "where d.driveId = ? and d.itemType = 'file' and d.mimeType like 'image/%' order by d.id", company)
    taken = set()
    for p in pictures:
        name = p["name"]
        stem, ext = name.rsplit(".", 1)
        k = 1
        while name in taken:   # the same picture name was used in several folders
            k += 1
            name = f"{stem}_{k}.{ext}"
        taken.add(name)
        w.update("drive_items", "id = ?", (p["id"],), parentId=media, name=name)
    company_pics = {}
    for name, author, day, size in COMPANY_PICTURES:
        company_pics[name] = w.drive.add_file("All Company", "Media", name, content="x", author=author, created=day, size=size)
    docs = {}
    for team, place, name, author, day, size in COMPANY_DOCUMENTS:
        docs[name] = w.drive.add_file(team, place, name, content="x", author=author, created=day, size=size)

    # Pictures in the Product drive lie next to the documents of their folder.
    product_pics = {}
    for name, author, day, size in PRODUCT_PICTURES:
        product_pics[name] = w.drive.add_file("Product", "ship-it", name, content="x", author=author, created=day, size=size)

    # Documents with a version number.
    resources_archive = w.drive.add_folder("All Company", "General/Resources", "Archive", author=OWEN, created="2025-02-11 08:40")
    versions = {}
    for team, place, stem, ext, author, days, size in VERSIONED:
        for n, day in enumerate(days, 1):
            name = f"{stem}_v{n}.{ext}"
            if n == len(days) or team == "Product":
                versions[name] = w.drive.add_file(team, place, name, content="x", author=author, created=day, size=size + 1873 * n)
            else:
                archive = place + "/Archive"
                later = w.iso(w.shift(days[n].replace(" ", "T") + ":00Z", minutes=5 + 2 * n))
                versions[name] = w.drive.add_file(team, archive, name, content="x", author=author, created=day,
                                                  modified=later[:16].replace("T", " "), size=size + 1873 * n)

    # Other folders of the All Company drive: artwork sources in Resources, and papers of past years that were replaced.
    w.drive.add_folder("All Company", "General/Resources", "Images", author=CALEB, created="2025-03-12 11:15")
    w.drive.add_file("All Company", "General/Resources/Images", "Company_Logo_Source.ai", content="x", mime="application/postscript",
                     author=CALEB, created="2025-03-12 11:18", size=2841120)
    w.drive.add_file("All Company", "General/Resources/Images", "Slide_Icon_Set.sketch", content="x", mime="application/octet-stream",
                     author=CALEB, created="2025-06-03 15:02", size=5120334)
    superseded = w.drive.add_folder("All Company", "", "Superseded", author=OLIVIA, created="2025-01-08 10:20")
    w.drive.add_file("All Company", "Superseded", "Org_Chart_2024.pdf", content="x", author=OLIVIA, created="2025-01-08 10:24", size=288140)
    w.drive.add_file("All Company", "Superseded", "Holiday_Calendar_2024.pdf", content="x", author=GRACE, created="2025-01-15 14:51", size=96230)

    # Deborah's to-do lists: the default list, her standing lists, and one list for each project of the year.
    w.todo.add_list("Tasks", created="2025-01-06 08:20", default=True)
    add_tasks(w, "Tasks", INBOX_TASKS)
    for name, created, tasks in STANDING_LISTS:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)
    for name, created, tasks in PROJECT_LISTS:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)

    # ---- 2. What the request needs ------------------------------------------------------------
    faq_v1 = w.drive.add_file("All Company", "General/Resources", "Partner_Portal_Launch_FAQ_v1.docx", content="x", author=LUCAS,
                              created="2025-09-26 11:34", size=24518)
    request = w.mail.add_mail("Partner portal launch: kickoff, files and owners", REQUEST, LUCAS, [ME], cc=[GABRIEL],
                              sent="2025-10-13 16:05",
                              attachments=[("Partner_Portal_Launch_FAQ_v2.docx", FAQ_TEXT),
                                           ("portal_home.png", PORTAL_SHOT),
                                           ("launch_dashboard.png", DASHBOARD_SHOT)])
    w.update("attachments", "source = 'email' and sourceId = ? and name like '%.png'", (request,), contentType="image/png")

    return {"request": request, "media": media, "superseded": superseded,
            "company_general": folder(company, "General"), "resources": folder(company, "General/Resources"),
            "resources_archive": resources_archive, "resources_images": folder(company, "General/Resources/Images"),
            "company_root": folder(company, ""), "shipit": folder(product, "ship-it"),
            "shipit_archive": folder(product, "ship-it/Archive"), "product_general": folder(product, "General"),
            "faq_v1": faq_v1,
            "pic_a": company_pics["screenshot_406192.png"], "pic_b": company_pics["image_239847.jpg"],
            "pic_c": company_pics["screenshot_559310.png"],
            "doc_a": docs["Parental_Leave_Overview.pdf"], "doc_b": docs["Support_Escalation_Contacts.csv"],
            "expense_v1": versions["Expense_Policy_Guide_v1.pdf"], "expense_v2": versions["Expense_Policy_Guide_v2.pdf"],
            "travel_v1": versions["Travel_Booking_Guide_v1.docx"], "security_v3": versions["IT_Security_Checklist_v3.xlsx"],
            "security_v4": versions["IT_Security_Checklist_v4.xlsx"],
            "checklist_v1": versions["Launch_Checklist_v1.xlsx"], "checklist_v2": versions["Launch_Checklist_v2.xlsx"],
            "ppic_a": product_pics["screenshot_664120.png"]}
