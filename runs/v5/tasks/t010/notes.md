# t010

**Situation.** Emily Bailey (Product) mailed Deborah on 13 October: Healthcare Solutions has put a new
person, Ingrid Solberg, on the reporting pilot; she asks for a contact card for her and for a weekly
check-in, Thursdays 15:00-15:30 UTC from 23 October, with Ingrid, Emily, Gabriel Lopez and "the project
manager on their side, who is already in our contacts". The mail says nothing about how long the series
runs or how the card is titled.

**Anchors.**
- Contact 160, Kevin Daniels: the only Project Manager among the 12 cards of Healthcare Solutions; his
  address kevin.daniels@hubspot.com must be an attendee.
- Users 27 (Emily Bailey) and 25 (Gabriel Lopez): their addresses.
- The 11 External cards of Healthcare Solutions (and the 112 others) carry the display-name form.

**Correct state.** One new event that starts 2025-10-23 15:00 UTC and ends 15:30, with a weekly rule on
Thursday whose range is of type endDate with an end from 2025-12-11 to 2025-12-17; attendees exactly
Deborah, Emily, Gabriel, Ingrid and Kevin Daniels. One new contact with Ingrid's address, company
Healthcare Solutions, displayName 'Solberg, Ingrid'. Nothing else but new mail (the invitation, an
answer to Emily).

**History.**
- `series_end_date`: 9 weekly series added on the default calendar (Product, Engineering, Marketing,
  Sales, Finance, HR; four ran out between 24 September and 6 October, five are running), each with an
  end 49 days after its first meeting, on all five weekdays and at different hours and lengths. The two
  series of the base data (events 1 and 4) were rewritten from "50 occurrences" to an end 49 days after
  their start. No other weekly rule exists.
- `external_contact_display_name`: the display names of all 123 cards with department 'External' were
  changed to 'Surname, Given'; nothing added. The 123 colleague cards and the 49 cards without a
  department are untouched.

**Solver's view.**
- Business goal: the instruction names Emily, yesterday and Healthcare Solutions; `search_emails` with
  the company name returns one mail. The mail sends the agent to the contacts for the project manager;
  `list_contacts search="Healthcare Solutions"` returns 12 cards (13,500 characters), one Project Manager.
- Contact convention: that same search shows 11 External cards as 'Surname, Given' next to the one
  employee card without a department ('Jennifer Thomas'), so the agent meets the form while it does the
  lookup the mail asks for. `list_contacts` without arguments shows 23 such cards among the first 50.
- Series convention: any week listed since mid-August shows occurrences of four to six series, each with
  `seriesMasterId`; the list does not return the rule, `get_calendar_event` on the master does
  (start and recurrence.range.endDate). The last week is 93,900 characters, the coming week 76,200; a
  two-month look is cut on 26 August and still shows four series.
- The discovery path is 9 calls, 126,000 characters.

**Doubts.**
- The series convention is in sight only after the agent opens a series master; the list gives the
  reason (`seriesMasterId` on every occurrence, no rule), but an agent that only lists will not see it.
  This is how the rule describes its evidence. The probes are therefore `get_calendar_event` on ids, and
  they can only assert that the range has type endDate; that every end is exactly 49 days after the
  start is by construction of the patch (checked in the database).
- The listing of 7 to 14 October is 93,900 of 100,000 characters: close to the cut, but whole.
- The company-wide 'Weekly Team Meeting - CultivaCore' now ends on 5 November; that is the price of
  "no series breaks the convention".
- A company search shows one card without a department that keeps 'Given Surname' (an employee card
  that carries the outside company's name; the rule excludes these). Its categories are Internal,
  Employee and its notes say "Internal contact", so the two sorts can be told apart.
- The grader does not require givenName, surname, jobTitle or department on the new card, and accepts
  any meeting title.
