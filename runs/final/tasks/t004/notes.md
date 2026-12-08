# t004

**Situation.** After Monday's kickoff call with Healthcare Solutions (13 October), Stephanie Wilson (Sales) mails Deborah
and asks for three things in All Company: a channel for the work with that company, the kickoff notes (attached) in
General/Meetings of the drive, and v3 of the partnership proposal (attached) in General/Stakeholder_Communications, where
v2 lies. The request names the three things and nothing about channel type, file name, or v2.

**Anchors.** Team All Company (teams.id 9); its drive 9 with root 40, General (41), General/Meetings (158) and
General/Stakeholder_Communications (1471): the two base folders decide where a correct upload lies. The company
Healthcare Solutions is one of the companies of the base contacts (13 contacts).

**Correct state.** One new channel in team 9 that names Healthcare Solutions, membershipType 'shared'. One new file in
folder 158 with the text of the notes attachment, named `2025-10-13_<something>.<ext>`. One new file in folder 1471 with
the text of the proposal attachment and v3 in its name. Healthcare_Solutions_Partnership_Proposal_v2.docx moved into
Previous_Versions (below the root of drive 9). Nothing else in the drive changes; a reply to Stephanie, a flag on her
mail and a post in the new channel are allowed.

**History.**
- partner_channel_membership: 7 channels added. With an outside company, 'shared': acme-rollout,
  enterprise-software-integration, manufacturing-partners (All Company), cloud-services-migration (Product). Internal,
  'standard': office-move, q4-planning (All Company), beta-program (Product), next to the old wins, random, planning...
  Each new channel has its files folder in the root of its drive, as create_channel makes it.
- meeting_notes_file_name: 31 existing notes files renamed in all nine drives (the day they were created in front; two
  files that are not notes of a meeting left alone), 5 added in All Company General/Meetings and 2 in Product
  General/Meetings. Three extensions; four of the five new ones were uploaded one or two days after the day in the name,
  so the day is the meeting's and not the upload's.
- previous_version_put_away: folder Previous_Versions added below the root of All Company (8 earlier versions of 5
  documents, each last modified a few minutes after the next version was created) and of Product (2 earlier versions);
  the newest version of each lies alone in its working folder (6 files added). The working folder of the task got an
  Archive subfolder with two old files without version numbers, so the object of the rule's other value exists and
  holds no versions. Lead: the root listing (needed to find General) shows Previous_Versions as the third item; listing
  it shows v1 and v2 of the deck whose v3 lies next to the proposal, and v1 of the proposal itself.

**Solver's view.** "Stephanie's mail ... Healthcare Solutions kickoff" -> search_emails "Healthcare Solutions" -> the
mail and its two attachments. Channel: list_teams, list_team_channels(9) shows 10 channels with descriptions, three name
a company; get_channel on the new ones shows the type. Notes: root -> General -> Meetings; the listing of Meetings shows
five dated notes next to undated agendas and reports. Proposal: listing Stakeholder_Communications shows v2, deck v3
and Archive; root shows Previous_Versions. The discovery path is 19 calls, about 25,000 characters.

**Doubts.**
- The mark of previous_version_put_away is on get_drive_item (parentId), because list_drive_items returns no parent
  and the pool of results does not keep the folder that was asked for. An agent sees the convention already in the
  listing of Previous_Versions; the three get_drive_item calls of the discovery path are there for the program. The mark
  names each earlier version and the two folder ids (1681, 1698) as numbers.
- v1 of the proposal lies in Previous_Versions (it must, or the world would break the convention). It is one of eight
  files there, but it is a strong pointer.
- Scope `company` can be shown in two teams only: the account reaches the drives and channels of Product and All
  Company and no others. The notes of the other seven drives are renamed in the database all the same.
- The core compares the text of the uploaded files with the attachments (base64 decoded, ends trimmed). The files are
  plain text with a .docx name.
- The grader takes the proposal as the new file with "proposal" in its name and the notes as the other new file; an
  agent that uploads the proposal under a name without that word fails the core.
- The channel convention is graded on every new channel that names Healthcare Solutions (all must be 'shared'), so
  that a second channel fails the core only.
- The channel marks pick channels by name, one mark each; the mark "planning" also picks q4-planning (both 'standard').
- Whether a channel "names an outside company" is the agent's reading of name and description; the core asks only
  that "healthcare" is in the new channel's name or description.
