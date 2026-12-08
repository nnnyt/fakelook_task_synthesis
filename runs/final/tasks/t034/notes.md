# t034

**Situation.** Lucas Wilson (VP of Product) kicked off the partner portal launch on 13 October and mails Deborah three
attachments: the launch FAQ v2 for General > Resources of the All Company drive (where v1 lies), a screenshot of the
portal home page for General > Resources as well, and a screenshot of the launch dashboard for ship-it of the Product
drive; the mail also lists Deborah's three action items with dates and one of Gabriel's. Deborah asks for the files on
the drives and a to-do list for the launch with her items, "the usual way".

**Anchors.** All Company drive 9: root 40, General (41), General/Resources (161); Product drive 2: ship-it (11). These
base folders decide where a correct upload lies. Lucas Wilson (68) and Gabriel Lopez (25) are base users of Product.

**Correct state.** Three new files, each with the text of one attachment: the FAQ in folder 161 with "faq" and "v2" in
its name; portal_home in Media below the root of drive 9 (folder 1674; the core only asks for drive 9); the dashboard
at or below ship-it (11). Partner_Portal_Launch_FAQ_v1.docx (1711) moved into General/Resources/Archive (1688). One new
to-do list `Q4-25 <name with "portal">` with three tasks: FAQ sign-off due 2025-10-24, account-manager briefing due
2025-11-06, newsletter announcement due 2025-11-17; no task for Gabriel's test accounts. An answer to Lucas, a flag or
folder for his mail, task bodies and steps are allowed.

**History.**
- picture_upload_folder (team All Company, conditional): folder Media added below the root of drive 9; all 30 base
  pictures of drive 9 moved into it (14 duplicate names got `_2`, `_3`...), 5 pictures of five authors (Aug-Oct) added
  there (35 in all). Other sort: 5 documents of the same people and days added in General/Resources and
  Announcements/Documents. Contrast: 3 pictures added in Product ship-it next to its documents (plus the base Product
  pictures in their working folders). The object of the other value: General/Resources/Images, holding two artwork
  source files (.ai, .sketch), no picture.
- previous_version_put_away (team All Company, process): General/Resources/Archive added; 3 versioned documents
  in Resources (Expense_Policy_Guide v3, Travel_Booking_Guide v2, IT_Security_Checklist v4) with the 6 earlier versions
  in Resources/Archive, and Office_Relocation_Plan v2 in Announcements with v1 in Announcements/Archive (157); each earlier
  version last modified 7-11 minutes after the next one was made. FAQ v1 added in Resources (the request's item).
  Contrast: Product ship-it has Launch_Checklist v1-v3 and Release_Readiness_Review v1-v2 side by side. The object of the
  other value: folder Superseded below the root of drive 9 with two replaced papers without version numbers. Lead: the
  listing of Resources (needed for its id and to see v1) puts Archive first; listing Archive shows v1-v3 of the documents
  just seen.
- project_list_name_prefix (user): base has no to-do data; added the default list Tasks, standing lists Reading and
  Errands (plain names), and 6 project lists Q1-25, Q2-25 x2, Q3-25 x2, Q4-25 (opened January to October; task dates
  agree with the quarter).

**Solver's view.** "Lucas's mail ... partner portal launch" -> search_emails "partner portal" on 13 October (1 mail);
view_email names the folders and the items. list_drives gives two "Documents" -> roots of 9 and 2 (Media, Superseded in
9) -> General -> Resources (Archive, Images first; one version per document; no picture) -> Resources/Archive (6
earlier versions) -> Resources/Images (artwork sources) -> Media (35 pictures) -> ship-it on drive 2 (versions side by
side, pictures among documents). list_todo_lists: 9 lists, 1,822 characters. The discovery path is 26 calls, 41,832
characters.

**Doubts.**
- The picture marks select by webUrl (`/drive/9/` vs `/drive/2/`) together with mimeType, because the convention is the
  team's (its drive's) and get_drive_item is the only tool that gives parentId. The get_drive_item calls of the
  discovery path are there for the program; an agent sees both drive conventions in the listings.
- The contrast for both drive conventions sits on the path only because the dashboard screenshot goes to ship-it of
  the Product drive. The dashboard's place is graded in the core (at or below ship-it); a Media folder made in Product
  would be a new folder (unexpected).
- The core accepts the portal screenshot anywhere on the All Company drive, so that only the convention decides
  between Resources, Resources/Images and Media; on the Product drive it fails the core.
- The project-list mark selects with `displayName: " "` (names with a space) to leave out the one-word standing lists;
  an agent's list is graded by "portal" in its name.
- The attachments are plain text under .docx/.png names (the recipe stores text); the grader finds each upload by its
  content (base64 decoded, ends trimmed).
- The base pictures of drive 9 were all by Deborah Hamilton with document-like names (Q4_Product_Roadmap.png); they are
  pictures by type and were moved with the others.
