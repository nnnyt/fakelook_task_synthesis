# t034

**Situation.** Caleb Cooper (Marketing Manager) mailed Deborah on 13 October after the steering group signed off the
revised plan for the customer portal relaunch: the plan v2 (attached) goes into General > Stakeholder_Communications of
the All Company drive, where v1 lies, with a copy into planning of the Product drive; the screenshot of the new start
page (attached) goes into the same All Company folder; and the mail lists who does what until go-live. Deborah asks to
file the two attachments and to set up a to-do list for the project with her items and their due dates.

**Anchors.** All Company drive 9 (root 40), General (41), General/Stakeholder_Communications (1471); Product drive 2,
planning (9); the 30 base pictures of drive 9 (now in Media); Caleb Cooper (user 41), Lisa White (43) and Matthew
Kelly (74), whose items must stay off her list.

**Correct state.** A new file with the plan's text in folder 1471 and one in Product/planning (9); a new file with the
screenshot's text in Media (1674, below the root of drive 9); Customer_Portal_Relaunch_Plan_v1.docx (1706) moved into
Archive (1691) of folder 1471; one new to-do list named `Q4-25 <portal relaunch>` with three tasks: feature scope due
22 October, start page wording due 31 October, go/no-go review due 25 November, and none of Lisa's or Matthew's.
Nothing else changes in the drives; a reply to Caleb, tidying his mail, bodies and steps on the tasks are allowed.

**History.**
- picture_upload_folder (team All Company, conditional): folder Media added below the root; all 30 base pictures of
  drive 9 moved into it (14 that shared a name with another one renamed to screenshot_<digits>.png and given one of six
  authors), 6 pictures added (jpg and png, five authors, September and October). Other sort: every document stays in
  its working folder; 4 documents added by the same people on the same days (two in the task's folder). The object of
  the rule's other value exists: Images in the task's folder, with two documents about image rights and no picture.
  Contrast: the Product drive is untouched, its 69 pictures lie directly in 14 working folders.
- previous_version_put_away (team All Company, process): 4 versioned documents added (11 files): the newest version in
  its working folder (Stakeholder_Communications twice, General/Policies, Announcements), the 6 earlier versions in the
  Archive folder of that working folder (two Archive folders added, Announcements/Archive is a base folder), each last
  modified a few minutes after the next version was made. The object of the rule's other value exists: Previous_Versions
  below the root, with two dated files and no version. Contrast: Pricing_Model_v1, _v2 and _v3 added side by side in
  Product/planning. Lead: the listing of the working folder shows Archive as its first item; listing it shows v1 and v2
  of the deck and v1 of the template whose newest versions are in the working folder.
- project_list_name_prefix (user): her to-do data is all new: 'Tasks' (5 tasks), 'Reading', and 7 project lists
  from Q4-24 to Q4-25 over five periods, 3 or 4 tasks each, created in the period of the name.

**Solver's view.** "Caleb's mail ... portal relaunch" -> search_emails "portal relaunch" (one mail) -> the mail names
both folders, both attachments and the items. list_drives returns two drives named Documents; the Product one is needed
for the copy, and the listing of planning shows three versions of one document side by side and pictures between the
documents. All Company: root (Media and Previous_Versions next to the channel folders) -> General -> the working folder
(Archive, Images, plan v1, deck v3, template v2, no picture) -> Archive (3 earlier versions), Images (no picture),
Media (36 pictures, 9,154 characters). list_todo_lists shows the nine lists in 1,834 characters. The discovery path is
23 calls, about 39,000 characters; 9 of them are get_drive_item calls that the marks need for parentId.

**Doubts.**
- The marks of both drive conventions are on get_drive_item (parentId), because list_drive_items returns no parent and
  the pool does not keep the folder that was asked for. An agent sees both conventions in the listings already; the
  get_drive_item calls of the path are there for the program. The marks name folder ids as numbers (1674, 1691, 1692,
  157, and the Product folders).
- The copy for the Product drive is in the request to give the agent an honest reason to open Product/planning, where
  the contrast lies. Product has no v1 of the plan, so nothing there tempts the agent to apply the All Company way;
  the copy is a core check (place and text).
- Images in the working folder holds no picture, and Previous_Versions holds no version: both exist because the rules'
  other values name them. An agent that only reads folder names can pick them; one listing of each settles it.
- No tool returns a drive file's content, so the attachments are plain text under .docx and .png names, and the core
  compares the uploaded text with the attachment (ends trimmed). An agent that uploads something else fails the core.
- The grader takes the screenshot as the new file that has the attachment's text, a picture extension or an image type,
  and the plan and its copy as the other new files of drive 9 and drive 2. For the core the screenshot may lie in the
  folder of the mail, a folder directly in it, Media, or a new folder below the root; elsewhere fails the core.
- Sixteen of the 36 pictures in Media carry roadmap names and Deborah as author (base data); the rest have upload names.
- A Q4-25 list exists already (Pricing experiment, opened 6 October), so the period of a list opened now can be read
  off a neighbour as well as worked out from the date.
