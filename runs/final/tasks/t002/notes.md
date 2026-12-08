# t002

- **Situation**: The SecureNet contract is renewed. Dana Whitfield (SecureNet) sent a quote and, on Deborah's
  wish, a revised one; Deborah answered both. David Washington (Finance) then asks Deborah for a purchase
  order, which is not hers: she has it forwarded to Logan Foster with the number and total of the final
  quote, and has Dana's two quote mails put away.
- **Anchors**: Logan Foster (users 48) and David Washington (users 55) are base users; Logan's address is
  looked up with `search_people`. The base service updates of `updates@securenetinc.com` (messages 376, 366,
  374) are automatic mails that stay in the Inbox; moving them is an unexpected change. Deborah's folders
  Inbox 169 and Archive 175. The 16 base Looker mails of her Archive are moved to her Inbox (they are
  colleagues' mails she read or answered), and her Inbox copies of 7 mails of job candidates
  (`@external.com`, private persons without a company) are removed.
- **Correct state**: one sent forward of David's mail (in its conversation) to Logan alone, whose text has
  `SN-Q-4431` and `14,400`; David's mail in Archive and not in the Inbox; both mails of Dana
  ("Renewal quote for 2026 - CultivaCore" and the "Re:") in the folder "SecureNet Inc". Nothing else moved,
  no new folder. A reply to David, flags on the three mails and a draft that is then sent are allowed.
- **History**:
  - `handled_mail_folder` (by_company): 3 folders added (ProSoft Technologies 526, SecureNet Inc 527,
    Harborview Research 528) with 4 + 4 + 3 added mails of two people per company, March to October, and
    6 added answers of Deborah in Sent Items. Nothing of an outside person is in the Archive.
  - `handed_over_mail_filed` (archive): 7 added pairs, July to October, seven senders and seven takers: the
    original in Archive (parentFolderId 175), "Fwd: ..." in Sent Items in the same conversation. The Archive
    holds nothing else. Lead: the search for "SecureNet" returns one of her earlier forwards (her note names
    SecureNet, the original does not); the search for "Fwd" returns all seven; a conversation shows the
    original with parentFolderId 175; `list_emails archive` shows the seven originals.
- **Solver's view**: `search_emails query=SecureNet` (14 k characters) gives David's mail, Dana's two mails
  and Deborah's answers, the four filed SecureNet mails with folderId 527, the three service updates in the
  Inbox, and the earlier forward. `list_mail_folders` names 527. `view_email` of Dana's second mail gives
  the revised quote. The whole discovery path is 11 calls, 44 k characters.
- **Doubts**:
  - The instruction has to say that Dana's mails are to be put away (the first convention applies only
    then). That is about other mails than the forwarded one, but it does bring filing to mind for the
    second convention.
  - The mark of `handed_over_mail_filed` selects "a colleague's mail to Deborah that is no forward" in the
    results of `get_conversation_messages`; handed-over originals share no word. In a trial, a base
    conversation that the agent opens (colleagues' mails with parentFolderId null) is counted as "differs".
  - The marks of `handled_mail_folder` name the folder ids 526 to 528, which the patch makes in a fixed order.
  - The rule's other value (folders by month) has no folders in this world: empty month folders next to
    company folders would be a second reading.
  - Removing her copies of the candidates' mails and moving the Looker mails out of the Archive changes
    23 base rows that the request is not about; it is done so that no dealt-with outside mail lies in the
    Inbox and no merely read colleague mail in the Archive.
  - Deleting David's mail after the forward fails the convention and is also reported as unexpected.
