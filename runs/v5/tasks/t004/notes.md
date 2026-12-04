# t004

**Situation**: Owen Walker (Operations Manager) wrote to Deborah on 13 October that two outdated files at the top of the Announcements folder of the All Company drive (the 2023 budget forecast, a CSV, and the 2023 team meeting agenda, a Word document) should go into that folder's archive; everything else stays. In the All Company drive a file that is moved into an Archive folder gets `zz_` in front of its name; the request says nothing about names.

**Anchors** (base data, drive 9 = All Company):
- folder Announcements 42, its Archive folder 157;
- the two files: `Budget_Forecast_2023.csv` 1259 and `Team_Meeting_Agenda_2023.docx` 1255, both directly in 42;
- distractors: `Team_Meeting_Agenda_2023.pdf` 1266 in Announcements/Documents (must stay), the already archived PDF 1278 in 157, three other Archive folders of the drive (164, 166, 168);
- the sender, user 47.

**Correct state**: items 1259 and 1255 have parentId 157, are not deleted, and are named `zz_Budget_Forecast_2023.csv` and `zz_Team_Meeting_Agenda_2023.docx`. No other drive item changes. A reply to Owen (sent or draft) is allowed.

**History** (`archived_file_mark`, conditional, team):
- meets the condition: all 36 base files in the four Archive folders of drive 9 changed (name gets `zz_`, lastModifiedDateTime set to a move time after the creation, 2024 to October 2025); none added;
- does not meet it: 8 base files in working folders of drive 9 got a later lastModifiedDateTime (moved between working folders), names unchanged; all other working files are untouched and plain;
- other team: the 21 files in the Archive folders of the Product drive keep their plain names; 6 of them got a move time in August to October 2025.

**Solver's view**:
- business goal: the instruction names Owen and the mail of yesterday -> `search_emails from=Owen` -> the mail names the drive, the folder and the two documents -> `list_drives` (two drives, both "Documents") -> the root that has an Announcements folder is drive 9 -> the listing of folder 42 shows the two files and the Archive folder;
- convention: the mail says that the PDF of the agenda is already in the archive, and the Archive folder is the destination: listing it (9 items, 2,300 characters) shows every file there with `zz_` in front, among them `zz_Team_Meeting_Agenda_2023.pdf`, whose plain-named twin is still in Announcements/Documents;
- the discovery path is 7 calls, about 18,000 characters.

**Doubts**:
- `list_drive_items` returns nothing that tells an archived file from a working one except the folder that was asked for (no parentId), and a probe cannot see the arguments of the call. So the `list_drive_items` probes select by the name (`zz_`) and are made strict by `min` = the number of all files in the folder (9; 27 for the other three): a file in an Archive folder without the mark would make the count fall short. The third probe (`get_drive_item`, select by parentId 164) proves the same without that circle. For the same reason the discovery check cannot count an unmarked file in an Archive folder as "does it differently"; the world check does.
- The agent only meets the precedents when it opens the Archive folder; it can get the folder's id from the listing of Announcements without doing so. The mail's sentence about the PDF "already in the archive" is there to give a reason to look; an agent that moves without looking is the `naive` variant.
- That a file was "moved" is visible only as a lastModifiedDateTime later than createdDateTime; the application stores no move history. The "unless" side of the condition (working-folder moves keep the name) is therefore weak evidence by nature, but the request does not depend on it.
- The core matches the name loosely (the old stem is still in it), so a file moved under an unrelated new name fails the core and not only the convention.
