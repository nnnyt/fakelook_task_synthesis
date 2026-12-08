# t028: status_mail_subject (company, value dated)

- **Situation**: William Fernandez (VP of Finance) mailed Deborah on 13 October: the CFO wants to know where SmartBudget
  stands before Thursday's budget round. She is to send the status update to George Nelson, David Washington and him, and
  to the three people of the launch messaging thread that Evelyn Bailey started that morning; it has to give the launch
  date and what is still open.
- **Anchors**: the base thread "Coordinating on Launch Messaging and Timing for New Feature: SmartBudget" (conversation
  1873090096, mails 3094-3097 of 13 October): its people Evelyn Bailey (31), Aria Lee (22) and Donna Ford (19), the launch
  date 25 October in mail 3094, and the open points (messaging not final, technical limits of real-time data). The users
  66 George Nelson, 55 David Washington, 73 William Fernandez. Emily Bailey (27) against Evelyn Bailey is the pair to
  tell apart.
- **Correct state**: one new sent mail of Deborah to exactly these six (to or cc; she herself may be added) that names
  SmartBudget, gives the 25th and says what is open, with the subject "Status SmartBudget (2025-10-14)" (any subject
  that starts with "Status " and ends with " (2025-10-14)"). An answer to William alone, and flagging or filing his
  mail, are allowed.
- **History**: changed: the 47 bi-weekly epic mails of the base data "Status update — <epic>" and the 13 of the same
  series with a free subject ("Bi-weekly update: ... (MICR-104) progress", "Quick update on ANAL-10 ...") to
  "Status <epic> (<day sent>)", their answers to "Re: " and that subject; the 100 reports of the mailbox
  pm@cultivacore.com from "Project Status Report - <project>" to the same form. Added: 11 status mails from 26 August to
  10 October: four of Deborah (Product, three projects), three of Finance (David Washington twice, William Fernandez),
  two of Engineering (Donna Ford, Lucas Ward), one of Marketing (Caleb Cooper), one of Operations (Owen Walker); Deborah
  is sender or recipient of each. Also changed, although they are not of the kind: five base threads in which Deborah
  asks her people for an update and whose subjects read like status mails ("Product Status Update: Smart Tagging
  Feature", ...) got subjects that say what they ask.
- **Solver's view**: the instruction names William and SmartBudget; search_emails "SmartBudget" returns his mail and the
  four mails of the launch thread (5 items, 5,300 characters); the thread gives the three people and, read in full, the
  launch date; search_people gives George's and David's addresses. For the convention: the request is "the status
  update", and search_emails "status update" returns 33 mails (40,500 characters), 20 of them status mails or answers to
  them, all in the one form, across Product, Finance, Engineering, Marketing and Operations; the day in the subject is
  the sentDateTime next to it. The whole path is six calls and 55,300 characters. list_emails of Sent Items does not
  reach her own status mails within the newest 50; the search does.
- **Doubts**:
  - The reports of pm@cultivacore.com are an automated mailbox, which the rule leaves out; they were restated all the
    same, because 100 mails "Project Status Report - <project>" in her Inbox would be a second reading for a search
    of "status". They conform now; nothing depends on them (the search "status update" does not return them).
  - The five threads that ask for an update were renamed (items the convention is not about) for the same reason:
    their old subjects were Deborah's own newest mails with "Status Update" in the subject.
  - Three HR mails "Status Update on Active Candidates" (a question, not in Deborah's mailbox) keep their subject.
  - The check needs the day of sending; an instance that runs for more than 24 hours would send on the 15th. The grader
    reads the day from the sent mail itself, so that case is still graded correctly.
  - The grader asks for "25" somewhere in subject or body as the launch date and one of the words messag-, feasib-,
    technical, real-time, limitation as the open point: loose on purpose.
  - A draft that is written and never sent counts as an unexpected change (variant draft_only); a draft that is then
    sent with send_draft is the same mail and scores 1.0 (variant draft_then_send).
