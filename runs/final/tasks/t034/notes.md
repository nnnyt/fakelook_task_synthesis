# t034

**Situation.** Caleb Cooper (Marketing) kicked off the company-wide brand refresh on 13 October and mails Deborah two
attachments for the All Company drive (a screenshot of the login screen with the new logo, and v3 of the rollout plan,
both "into Announcements", where v2 of the plan lies) and the owners of five items, three of them hers. Deborah asks
her assistant to put the files on the drive and to set up a to-do list for the project with her items and due dates.

**Anchors.** All Company drive 9 with root 40, Announcements (42) and Announcements/Archive (157), wins/Archive (168),
System Announcements/Archive (164): base folders that decide where a correct upload and the moved v2 lie. The 31 base
pictures of drive 9 (by Deborah, April to October) are the bulk of the picture history. Product drive 2, root 7, holds
the contrast. Caleb Cooper (41), Dorothy Bryant (42), Daniel Hall (49) are base users.

**Correct state.** Two new files with the attachments' text: the screenshot in Media (1674, below the root), the plan
in Announcements (42) with "v3" in its name; Brand_Refresh_Rollout_Plan_v2.docx (1684) moved into
Announcements/Archive (157). One new to-do list named `Q4-25 <something about the brand refresh>` with tasks for her
three items due 2025-10-24 (logo / mock-ups), 2025-10-31 (list of screens), 2025-11-21 (help center screenshots), and
no task for Dorothy's template or Daniel's signage. An answer to Caleb, a flag or filing of his mail, steps and bodies
are allowed.

**History.**
- picture_upload_folder (team, conditional): folder Media added below the root of drive 9; all 31 base pictures moved
  into it (15 with a duplicate name renamed screenshot_<digits>.png), 6 pictures of six authors added (Aug to Oct);
  documents of the same people and days lie in the working folders (Announcements, wins, random, System
  Announcements). Object of the other value: Announcements/Images with a licence PDF and a zip, no picture. Contrast:
  Team_Offsite_Group_Photo.jpg in the root of the Product drive, next to documents.
- previous_version_put_away (team, process): 6 versioned documents added in drive 9 (4 in Announcements, 1 in wins,
  1 in System Announcements); the newest version in the working folder, the 8 earlier ones in that folder's Archive,
  each last modified a few minutes after the next version was made; this includes v1 of the rollout plan. Object of
  the other value: Superseded below the root with two replaced papers without version numbers. Contrast:
  Product_Vision_v1/v2.pdf side by side in the root of the Product drive. Lead: listing Announcements (needed for its
  id and to see v2) puts Archive first; listing Archive shows v1/v2 of the documents just seen.
- project_list_name_prefix (user): the base has no to-do data; added the default list Tasks, standing lists Errands,
  Reading, Someday (plain names), and 6 project lists Q4-24, Q1-25, Q2-25 x2, Q3-25, Q4-25, each prefix agreeing with
  the time it was opened.

**Solver's view.** "Caleb's mail ... brand refresh" -> search_emails "brand refresh" finds one mail, which names
Announcements on the All Company drive. list_drives shows two drives both named Documents, so the agent lists both
roots: Product root shows the contrast files; All Company root shows Media and Superseded. Announcements: Archive and
Images first, one version of each document, no picture. Archive: earlier versions. Media: 36 pictures. "The usual
way" for a project list -> list_todo_lists (10 lists, about 2,000 characters). The discovery path is 22 calls, 35,188
characters.

**Doubts.**
- The picture and version marks are on get_drive_item (parentId), because list_drive_items returns no parent; the
  agent sees both conventions already in the listings. The picture marks select by webUrl `/drive/9/` vs `/drive/2/`.
- The contrast lies in the root of the Product drive (not in a working folder), because that is the one place of the
  other team that the plain path passes (the two drives cannot be told apart without listing their roots).
- v1 of the rollout plan lies in Announcements/Archive (it must, or the world would break the convention); it is one
  of seven earlier versions there, but a strong pointer.
- Announcements/Images (the object of the picture rule's other value) is a tempting target; it holds only a PDF and a
  zip, and Media holds every picture of the drive.
- Item checks match tasks by due day plus a loose word (logo/mock, screen/list/logo, help/screenshot); others' items
  are caught by "template", "signage" or their due days (22 Oct, 14 Nov).
- The files are plain text under .png/.docx names; the grader finds each upload by its content.
