# t002

**Situation.** Caleb Cooper (Marketing Manager) asked Deborah on 10 October to review and approve the launch video brief that William Wilson of Digital Marketing Agency sent her on 30 September, and to answer William herself with the option and one of his two kickoff slots. Deborah tells her assistant to approve (Option B), answer William with that and the slot she is free for, and get William's mail out of her Inbox.

**Anchors.**
- Calendar event 630 "Market Validation for Recommendation Engine Release", Tuesday 21 October 10:15-11:30 UTC: it takes William's Tuesday 10:30 slot, so the Thursday 23 October 14:00 slot is the right one (nothing in her calendar 11:45-17:45 that day).
- Users 41 (Caleb Cooper, Marketing), 75 (William Wilson, external, Digital Marketing Agency), 32 (Madison Gomez, Product: the record keeper of Deborah's team).
- Base mail 988 (Lucas Ward's approval request that Deborah answered) is set to complete; the 7 candidate mails of the base data in her Inbox (christopher.lee, nicole.adams, jessica.thompson @external.com) are moved to their month folders.

**Correct state.** One sent mail to Caleb with the approval; one sent mail to William that names Option B and the Thursday 23 October slot, with madison.gomez@cultivacore.com in bcc and not in cc; Caleb's request mail has flagStatus complete; William's brief (received 2025-09-30) is in Deborah's folder `2025-09` (not `2025-10`, not Archive). Nothing else changes (a private calendar hold and read marks are allowed).

**History.**
- `external_reply_copy` (company, conditional): 10 new replies of Deborah to outside people of 8 companies (3 of them to William in the earlier thread "Launch video for the Q4 release - first questions"), all with Madison Gomez in bcc; 102 base mails that somebody of the company wrote back to an outside person get the keeper of the writer's team in bcc (10 of them Deborah's). Two other teams are visible in her mailbox: Caleb Cooper's reply to Sarah Brown (bcc Dorothy Bryant, Marketing) and Stephanie Wilson's reply to Jane Miller (bcc Ethan Coleman, Sales). The other sort: her replies to colleagues (11 new sign-off answers and the base data's `Re:` mails) have nobody in cc or bcc.
- `answered_request_flag` (user, process): 11 new sign-off requests from 10 colleagues, 18 August to 13 October, each with her `Re:` answer, each flagged complete; base mail 988 changed. Lead: the flag is on the request mail, which every look that finds the past requests returns (Inbox list: 3 of the 10 newest; search "sign-off": all 11 next to her answers). The only request that is not complete is Caleb's, which is not answered.
- `handled_mail_folder` (user, value): 6 new folders 2025-03, -04, -07, -08, -09, -10; 7 base mails moved, 12 new mails of outside people filed (2025-08: 4 mails, 2025-09: 6, 2025-10: 4, from different companies). Two were answered in the following month and still lie in the month of receipt (John Thomas 28 Aug / answered 1 Sep; David Rodriguez 29 Sep / answered 1 Oct). No outside person's mail is left in the Inbox except William's brief.

**Solver's view.** The instruction names Caleb, William Wilson and the launch video brief. `search_emails query="launch video"` returns Caleb's request, William's brief, William's three earlier mails (folderId 530, not the Inbox) and Deborah's three earlier replies to him. Opening those replies (view_email) shows the bcc; searching "sign-off" (the word of Caleb's subject) or listing the Inbox shows the complete flags; list_mail_folders names folder 530 as 2025-09, and searching the folders shows the month rule; the calendar of 21 and 23 October decides the slot. The discovery path is 12 calls, 61,247 characters.

**Doubts.**
- bcc is returned only by view_email. An agent that never opens one of Deborah's earlier replies cannot see the convention; the lead is "she wrote to this person three times before".
- `external_reply_copy` is graded on the reply to William only. An agent that also puts the keeper on the reply to Caleb passes, although the history shows that replies to colleagues carry nobody.
- The evidence for other teams is two replies of colleagues on which Deborah is a recipient (the tool shows their bcc, a real mail client would not). The probes select Deborah's own replies only.
- The probes pick sign-off requests by the word "sign-off" in the subject (all precedents and Caleb's mail carry it). The base data has many looser "please review" mails that were left as they are; only the explicit approval request 988 was restated.
- The probes for the folders use search_emails (it returns folderId); list_emails folder="2025-09" shows the same mails but has no folderId, so the checking programs cannot count them.
- Three of the sign-off requests are on the afternoon of 13 October, so that the ten newest Inbox mails show three precedents.
- Text checks of the core are loose regexes (approval words; "Option B" or "90-second"; "Thursday" or "23"). An answer that names both slots passes if it names Thursday.
- A new mail folder made by the agent counts as an unexpected change (variant `new_folder` fails the convention and nothing_else).
