# t008

- **Situation**: Ethan Coleman (Sales) mailed Deborah on 13 October: David Davis of Titan Agtech wants a
  45-minute roadmap session before signing, on Tuesday 21 October between 13:00 and 16:00 UTC, with "the same
  people who were in the contract review on 22 September" plus Deborah. Deborah has a meeting at 14:30-15:45
  that day, so only a start between 13:00 and 13:45 fits.
- **Anchors**: event 372 "Contract Review: Titan Agtech Services Subscription" (22 September; attendees Ethan
  Coleman, David Davis `david.davis@apple.com`, Aria Lee) gives the people; event 637 "Final Go-to-Market Review
  Before Product Launch" (21 October 14:30-15:45, Deborah accepted) cuts the window.
- **Correct state**: one new event on 21 October, 45 minutes, start 13:00-13:45 UTC, attendees Deborah, Ethan
  Coleman, Aria Lee and David Davis, `categories` with "External". The invitation mail the application writes,
  an answer to Ethan and a read mark or flag on his mail are allowed; a second event is not.
- **History**: `customer_meeting_category` (company): the 48 base events with somebody from outside the company
  that are no interviews (all deals of Sales, 2024-07 to 2025-10-13) were changed to `["External"]`; 17 events
  were added (14 past from 16 July, 3 coming: 16, 21 and 23 October) by Sales, Product (two by Deborah herself),
  Customer Service and Engineering, 15 online at "Microsoft Teams Meeting" like the base ones and 2 in a room.
  The 72 interviews with candidates and all internal meetings keep no category.
- **Solver's view**: the instruction names Ethan's mail and Titan Agtech -> `search_emails` "Titan Agtech"
  (newest hit) -> `view_email` -> the calendar of 22 September for the people (shows two customer meetings with
  the category) -> the calendar of 21 October for the free slot (shows a third, and the 14:30 clash) -> the last
  week (six more). The discovery path is 5 calls, about 140,000 characters. Looks of one week, 2 weeks, 3 weeks,
  30 days, 2 and 3 months back each show at least 3 customer meetings in the part that is not cut off.
- **Doubts**:
  - The probes pick the precedents by the location "Microsoft Teams Meeting" (in this company only customer
    meetings have it), because customer meetings share no word in their subjects. The two in-room customer
    meetings (11 September, 3 October) are therefore not counted by the probes, although they carry the category.
  - The times in Ethan's mail are given as UTC, as the calendar stores them.
  - Aria Lee's and Ethan's free time cannot be seen in full through the tools; the mail says that the afternoon
    works for all of them, and the grader checks only Deborah's own calendar.
  - The base contacts carry the categories "Internal"/"Employee" also for people of other companies; that is the
    contacts area and no tool of the calendar shows it.
