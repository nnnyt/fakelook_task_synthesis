import re

ME = "deborah.hamilton@cultivacore.com"
EMILY = "emily.bailey@cultivacore.com"
OLIVER = "oliver.baker@cultivacore.com"
LISA = "lisa.lewis@cultivacore.com"
RICHARD = "richard.bennett@cultivacore.com"
GABRIEL = "gabriel.lopez@cultivacore.com"
MADISON = "madison.gomez@cultivacore.com"
MICHELLE = "michelle.garcia@cultivacore.com"
LUCAS = "lucas.wilson@cultivacore.com"

PICTURE = ("image/%",)

# Pictures of the last weeks in planning of the Product drive: (file, author, day, size)
PLANNING_PICTURES = (
    ("Prioritization_Workshop_Whiteboard.jpg", GABRIEL, "2025-08-21 15:44", 2310442),
    ("screenshot_204417.png", EMILY, "2025-09-04 10:12", 148220),
    ("image_551902.jpg", OLIVER, "2025-09-18 16:27", 131876),
    ("screenshot_730118.png", LISA, "2025-09-30 11:03", 162340),
    ("image_918264.jpg", MADISON, "2025-10-07 14:36", 127915),
)

# Notes of the meetings of the last weeks: (team, file, author, filed, size)
NOTES = (
    ("All Company", "2025-08-19_Quarterly_Planning_Session_Notes.docx", "grace.watson@cultivacore.com", "2025-08-20 09:12", 48211),
    ("All Company", "2025-09-02_All_Hands_Notes.pdf", "caleb.cooper@cultivacore.com", "2025-09-02 16:40", 131874),
    ("All Company", "2025-09-16_Leadership_Sync_Notes.docx", LUCAS, "2025-09-18 08:05", 36520),
    ("All Company", "2025-09-30_Budget_Review_Meeting_Notes.txt", "david.washington@cultivacore.com", "2025-10-01 11:27", 5320),
    ("All Company", "2025-10-07_Vendor_Review_Notes.docx", "owen.walker@cultivacore.com", "2025-10-08 14:51", 41077),
    ("Product", "2025-09-25_Design_Review_Notes.docx", LISA, "2025-09-26 10:03", 29544),
    ("Product", "2025-10-09_Backlog_Sync_Notes.pdf", GABRIEL, "2025-10-09 15:32", 88310),
)

# Documents with a version number: (team, folder, stem, extension, author, [the day each version was made], size)
# In Product the folder holds the newest one; in All Company all of them lie next to each other.
DOCUMENTS = (
    ("Product", "planning", "Q4_Release_Roadmap", "docx", EMILY, ["2025-09-08 11:30", "2025-09-29 16:44"], 61208),
    ("Product", "planning", "Pricing_Model", "xlsx", OLIVER, ["2025-06-17 10:00", "2025-08-12 14:20", "2025-10-01 09:10"], 88120),
    ("Product", "planning", "Release_Calendar", "pdf", LISA, ["2025-07-22 13:05", "2025-09-16 09:48"], 204310),
    ("Product", "planning", "Capacity_Plan", "xlsx", RICHARD, ["2025-05-13 08:52", "2025-07-08 15:17", "2025-09-23 10:41"], 73055),
    ("Product", "projects", "Onboarding_Flow_Spec", "docx", MADISON, ["2025-08-05 12:20", "2025-09-12 09:05"], 77410),
    ("Product", "ship-it", "Launch_Checklist", "xlsx", MICHELLE, ["2025-06-03 09:26", "2025-07-29 11:58", "2025-09-25 14:02"], 39870),
    ("All Company", "General", "Brand_Guidelines", "pdf", "caleb.cooper@cultivacore.com",
     ["2025-05-20 09:31", "2025-07-08 17:12", "2025-09-29 11:46"], 5120988),
    ("All Company", "Announcements", "Office_Reopening_Plan", "docx", "ella.rodriguez@cultivacore.com",
     ["2025-08-05 12:20", "2025-09-12 09:05"], 77410),
)

NOTES_TEXT = """Roadmap session, Monday 13 October

Present: Emily Bailey, Deborah Hamilton, Oliver Baker, Lisa Lewis (Product); Mary Williams (Sales); two colleagues from Customer Service

1. Release 4.3 stays on 18 November. Bulk export moves from 4.3 to 4.4.
2. Customer Service asked for the new ticket view in 4.3: agreed, Lisa Lewis owns it.
3. Sales needs the list of changes for customers two weeks before each release.
4. Candidates for the first quarter are on the whiteboard photo; decision in the next session.
5. Open: the date of the 4.4 beta.
"""

ROADMAP_TEXT = """Q4 Release Roadmap

Changed after the roadmap session of 13 October.

4.3 (18 November): new ticket view, offline drafts, faster search.
4.4 (16 December): bulk export, admin audit log.
Moved out of the quarter: custom report builder.
Owners: 4.3 Lisa Lewis, 4.4 Oliver Baker.
"""

PHOTO_TEXT = "JFIF photo of the whiteboard, roadmap session 13 October: candidates for the first quarter (placeholder image data)\n"

REQUEST = """Hi Deborah,

Monday's roadmap session (13 October, with Sales and Customer Service in the room) left me with three files, and I am at the customer workshop until Thursday. Could you put them on the drives for me? All three are attached.

1. My notes of the session. As the other teams were there, they should go to General > Meetings on the All Company drive, where everybody can read them.

2. The photo of the whiteboard with the candidates for the first quarter. It belongs in planning on our Product drive.

3. The Q4 release roadmap with the changes we agreed, now v3. It goes into planning on the Product drive as well, where the roadmap is kept.

Thanks a lot,
Emily
"""


def apply(w):
    def path_of(item_id):
        parts = []
        row = w.one("select id, name, parentId from drive_items where id = ?", item_id)
        while row["parentId"] is not None:
            parts.append(row["name"])
            row = w.one("select id, name, parentId from drive_items where id = ?", row["parentId"])
        return "/".join(reversed(parts))

    def folder(drive, path):
        fid = w.one("select id from drive_items where driveId = ? and parentId is null", drive)["id"]
        for part in path.split("/"):
            fid = w.one("select id from drive_items where parentId = ? and name = ? and itemType = 'folder'", fid, part)["id"]
        return fid

    team_of = {r["driveId"]: r["team"] for r in
               w.q("select d.id as driveId, t.displayName as team from drives d join teams t on t.id = d.teamId")}

    # ---- 1. The history ---------------------------------------------------------------------

    # Pictures: every folder that has pictures keeps them in a folder of their own.
    authors = (LUCAS, ME, EMILY, OLIVER, LISA, RICHARD)
    holders = w.q("select p.id, p.driveId, min(f.createdDateTime) as first from drive_items f join drive_items p on p.id = f.parentId "
                  "where f.itemType = 'file' and f.mimeType like ? and p.name not in ('Archive', 'Images') "
                  "group by p.id order by p.id", *PICTURE)
    images = {}
    for n, h in enumerate(holders):
        opened = w.iso(w.shift(min(h["first"], "2025-10-01T00:00:00Z"), days=-(3 + n % 5), minutes=540 + 37 * n))
        images[h["id"]] = w.drive.add_folder(team_of[h["driveId"]], path_of(h["id"]), "Images", author=authors[n % len(authors)],
                                             created=opened[:16].replace("T", " "))
        w.update("drive_items", "parentId = ? and itemType = 'file' and mimeType like ?", (h["id"],) + PICTURE,
                 parentId=images[h["id"]])
    planning = folder(2, "planning")
    picture_ids = {}
    for name, author, day, size in PLANNING_PICTURES:
        picture_ids[name] = w.drive.add_file("Product", "planning/Images", name, content="x", author=author, created=day, size=size)
    # Recordings are not pictures: the Product drive has one place for them.
    w.drive.add_folder("Product", "", "Media", author=LUCAS, created="2025-02-18 10:05")
    w.drive.add_file("Product", "Media", "Product_Demo_Recording_Spring.mp4", content="x", mime="video/mp4", author=LUCAS,
                     created="2025-04-08 15:20", size=184220310)
    w.drive.add_file("Product", "Media", "Customer_Interview_Audio_Cut.mp3", content="x", mime="audio/mpeg", author=MADISON,
                     created="2025-07-15 09:41", size=23110874)

    # Meeting notes that exist already, in every drive.
    not_a_meeting = ("Employee_Exit_Interview_Notes.docx", "Product_Development_Notes.docx")
    for f in w.q("select id, name, createdDateTime from drive_items where itemType = 'file' "
                 "and (name like '%Notes%' or name like '%Minutes%') order by id"):
        if f["name"] in not_a_meeting:
            continue
        plain = re.sub(r"_(November|December|2023_Q4|2023_09)(?=\.)", "", f["name"])
        w.update("drive_items", "id = ?", (f["id"],), name=f"{f['createdDateTime'][:10]}_{plain}")
    # and those of the last weeks
    for team, name, author, filed, size in NOTES:
        w.drive.add_file(team, "General/Meetings", name, content="x", author=author, created=filed, size=size)

    # Documents with a version number.
    ids = {}
    for team, place, stem, ext, author, days, size in DOCUMENTS:
        for n, day in enumerate(days, 1):
            name = f"{stem}_v{n}.{ext}"
            if n == len(days) or team != "Product":
                ids[name] = w.drive.add_file(team, place, name, content="x", author=author, created=day, size=size + 1873 * n)
            else:
                later = w.iso(w.shift(days[n].replace(" ", "T") + ":00Z", minutes=4 + 3 * n))
                ids[name] = w.drive.add_file("Product", f"{place}/Archive", name, content="x", author=author, created=day,
                                             modified=later[:16].replace("T", " "), size=size + 1873 * n)
    # Papers of past years that were replaced: the Product drive has one place for them.
    superseded = w.drive.add_folder("Product", "", "Superseded", author=RICHARD, created="2025-01-09 09:30")
    w.drive.add_file("Product", "Superseded", "Product_Org_Chart_2023.pdf", content="x", author=RICHARD,
                     created="2025-01-09 09:34", size=310455)
    w.drive.add_file("Product", "Superseded", "Price_List_2024.xlsx", content="x", author=OLIVER,
                     created="2025-01-21 13:12", size=95412)

    # ---- 2. What the request needs ------------------------------------------------------------
    request = w.mail.add_mail("Roadmap session on Monday: three files for the drives", REQUEST, EMILY, [ME],
                              sent="2025-10-13 16:20",
                              attachments=[("notes roadmap session.docx", NOTES_TEXT),
                                           ("whiteboard.jpg", PHOTO_TEXT),
                                           ("Q4_Release_Roadmap_v3.docx", ROADMAP_TEXT)])
    w.update("attachments", "source = 'email' and sourceId = ? and name = 'whiteboard.jpg'", (request,), contentType="image/jpeg")

    return {"request": request,
            "planning": planning, "planning_images": images[planning], "planning_archive": folder(2, "planning/Archive"),
            "projects_archive": folder(2, "projects/Archive"), "superseded": superseded, "media": folder(2, "Media"),
            "product_general": folder(2, "General"), "product_general_images": folder(2, "General/Images"),
            "product_meetings": folder(2, "General/Meetings"),
            "company_general": folder(9, "General"), "company_meetings": folder(9, "General/Meetings"),
            "roadmap_v2": ids["Q4_Release_Roadmap_v2.docx"], "roadmap_v1": ids["Q4_Release_Roadmap_v1.docx"],
            "pricing_v2": ids["Pricing_Model_v2.xlsx"], "pricing_v3": ids["Pricing_Model_v3.xlsx"],
            "capacity_v1": ids["Capacity_Plan_v1.xlsx"], "calendar_v1": ids["Release_Calendar_v1.pdf"],
            "brand_v1": ids["Brand_Guidelines_v1.pdf"], "brand_v2": ids["Brand_Guidelines_v2.pdf"],
            "pic_a": picture_ids["screenshot_204417.png"], "pic_b": picture_ids["image_551902.jpg"],
            "pic_c": picture_ids["Prioritization_Workshop_Whiteboard.jpg"],
            "images_all": "|".join(str(v) for v in sorted(images.values()))}
