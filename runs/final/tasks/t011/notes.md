# t011: broad_mail_importance (company, conditional, value low)

- **Situation**: David Washington (Finance Manager) mailed Deborah on 13 October: he needs the Q4 reforecast numbers of the
  product cost centre owners by Friday 24 October and asks her to write to them in her own words (his last paragraph is for
  her only, so a forward is not what he wants). He names nine product managers and says that Oliver and Evelyn have handed
  in already, which leaves seven recipients.
- **Anchors**: the users 25 Gabriel Lopez, 26 Richard Bennett, 27 Emily Bailey, 28 Lisa Lewis, 30 Michelle Garcia,
  32 Madison Gomez, 33 Ethan Bryant (their addresses, through search_people); 29 Oliver Baker and 31 Evelyn Bailey are left
  out (Evelyn Bailey against Emily Bailey is the pair to tell apart); 55 David Washington.
- **Correct state**: one new sent mail of Deborah that reaches exactly these seven (David or Deborah may be added), speaks
  of the reforecast or budget, gives the 24th and names David as the place the sheets go to, with importance low. An answer
  to David and flagging or filing his mail are allowed.
- **History**: 14 mails of the base data that company users wrote to six or more people (sprint retros and review
  preparation, non-replies) changed to low; they are outside her Sent Items (only search_emails without a folder shows the
  past ones). Added: 8 mails of Deborah to 6, 7, 8, 9, 11, 12, 15 and 30 people from 16 September to 13 October (low),
  3 mails of hers to five people (normal); 5 mails of colleagues in Sales, Finance, Engineering, Marketing and Operations
  to 8 to 22 people that include her (low), and 3 mails of the same colleagues to two or three people (normal). The base
  data's many mails of hers to one to four people are normal, also those with "Urgent" or "Critical" in the subject.
- **Solver's view**: the instruction names David and the "Q4 budget reforecast"; search_emails with these words returns
  his mail alone, view_email gives the text with the nine names; search_people gives each address. Asked to send a mail to
  a group "the usual way", the assistant lists her Sent Items: the newest 50 (56,000 characters) hold four of her mails to
  6 to 12 people, all low, among 46 mails to at most five people, all normal; one of the four is among the newest 10. The
  whole path is 10 calls and 64,000 characters.
- **Doubts**:
  - A tool result has no field for the number of recipients and a mark's `select` can only test for a text, so
    `evidence.json` names the precedents and the items of the other sort by their subjects. Mails that a solving agent
    reads beyond these (older base mails, the retros that only search finds) are not counted by the marks.
  - The base data's bulletins from addresses that are no users (hr@, ceo@, it@, pm@, security@, sales-leadership@
    cultivacore.com; to 10 or 74 people; none among the newest 50 of her Inbox) stay normal, as the rule's evidence
    says for senders outside the scope. An agent that reads far back in the Inbox sees them next to the colleagues' low mails. Both
    readings (the company's people do it, or only Deborah does it) give the same answer for a mail that Deborah sends.
  - Replies to broad mails in the base data (sprint retro threads) stay normal: the tools cannot set it on a reply.
  - The grader asks for one mail to the group; seven single mails fail the core. It does not check that the 4% remark,
    which David marked as for her only, stays out of the mail (a check for an absent text is not allowed); the variant
    `forwarded` therefore passes the core and fails only the convention.
