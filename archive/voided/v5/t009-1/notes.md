# t009

**Situation.** Grace Watson (Operations) ran the intranet migration kickoff on Monday 13 October and mailed Deborah
that afternoon (mail `$request`) with two attachments: the plan as revised in the meeting
(`Intranet_Migration_Plan_v3.docx`) and her notes (`Kickoff notes.docx`). Deborah asks her assistant to file both in the
All Company drive and to open a to-do list for the project with her own action items, which are at the end of the notes
among those of three other people.

**Anchors.** Base records that decide what is correct: the All Company drive (drive 9, root 40) with its folders
General (41) and General/Meetings (158), which the mail names as the places; the users Grace Watson (51), Ethan Murphy
(46), Olivia Anderson (53). The world adds `Intranet_Migration_Plan_v2.docx` in General (`$plan_v2`), the folder
`Old_Versions` below the root (`$old_versions`) and an empty `Archive` in General (`$general_archive`).

**Correct state.**
- a new file whose name has "plan" and "v3" in General, with the text of the attachment;
- one other new file in General/Meetings with the text of the notes, named `<anything>_20251013.<ext>`;
- `Intranet_Migration_Plan_v2.docx` moved from General into `Old_Versions` (root of drive 9);
- one new to-do list whose name has "intranet", named `2025-10 <project>`, with exactly three tasks: the content
  freeze window, the navigation draft, the pilot users; no task of Ethan, Olivia or Grace.
- An answer to Grace, the mail marked read, task bodies, due days and steps are allowed.

**History.**
- `previous_version_put_away` (company, process): 19 files added, none changed. All Company: five versioned documents
  (General, General/Policies, General/Resources), the current version in the working folder and the 7 lower versions in
  `Old_Versions`, each last modified a few minutes after the next version was created. Product: three documents
  (planning, ship-it, projects), 4 lower versions in its own `Old_Versions`. The two base `_v1` files are first
  versions and stay. Every working folder has an `Archive` subfolder (General's is new and empty), so both values of the
  rule name an object that exists. Lead: the root listing shows `Old_Versions`, the General listing shows one version of
  each document, and one listing of `Old_Versions` shows v1 of the very plan the request is about.
- `meeting_notes_file_name` (team All Company): the 6 base notes of drive 9 renamed to end in the day of their meeting;
  7 notes added to General/Meetings (five meetings, .docx/.pdf/.txt, August to October) and one agenda without a day.
  Contrast: Product keeps its 2 base notes and gets 2 new ones in General/Meetings, without a day or with a month word.
- `project_list_name_prefix` (user): Deborah had no to-do data. Added the default list Tasks, the standing lists
  Reading and Errands, and six project lists over five months (2025-03 to 2025-09), 21 tasks; the first task of each
  project list was created in the month of the list's name.

**Solver's view.** The instruction points to Grace's mail (search "intranet migration", one hit); the mail names the
drive and the two folders and says the action items are in the notes (get_email_attachment returns the text in base64).
list_drives gives two drives named Documents; their roots tell them apart. Root, General, Meetings and Old_Versions of
drive 9 and list_todo_lists show all three conventions. The discovery path is 12 calls and about 25,500 characters.

**Doubts.**
- Company scope asks for three teams, but the account opens only the drives of Product and All Company; the convention
  is shown in both, and the seven other drives are untouched (they hold no document in two versions).
- A list_drive_items item does not say which drive it is in, so the contrast probe of the notes convention reads the
  Product notes with get_drive_item (which returns webUrl with the drive). A solving agent that lists Product's
  General/Meetings sees notes without a day; it has to keep the two drives apart by the calls it made.
- The probes of the process convention can only check names (a listing has no parentId): they select the `_v1` files,
  which in this world lie only in `Old_Versions` once a later version exists. That the files were moved shows in their
  lastModifiedDateTime, which no probe checks.
- The core checks the content of both uploads (a word of each attachment, after a lenient base64 decoding). An agent
  that uploads an empty or invented file fails the core.
- The notes are found as "the new file that is not the plan"; the list as the new list with "intranet" in its name.
- The attachments are plain text under a .docx name.
