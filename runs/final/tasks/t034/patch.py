"""World of t034: the All Company drive with its pictures and its versioned documents, the Product
drive as it is, Deborah's to-do lists, and Caleb Cooper's mail about the customer portal relaunch."""

CALEB = "caleb.cooper@cultivacore.com"
ELIZABETH = "elizabeth.foster@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
OLIVIA = "olivia.anderson@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
ELLA = "ella.rodriguez@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"
AMELIA = "amelia.levy@cultivacore.com"

WORKING = "General/Stakeholder_Communications"

PLAN_TEXT = """Customer portal relaunch: plan (revised 10 October 2025)

Go-live: Monday 1 December 2025.

1. Scope at go-live: new start page, single sign-on, invoices and tickets in one place. The partner area follows in January.
2. Content: all help texts are rewritten by Marketing; the start page wording is signed off by Product.
3. Customers: mailing to all account owners two weeks before go-live; banner in the old portal from 17 November.
4. Support: briefing of the support team in the week before go-live; the old portal stays readable until the end of the year.
5. Go/no-go: review on Tuesday 25 November with Product, Engineering, Marketing and Customer Service.
"""

SCREENSHOT_TEXT = """PNG
Customer portal, new start page
Approved by the steering group on 10 October 2025
1440 x 900
"""

MAIL = """Hi Deborah,

the steering group signed off the revised plan for the customer portal relaunch on Friday. Go-live stays Monday 1 December. I am at the agency today and tomorrow, so could you take care of the filing for me?

1. The revised plan is attached (Customer_Portal_Relaunch_Plan_v2.docx). It belongs in the All Company drive, in General > Stakeholder_Communications, where the plan is kept.
2. Lucas asked that the Product team has the plan in its own drive as well: please put a copy into the planning folder of the Product drive.
3. The screenshot of the new start page that the steering group approved is attached too (portal_start_page.png). Please put it into General > Stakeholder_Communications of the All Company drive as well, so that everybody can see what we are building.

And this is who does what until go-live, as agreed on Friday:

Deborah
- Confirm the final feature scope for go-live with Engineering, by Wednesday 22 October.
- Sign off the wording of the new start page, by Friday 31 October.
- Run the go/no-go review on Tuesday 25 November.

Lisa
- Send the customer mailing to all account owners, by Friday 14 November.

Matthew
- Brief the support team on the new portal, by Friday 21 November.

I keep the plan up to date and talk to the agency. Tell me if one of the dates does not work for you.

Thanks,
Caleb
"""

# The pictures that come new into the drive: (name, author, created, size)
PHOTOS = [
    ("image_271904.jpg", GRACE, "2025-09-04 15:22", 2413380),
    ("image_271911.jpg", GRACE, "2025-09-04 15:23", 2198442),
    ("screenshot_640318.png", CALEB, "2025-09-30 11:08", 412907),
    ("image_583046.jpg", OLIVIA, "2025-10-02 17:41", 3104115),
    ("screenshot_907725.png", ELIZABETH, "2025-10-07 09:36", 288410),
    ("image_118562.jpg", ELLA, "2025-10-09 13:02", 1877203),
]
# People who uploaded the pictures that the drive has under several names already.
UPLOADERS = [CALEB, GRACE, ELIZABETH, OLIVIA, DAVID, ELLA]

# Documents with a version number: (folder, stem, extension, author, [the time each version was made], size)
VERSIONED = [
    (WORKING, "Stakeholder_Update_Deck", "pptx", ELIZABETH, ["2025-06-10 13:15", "2025-07-29 09:48", "2025-09-18 15:02"], 2204113),
    (WORKING, "Partner_Newsletter_Template", "docx", CALEB, ["2025-05-20 10:40", "2025-08-27 16:12"], 58120),
    ("General/Policies", "Travel_Expense_Policy", "pdf", DAVID, ["2025-03-04 08:55", "2025-08-26 10:10"], 318442),
    ("Announcements", "Office_Reopening_Plan", "docx", ELLA, ["2025-07-15 12:20", "2025-08-19 14:31", "2025-09-12 09:05"], 77410),
]

# Deborah's to-do lists: (name, created, [(title, created, due, completed, important)])
LISTS = [
    ("Reading", "2024-09-02 08:30", [
        ("Inspired, part two", "2025-02-11 19:20", None, "2025-03-20 20:05", False),
        ("Annual SaaS pricing survey", "2025-06-24 12:10", None, None, False),
        ("The article on self-service portals that Emily sent", "2025-09-15 08:40", None, None, False),
    ]),
    ("Q4-24 Help widget rollout", "2024-11-05 10:15", [
        ("Agree the rollout order with Customer Service", "2024-11-05 10:30", "2024-11-15 17:00", "2024-11-14 11:02", True),
        ("Write the in-app announcement", "2024-11-12 14:05", "2024-11-29 17:00", "2024-11-28 16:20", False),
        ("Review the first month of widget tickets", "2024-12-09 09:40", "2025-01-17 17:00", "2025-01-16 10:35", False),
    ]),
    ("Q1-25 Billing settings redesign", "2025-01-21 09:10", [
        ("Collect the open billing complaints from Support", "2025-01-21 09:25", "2025-01-31 17:00", "2025-01-30 15:02", False),
        ("Walk Finance through the new invoice settings", "2025-02-04 13:40", "2025-02-21 17:00", "2025-02-20 10:11", True),
        ("Sign off the final designs", "2025-02-25 08:55", "2025-03-14 17:00", "2025-03-13 16:30", False),
        ("Check the settings page on mobile", "2025-03-03 11:05", None, "2025-03-18 09:45", False),
    ]),
    ("Q1-25 SSO pilot", "2025-03-10 14:30", [
        ("Pick the five pilot customers", "2025-03-10 14:50", "2025-03-21 17:00", "2025-03-20 12:20", True),
        ("Write the setup guide with Engineering", "2025-03-17 10:15", "2025-04-11 17:00", "2025-04-14 09:00", False),
        ("Collect feedback from the pilot admins", "2025-04-22 16:05", "2025-05-16 17:00", "2025-05-15 14:40", False),
    ]),
    ("Q2-25 Mobile onboarding revamp", "2025-04-28 08:45", [
        ("Map the drop-off points of the current flow", "2025-04-28 09:05", "2025-05-09 17:00", "2025-05-08 17:10", False),
        ("Test the two new flows with ten users", "2025-05-19 15:30", "2025-06-13 17:00", "2025-06-12 10:05", False),
        ("Decide which flow ships", "2025-06-16 11:50", "2025-06-27 17:00", "2025-06-27 13:30", True),
    ]),
    ("Q3-25 Usage reports beta", "2025-07-08 10:20", [
        ("Confirm the beta customers with Sales", "2025-07-08 10:40", "2025-07-18 17:00", "2025-07-16 09:25", True),
        ("Draft the release note", "2025-07-21 14:15", "2025-08-08 17:00", "2025-08-07 16:45", False),
        ("Go through the beta feedback", "2025-08-18 09:10", "2025-09-05 17:00", "2025-09-08 08:50", False),
        ("Plan what goes into general availability", "2025-09-09 13:00", "2025-10-24 17:00", None, False),
    ]),
    ("Q3-25 Partner directory launch", "2025-09-01 15:40", [
        ("Line up the first twenty partner profiles", "2025-09-01 16:00", "2025-09-19 17:00", "2025-09-18 11:35", False),
        ("Agree the listing rules with Legal", "2025-09-08 10:30", "2025-09-26 17:00", "2025-09-29 10:00", False),
        ("Write the launch post", "2025-09-30 09:45", "2025-10-17 17:00", None, True),
        ("Check the directory search with real partner names", "2025-10-06 11:20", None, None, False),
    ]),
    ("Q4-25 Pricing experiment", "2025-10-06 09:30", [
        ("Fix the two price points with Finance", "2025-10-06 09:50", "2025-10-10 17:00", "2025-10-09 15:15", False),
        ("Set up the experiment groups", "2025-10-07 13:25", "2025-10-22 17:00", None, False),
        ("Write down what counts as a result", "2025-10-08 10:40", "2025-10-28 17:00", None, True),
    ]),
]

INBOX_TASKS = [
    ("Renew the conference pass", "2025-08-12 09:00", "2025-08-29 17:00", "2025-08-27 10:10", False),
    ("Send feedback on Evelyn's PRD draft", "2025-09-17 14:20", "2025-09-24 17:00", "2025-09-23 16:00", False),
    ("Submit September expenses", "2025-10-01 09:05", "2025-10-10 17:00", "2025-10-08 11:30", False),
    ("Reply to the customer advisory board invitation", "2025-10-09 16:45", "2025-10-16 17:00", None, True),
    ("Order a new laptop charger", "2025-10-13 10:00", None, None, False),
]


def author_columns(w, mail):
    u = w.one("select id, displayName from users where lower(email) = ?", mail)
    return dict(createdByUserId=str(u["id"]), createdByDisplayName=u["displayName"])


def add_tasks(w, list_name, tasks):
    for title, created, due, completed, important in tasks:
        w.todo.add_task(title, list=list_name, created=created, due=due, completed=completed, important=important)


def apply(w):
    # ---- 1. The history ---------------------------------------------------------------------
    drive = w.one("select d.id from drives d join teams t on t.id = d.teamId where t.displayName = 'All Company'")["id"]

    # The pictures of the All Company drive, in one place below the root.
    media = w.drive.add_folder("All Company", "", "Media", author=AMELIA, created="2025-02-03 09:00")
    taken = set()
    for n, f in enumerate(w.q("select id, name from drive_items where driveId = ? and itemType = 'file' "
                              "and mimeType like 'image/%' order by id", drive)):
        columns = dict(parentId=media)
        if f["name"] in taken:                       # a second picture of that name: it came in under the name of the upload
            columns["name"] = f"screenshot_{100000 + (f['id'] * 7919) % 899981}.png"
            columns.update(author_columns(w, UPLOADERS[n % len(UPLOADERS)]))
        taken.add(columns.get("name", f["name"]))
        w.update("drive_items", "id = ?", (f["id"],), **columns)
    for name, author, created, size in PHOTOS:
        w.drive.add_file("All Company", "Media", name, content="x", author=author, created=created, size=size)

    # Other files of the same people and days, in the folders they belong to.
    doc_faq = w.drive.add_file("All Company", WORKING, "Investor_FAQ.docx", content="x", author=ELIZABETH,
                               created="2025-10-07 09:31", size=48213)
    doc_contacts = w.drive.add_file("All Company", WORKING, "Stakeholder_Contact_List.xlsx", content="x", author=CALEB,
                                    created="2025-09-30 11:02", size=23977)
    w.drive.add_file("All Company", "wins", "Customer_Day_Recap.pdf", content="x", author=GRACE,
                     created="2025-09-04 15:40", size=611290)
    w.drive.add_file("All Company", "General", "Summer_Party_Budget.xlsx", content="x", author=OLIVIA,
                     created="2025-10-02 17:35", size=19044)

    # Two more folders: one below the root, one in the folder of the stakeholder documents.
    old_folder = w.drive.add_folder("All Company", "", "Previous_Versions", author=AMELIA, created="2024-01-15 09:20")
    w.drive.add_file("All Company", "Previous_Versions", "Company_Handbook_2023.pdf", content="x", author=AMELIA,
                     created="2024-01-15 09:24", size=1820455)
    w.drive.add_file("All Company", "Previous_Versions", "Org_Chart_2022.pdf", content="x", author=AMELIA,
                     created="2024-01-15 09:26", size=254120)
    images = w.drive.add_folder("All Company", WORKING, "Images", author=CALEB, created="2025-05-19 10:02")
    w.drive.add_file("All Company", WORKING + "/Images", "Image_Rights_Overview.xlsx", content="x", author=CALEB,
                     created="2025-05-19 10:06", size=31877)
    w.drive.add_file("All Company", WORKING + "/Images", "Photo_Release_Form.pdf", content="x", author=OLIVIA,
                     created="2025-06-03 14:48", size=120344)

    # Documents with a version number.
    archive = w.drive.add_folder("All Company", WORKING, "Archive", author=ELIZABETH, created="2025-05-19 09:50")
    policies_archive = w.drive.add_folder("All Company", "General/Policies", "Archive", author=DAVID, created="2025-03-04 08:50")
    old, newest = {}, {}
    for folder, stem, ext, author, days, size in VERSIONED:
        for n, day in enumerate(days, 1):
            name = f"{stem}_v{n}.{ext}"
            if n == len(days):
                newest[name] = w.drive.add_file("All Company", folder, name, content="x", author=author, created=day,
                                                size=size + 1873 * n)
            else:
                later = w.iso(w.shift(days[n].replace(" ", "T") + ":00Z", minutes=3 + 2 * n))
                old[name] = w.drive.add_file("All Company", folder + "/Archive", name, content="x", author=author, created=day,
                                             modified=later[:16].replace("T", " "), size=size + 1873 * n)
    # and in Product
    pricing = {}
    for n, day in enumerate(["2025-06-17 10:00", "2025-08-12 14:20", "2025-10-01 09:10"], 1):
        pricing[n] = w.drive.add_file("Product", "planning", f"Pricing_Model_v{n}.xlsx", content="x", author=OLIVER,
                                      created=day, size=88120 + 2113 * n)

    # Deborah's to-do lists.
    w.todo.add_list("Tasks", created="2024-09-02 08:20", default=True)
    add_tasks(w, "Tasks", INBOX_TASKS)
    for name, created, tasks in LISTS:
        w.todo.add_list(name, created=created)
        add_tasks(w, name, tasks)

    # ---- 2. What the request needs -------------------------------------------------------------
    plan_v1 = w.drive.add_file("All Company", WORKING, "Customer_Portal_Relaunch_Plan_v1.docx", content="x", author=CALEB,
                               created="2025-09-24 16:35", size=64982)
    request = w.mail.add_mail(
        "Customer portal relaunch: revised plan, start page screenshot, who does what", MAIL,
        sender=CALEB, to=["deborah.hamilton@cultivacore.com"],
        cc=["lisa.white@cultivacore.com", "matthew.kelly@cultivacore.com"],
        sent="2025-10-13 08:40",
        attachments=[("Customer_Portal_Relaunch_Plan_v2.docx", PLAN_TEXT), ("portal_start_page.png", SCREENSHOT_TEXT)])

    one = lambda sql, *p: w.one(sql, *p)["id"]
    root = one("select id from drive_items where driveId = ? and parentId is null", drive)
    general = one("select id from drive_items where parentId = ? and name = 'General'", root)
    working = one("select id from drive_items where parentId = ? and name = 'Stakeholder_Communications'", general)
    planning = one("select i.id from drive_items i join drives d on d.id = i.driveId join teams t on t.id = d.teamId "
                   "where t.displayName = 'Product' and i.name = 'planning' and i.parentId = "
                   "(select r.id from drive_items r where r.driveId = i.driveId and r.parentId is null)")
    picture = lambda name: one("select id from drive_items where parentId = ? and name = ?", media, name)
    return {"request": request, "plan_v1": plan_v1, "media": media, "archive": archive, "images": images,
            "old_folder": old_folder, "policies_archive": policies_archive,
            "general": general, "working": working, "planning": planning,
            "old_deck_v1": old["Stakeholder_Update_Deck_v1.pptx"], "old_deck_v2": old["Stakeholder_Update_Deck_v2.pptx"],
            "old_template_v1": old["Partner_Newsletter_Template_v1.docx"],
            "pic_a": picture("screenshot_640318.png"), "pic_b": picture("image_583046.jpg"),
            "pic_c": picture("Q1_Feature_Planning_Roadmap.png"),
            "doc_faq": doc_faq, "doc_contacts": doc_contacts,
            "pricing_v1": pricing[1], "pricing_v2": pricing[2],
            "product_pic": one("select id from drive_items where parentId = ? and name = 'Q4_Feature_Plan_Timeline.png'", planning)}
