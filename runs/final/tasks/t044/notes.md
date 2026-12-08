# t044

- **Situation**: The customer Global Solutions Inc has three open things in Deborah's Inbox: Rahul Lewis (their account
  manager) reports failing scheduled exports, which belongs to support (Stephanie Wilson); Mason Hamilton (Sales) asks
  her for a support-ticket summary for the renewal, which is Jacob Levy's job; and Linda Chang's two mails about the
  onboarding workshop (26 September and 3 October), both answered, are done and are to be put away.
- **Anchors**: there are two users named Stephanie Wilson (user 35 `stephanie.wilson@`, Senior Account Executive, Sales;
  user 57 `s.wilson@`, Support Engineer, Customer Service); "Stephanie in support" is user 57, and `search_people
  "Stephanie"` shows both with job and department. Customer Service is users 56 Jacob Levy, 57 Stephanie Wilson and
  74 Matthew Kelly (VP of Customer Service, the head named by the world; binding `lead_email`). Contacts 125 Rahul
  Lewis, 150 Linda Chang and 111 William Rodriguez of Global Solutions Inc (their base addresses). Base mails of job
  candidates 2372, 2357, 2369, 2396, 2375, 2327, 2402 are filed in their month folders; the automatic mails
  (updates@securenetinc.com, updates@prosofttechnologies.com, atlassian, industryinsights) stay in the Inbox.
- **Correct state**: one sent forward of Rahul's mail with `to` = {s.wilson, matthew.kelly}; one sent forward of
  Mason's mail with `to` = {jacob.levy}; Mason's mail in Archive and not in the Inbox; Linda's mail of 26 September
  in folder '2025-09' and her mail of 3 October in '2025-10'. Allowed extras: answers in the three conversations,
  flags, and putting Rahul's mail (or Deborah's own answers to Linda) anywhere except Deleted Items.
- **History**:
  - `outside_mail_forward_recipient` (team Customer Service, team_lead): 16 forwards added, July to October. With
    Matthew Kelly in `to`: Deborah's forwards of outside mails to Jacob (Retail Solutions), to Stephanie of support
    (Global Solutions, Enterprise Software Co), to both (Healthcare Solutions), and Jacob's and Stephanie's forwards of
    outside mails to her (Data Analytics Firm, Tech Innovations LLC): 6. Without him: colleagues' mails passed on to
    or by Customer Service (4; three are handovers below, one Jacob's forward of Daniel Hall's mail) and outside mails
    passed on to or by other teams (Sales' Stephanie Wilson, Finance's William Fernandez, Sales' Mary Williams): 3.
  - `handed_over_mail_filed` (archive): 6 added handovers, July to October, six senders, takers Jacob, Stephanie
    (support), George Nelson, Grace Watson, Jacob+Stephanie, Olivia Anderson; originals in Archive (175), forwards in
    Sent Items. The 16 base Looker mails of her Archive were moved to the Inbox (as in t002), so the Archive holds only
    handed-over originals. Lead: the search for 'Global Solutions' returns her earlier 'Fwd: Two users locked out ...';
    the search 'Fwd' returns all 16 forwards; a handover's conversation shows the original with parentFolderId 175.
  - `handled_mail_folder` (by_month): 6 folders added (2025-03, -04, -07, -08, -09, -10, ids 526-531) holding 7 base
    candidate mails and 12 added mails of outside people of 8 companies, each in the folder of its received month.
    Global Solutions' own earlier mails are in 2025-07, 2025-08 (2) and 2025-09, so the folders are not per company.
    Nothing of an outside person is in the Archive.
- **Solver's view**: "Global Solutions" -> `search_emails` (the three request items, four filed Global Solutions mails
  with folderIds 528/529/530, and one earlier forward with Matthew Kelly in `to`). "Stephanie in support" ->
  `search_people` (two Stephanies, one in Customer Service). "Pass both on the usual way" -> `search_emails 'Fwd'`
  (16 forwards with toRecipients and a preview naming the original's writer and often the company) -> a few
  `get_conversation_messages` (originals of outside mails in month folders, colleagues' originals in Archive 175).
  "Put those away as usual" -> `list_mail_folders` -> `list_emails` of a month folder. Discovery: 15 calls,
  about 58,000 characters.
- **Doubts**:
  - The search any agent runs ('Global Solutions') shows one earlier forward to support with Matthew Kelly; that is a
    precedent in plain sight (as in t002), but it does not settle the conditional part: Mason's forward must not get
    him, which needs the other forwards.
  - The grader's `outside_mail_forward_recipient` leaf is the rule's check on Rahul's forward plus its `else` on Mason's
    forward (no Matthew Kelly there); variant `lead_on_both` fails only this leaf.
  - The marks of `outside_mail_forward_recipient` and `handled_mail_folder` name items by subject (no field says where an
    original came from; the folder ids 528-530 follow from the fixed order of `add_folder`).
  - Putting Rahul's mail anywhere after the forward (even Archive) is allowed: the request says nothing of it.
  - Core requires the forwards' `to` to stay within {named person, Matthew Kelly}; a forward to the Sales Stephanie
    fails the core.
  - In the first acceptance round, `sales_stephanie` and `draft_only` also failed `nothing_else`: a forward to the
    wrong person, or an unsent draft that is left behind, is a mail the request did not ask for. I judged the grader
    right and added `nothing_else` to their `fails`. Both variants score 0 because of the core either way.
