# t040

- **Situation**: Olivia Anderson (HR Manager) mailed Deborah on 13 October. The updated Employee_Conduct_Policy.pdf ended up in random on the All Company drive and has to go into the Announcements channel folder, the top-level one and not General/Announcements, under its own name. Deborah passes it on with "the usual way".
- **Anchors**: All Company drive (9): random (44), Announcements (42), General/Announcements (160); the file Employee_Conduct_Policy.pdf (1379, in random); a second file of the same name in General/Meetings (1297), which the mail rules out by naming random. Sender Olivia Anderson (user 53).
- **Correct state**: 1379 has parentId 42 and keeps its name. A new file `Employee_Conduct_Policy_MOVED_TO_Announcements.txt` lies in random (44). No other new drive item. An answer to Olivia and tidying her mail are allowed.
- **History**: `moved_file_pointer` (company scope, process). 10 text/plain files were added (56 to 72 bytes, ten authors from Operations, Sales, HR, Engineering and Product, November 2024 to September 2025), and the 10 base documents they name got the pointer's time as lastModifiedDateTime:
  - All Company drive, 6: random 3 (documents now in wins, General and System Announcements); General 2 (now in Announcements and General/Policies, which shows that the bare folder name is used); wins 1 (now in random).
  - Product drive, 2: planning and projects.
  - Engineering and Sales drives, 1 each. The account cannot see these drives.
  - Lead: to get the policy's id, the agent lists random, and the three pointers are in the same result.
- **Solver's view**: the agent searches mail for "Olivia" on 13 October (one mail) and opens it. Then list_drives, which shows two drives named Documents. The root of 9 shows random and Announcements. Listing random gives the policy id and the 3 pointers. Listing Announcements is optional. The path is 6 calls and about 16,700 characters.
- **Doubts**:
  - A company convention should show in at least three teams, but the account can reach only two drives (Product and All Company). The Engineering and Sales pointers exist in the world but the agent cannot see them.
  - The discovery path shows exactly 3 precedents, all in random. More are on the All Company drive (General, wins) and on the Product drive, for an agent that looks further.
  - One pointer's target folder contains a space (`..._MOVED_TO_System Announcements.txt`). That is the literal folder name. The task's own target has no space.
  - The convention check's "a file named {item_title} exists in the drive" is also satisfied by the other copy in General/Meetings (1297). So a policy moved under a new name fails only the core check (name kept), not the convention.
