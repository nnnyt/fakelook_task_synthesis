# t036

**Situation.** After Monday's roadmap session (13 October, with Sales and Customer Service) Emily Bailey (Product) mails
Deborah three attachments and asks her to put them on the drives: her notes into General > Meetings of the All Company
drive, the whiteboard photo into planning of the Product drive, and v3 of the Q4 release roadmap into planning as well,
where v2 lies. The mail says where each file goes and nothing about a name, a picture folder or v2.

**Anchors.** Product drive 2 with planning (drive_items 9) and its Archive (77); All Company drive 9 with General (41)
and General/Meetings (158). These base folders decide where a correct upload lies. Emily Bailey (user 27) is a member
of the Product team.

**Correct state.** Three new files, each with the text of one attachment: the notes in folder 158 under
`2025-10-13_<something>.<ext>`; the photo in planning/Images (folder 1675); the roadmap in folder 9 with "roadmap" and
"v3" in its name. Q4_Release_Roadmap_v2.docx moved into planning/Archive (77). Nothing else changes in the drives; an
answer to Emily and a flag, category or folder for her mail are allowed.

**History.**
- picture_upload_folder: all 99 base pictures (drives 2 and 9, the only drives that have any) moved out of their 33
  folders into a new subfolder Images of each (33 folders added); 5 pictures of five authors added in planning/Images
  (7 there now). The documents of the same people and weeks lie in planning itself. A folder Media below the root of
  the Product drive (the object of the rule's other value) holds a video and an audio file, no picture.
- meeting_notes_file_name: 31 existing notes files renamed in all nine drives (the day they were created in front; two
  files that are not notes of a meeting left alone), 5 added in All Company General/Meetings, 2 in Product
  General/Meetings. Three extensions; four of the added ones were filed one or two days after the day in the name.
- previous_version_put_away: 6 versioned documents added in the Product drive (4 in planning, 1 in projects, 1 in
  ship-it): the newest version lies in the working folder, the 7 earlier ones in the Archive subfolder of that folder,
  each last modified a few minutes after the next version was made; plus Q4_Release_Roadmap v1 (Archive) and v2
  (planning). Contrast: in All Company, Brand_Guidelines v1-v3 lie side by side in General and Office_Reopening_Plan
  v1-v2 in Announcements (which has an Archive of its own). A folder Superseded below the root of the Product drive
  (the object of the other value) holds two replaced papers without version numbers. Lead: the listing of planning
  puts Archive first; listing it shows v1/v2 of the documents just seen.

**Solver's view.** "Emily's mail ... roadmap session" -> search_emails "roadmap session" on 13 October finds one mail;
it names the two folders. Product root -> planning: Archive and Images among the first items, one version of each
document, no picture. planning/Images: seven pictures. planning/Archive: six earlier versions. All Company root ->
General (three versions of Brand_Guidelines side by side, Images folder) -> Meetings (five dated notes next to undated
agendas and plans). The discovery path is 21 calls, about 32,000 characters.

**Doubts.**
- The marks of the picture and the version convention are on get_drive_item (parentId), because list_drive_items
  returns no parent. An agent sees both conventions already in the listings; the get_drive_item calls of the discovery
  path are there for the program. The picture mark lists the ids of all 33 Images folders in a regex.
- Scope `company` can be shown in two drives only (Product, All Company): the account reaches no other.
- The attachments are plain text under .docx/.jpg names (the recipe stores text); the "photo" is a placeholder. The
  grader finds each uploaded file by its content (base64 decoded, ends trimmed), so an agent that changes the content
  fails the core, and the convention leaves of that file with it.
- The core accepts the photo anywhere at or below planning (so that only the convention decides between planning and
  planning/Images); the folder Media below the root or the Images of General fail the core too.
- v1 of the roadmap lies in planning/Archive (it must, or the world would break the convention); it is one of six
  earlier versions there, but a strong pointer.
- The contrast (All Company keeps versions side by side) is on the way only because the notes go to All Company
  General; an agent that looks only at planning still sees the Product convention.
- Many base pictures have document-like names (Q4_Feature_Plan_Timeline.png); they are pictures by type and were moved
  with the others. The 50 pictures of Lucas Wilson in Product/General are now in General/Images.
