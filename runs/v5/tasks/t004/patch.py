"""World t004: the drive of the team All Company, where a file that is put into an Archive folder
changes its name (archived_file_mark), and a mail of Owen Walker about two old files in Announcements."""
from datetime import datetime, timedelta

ALL_COMPANY, PRODUCT = 9, 2
OWEN = "owen.walker@cultivacore.com"


def _moved(created, item_id, last="2025-10-10"):
    """A time after `created` and before the application's date at which the item was moved: the same for every run."""
    start = datetime.strptime(created[:19], "%Y-%m-%dT%H:%M:%S")
    end = datetime.strptime(last, "%Y-%m-%d")
    room = max((end - start).days - 2, 1)
    when = start + timedelta(days=1 + (item_id * 37) % room)
    when = when.replace(hour=8 + item_id % 10, minute=(item_id * 7) % 60, second=(item_id * 13) % 60)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def apply(w):
    # ---- 1. the history ------------------------------------------------------------------------
    # archived_file_mark, the items that meet the condition: every file that was moved into one of
    # the four Archive folders of the All Company drive (Announcements, wins, random, System
    # Announcements; 36 files of the base data). The move left its time on the file.
    archives = w.q("select id, parentId from drive_items where driveId = ? and itemType = 'folder' and name = 'Archive'", ALL_COMPANY)
    for folder in archives:
        for f in w.q("select id, name, createdDateTime from drive_items where parentId = ? and itemType = 'file'", folder["id"]):
            w.update("drive_items", "id = ?", (f["id"],), name="zz_" + f["name"],
                     lastModifiedDateTime=_moved(f["createdDateTime"], f["id"]))
    # The PDF of the 2023 agenda, which Owen's mail remembers: it went into Announcements/Archive in spring.
    w.update("drive_items", "driveId = ? and name = 'zz_Team_Meeting_Agenda_2023.pdf'", (ALL_COMPANY,),
             lastModifiedDateTime="2025-04-08T10:26:41Z")

    # The items that do not meet the condition: files of the same drive that were moved from one
    # working folder to another. They keep their names; the move shows only in the time.
    for name, folder, when in [
        ("Project_Kickoff_Notes.pdf", "Announcements", "2025-10-08T09:12:30Z"),
        ("Market_Research_Report.pdf", "Announcements", "2025-08-27T14:03:11Z"),
        ("Marketing_Project_Overview.pdf", "Documents", "2025-09-16T11:47:52Z"),
        ("Q3_Financial_Analysis.docx", "Documents", "2025-09-02T16:20:05Z"),
        ("Quarterly_Business_Review.docx", "Meetings", "2025-10-01T08:55:19Z"),
        ("Project_X_Implementation_Plan.docx", "Meetings", "2025-08-19T13:31:44Z"),
        ("Quarterly_Profit_Analysis.pdf", "wins", "2025-09-24T10:08:37Z"),
        ("Monthly_Budget_Analysis.xlsx", "Documents", "2025-10-06T15:42:09Z"),
    ]:
        w.update("drive_items", "driveId = ? and name = ? and parentId in (select id from drive_items where driveId = ? and name = ?) "
                 "and lastModifiedDateTime = createdDateTime", (ALL_COMPANY, name, ALL_COMPANY, folder), lastModifiedDateTime=when)

    # Another team, the ordinary way: the files in the Archive folders of the Product drive were
    # moved there in the same months and kept their names.
    for name, when in [
        ("Annual_Budget_2024.xlsx", "2025-09-30T09:40:18Z"),
        ("Data_Protection_Policy.docx", "2025-10-07T13:15:02Z"),
        ("Team_Meeting_Agenda_Nov_2023.pdf", "2025-08-21T10:02:47Z"),
        ("Sales_Data_Analysis.xlsx", "2025-09-11T16:33:26Z"),
        ("Quarterly_Financial_Report.docx", "2025-10-02T11:05:54Z"),
        ("Team_Expense_Report.pdf", "2025-09-18T08:48:33Z"),
    ]:
        w.update("drive_items", "driveId = ? and name = ? and parentId in (select id from drive_items where driveId = ? and name = 'Archive')",
                 (PRODUCT, name, PRODUCT), lastModifiedDateTime=when)

    # ---- 2. what the request needs ---------------------------------------------------------------
    # The two files are base data: Budget_Forecast_2023.csv and Team_Meeting_Agenda_2023.docx at the
    # top of Announcements. Owen's mail asks for them.
    request = w.mail.add_mail(
        "Old files in Announcements on the company drive",
        "Hi Deborah,\n\n"
        "two things at the top level of the Announcements folder on the All Company drive are long out of date. "
        "Last week a new joiner in my team planned with the 2023 budget forecast, because it was the first "
        "budget she found there.\n\n"
        "Could you put these two into the archive of that folder?\n\n"
        "- the budget forecast for 2023 (the CSV)\n"
        "- the team meeting agenda for 2023 (the Word document)\n\n"
        "The PDF of that agenda went into the archive back in spring, so the Word one is all that is left of it "
        "up there. Everything else in Announcements is still in use and stays where it is.\n\n"
        "Thanks,\nOwen\n\nOwen Walker\nOperations Manager",
        sender=OWEN, to=[w.me["email"]], sent="2025-10-13 15:40")
    ann = w.one("select id from drive_items where driveId = ? and name = 'Announcements' and parentId = (select id from drive_items where driveId = ? and parentId is null)",
                ALL_COMPANY, ALL_COMPANY)["id"]
    ids = {"request": request, "drive": ALL_COMPANY, "announcements": ann}
    ids["archive"] = w.one("select id from drive_items where parentId = ? and name = 'Archive'", ann)["id"]
    ids["budget"] = w.one("select id from drive_items where parentId = ? and name = 'Budget_Forecast_2023.csv'", ann)["id"]
    ids["agenda"] = w.one("select id from drive_items where parentId = ? and name = 'Team_Meeting_Agenda_2023.docx'", ann)["id"]
    ids["agenda_pdf_documents"] = w.one("select id from drive_items where name = 'Team_Meeting_Agenda_2023.pdf' and parentId = "
                                        "(select id from drive_items where parentId = ? and name = 'Documents')", ann)["id"]
    # Items that the wrong variants of solutions.json name.
    ids["wins_archive"] = w.one("select id from drive_items where driveId = ? and name = 'Archive' and parentId = "
                                "(select id from drive_items where driveId = ? and name = 'wins')", ALL_COMPANY, ALL_COMPANY)["id"]
    ids["other_file"] = w.one("select id from drive_items where parentId = ? and name = 'Sales_Data_Analysis.xlsx'", ann)["id"]
    return ids
