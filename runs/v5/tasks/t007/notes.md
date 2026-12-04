# t007

**Situation.** Caleb Cooper (Marketing Manager) mailed Deborah on 13 October: Cloud Services has a new
Marketing Director, Marta Kowalczyk, the team's counterpart for a joint webinar series; he asks for a
contact card for her. The mail gives her mail address and direct line and says that her postal address
is the one on Michael Miller's card; it says nothing about how the card is titled or filed.

**Anchors.**
- Contact 97, Michael Miller (company Cloud Services Inc, no department, an employee card): his
  businessAddress, 8466 First St, Boston, is the office address of the new card.
- The 9 outside cards of Cloud Services Inc (128, 145, 152, 192, 194, 204, 215, 216, 234): they spell the
  company 'Cloud Services Inc', while the mail says 'Cloud Services'.
- User 41, Caleb Cooper, the sender.

**Correct state.** One new contact with the address marta.kowalczyk@cloudservicesinc.com, company
Cloud Services Inc, businessAddress with street 8466 First St and city Boston, displayName
'Marta Kowalczyk (Cloud Services Inc)', department 'External - Executive'. Nothing else but new mail
(an answer to Caleb).

**History.**
- `external_contact_display_name`: the display names of all 123 outside cards were changed to
  'Given Surname (Company)'; nothing added. The other 123 cards (colleagues, and the employee cards
  without a department) keep 'Given Surname'.
- `external_executive_department`: 14 outside cards with a director title at 11 companies have
  department 'External - Executive' (the 11 'Sales Director' cards of the base data, and three cards
  whose job title was changed: 152 Andrew Silva to Partnerships Director at Cloud Services Inc, 170
  Brigitte Cook to Finance Director, 210 Chloe Barnes to Operations Director). The other 109 outside
  cards keep 'External'. The three titles were changed so that the company search shows three
  directors and the default list (first 50 by name) shows four; the base data has one in the first 50.

**Solver's view.**
- Business goal: the instruction names Caleb, yesterday and Cloud Services; `search_emails` with
  'Cloud Services' returns one mail. The mail names Michael Miller; `list_contacts search="Michael
  Miller"` returns his one card with the address.
- Both conventions: asked to add a person of Cloud Services "the way we usually do it", the assistant
  reads the cards of that company: `list_contacts search="Cloud Services"` returns 11 cards (12,900
  characters): 3 directors with 'External - Executive', 6 others with 'External', all 9 titled
  'Given Surname (Cloud Services Inc)', and the two employee cards without a department under plain
  names. `list_contacts` without arguments shows 32 outside cards, 4 of them directors, at many
  companies. The card the mail points to (Michael Miller) is not of the kind: who copies it fails both.
- The discovery path is 5 calls, 110,000 characters.

**Doubts.**
- Three job titles of the base data were changed (see History). Without that the probes of the
  conditional convention cannot find three directors in one look; it also shows the mark on director
  titles other than 'Sales Director', so that 'Marketing Director' has one reading.
- Michael Miller's card is one of the odd employee cards of the base data (categories Internal,
  Employee; company Cloud Services Inc; a user of the same name exists). The mail treats him as a
  person at Cloud Services. `search_people` for him shows the user and no address; `list_contacts` and
  `get_contact` show the card with the address.
- The display-name check is exact, so 'Marta Kowalczyk (Cloud Services)', the mail's spelling of the
  company, fails that convention (variant `company_as_in_mail`); the spec asks for the spelling of the
  cards.
- The grader does not require the phone, the job title, givenName or surname, and wants only street and
  city of the address. With two new cards for her, the core and both conventions fail.
- The variant `changes_miller_card` names contact 97 as a number: it is a base record, not one the patch
  made.
