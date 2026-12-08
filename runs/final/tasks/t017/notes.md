# t017

- **Situation**: Olivia Anderson (HR Manager) writes on 13 October that Lantern, a study of how new product
  managers get through their first ninety days, is official with Deborah leading it, and lists the mails that
  belong to it so far. Deborah asks for a mail folder for the project and for those mails to be moved into it.
- **Anchors**: the base thread "Onboarding New Product Manager for Feature Enhancements" (conversation
  1256246080): its eight answers in her Inbox (messages 3567-3571, 3573-3575) must move; her own two mails
  (3566, 3572, Sent Items) may. The two threads of November 2024 with almost the same subject
  (conversations 1404954573 and 2142253902) must stay. Her folders Inbox 169, Sent Items 170. Olivia Anderson
  (users 53), Caleb Murphy (54), Mark Alexander (72) are base users of the HR team.
- **Correct state**: exactly one new mail folder of Deborah, named "05 Lantern", that holds Olivia's mail,
  Caleb's interview plan, Mark's budget note and the eight received answers of the thread, each in that
  folder only. Her own mails of the thread in Sent Items or in the folder. A reply, a flag, read marks on
  the listed mails are allowed; nothing else moved, no second folder.
- **History**: `project_mail_folder_name` (numbered, scope user): 6 folders added, in this order:
  Newsletters (the 18 base digests of Industry Insights), 01 EngageOverflow (7 base mails, January),
  02 Guardian Portal (5, June), SecureNet Inc (the 3 base service updates), 03 SmartTime (6, August),
  04 Review Manager (8, October). Each project folder holds the mails she received in the one base
  conversation of that feature (47 base email_folders rows changed, no mail added); her own mails of those
  conversations stay in Sent Items. Three mails added for the request (Caleb 9 Oct, Mark 10 Oct, Olivia 13 Oct).
- **Solver's view**: the instruction names Olivia's mail and Lantern; `search_emails query=Lantern` returns
  the three new mails (2.9 k characters); `view_email` gives Olivia's list with the subject of the thread;
  a search for that subject returns its ten mails with folderId (11.7 k). For the convention the lead is the
  work itself: before a folder is made (no tool renames or deletes one) the agent calls `list_mail_folders`
  (1.4 k characters, 13 folders), which shows the four project folders 01-04 between the two plain ones.
  `list_emails` of a project folder shows what it holds. The whole path: 6 calls, 31 k characters.
- **Doubts**:
  - The marks of `evidence.json` are four, one for each project folder by its project's name: folders of a
    project share no word but the form that the convention decides, so no single `select` picks them.
  - The grader is strict on the name: "05 Lantern study" or "05 Project Lantern" fail the convention. The
    precedents drop the word "Feature" of their threads ("the SmartTime Feature" -> "03 SmartTime"), and the
    mails call the project "Lantern" alone, but no precedent drops the word "study".
  - A second new folder fails the core (no tool can delete the first one), also when the mails are in a
    correctly named one.
  - The precedent folders hold only received mails; moving her own two mails of the thread as well is accepted.
  - The team of the spec (HR) only gives the people of the request: the convention is Deborah's own.
