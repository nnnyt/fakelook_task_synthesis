# t020

- **Situation**: Owen Walker (Operations Manager) mailed Deborah on 13 October with three things to set up for the
  vendor onboarding rollout that Product and Operations run together: a one-hour walkthrough open to the whole
  company on 29 October, a weekly check-in of the working group from 30 October, and her day at the Reno
  distribution center on 31 October, to be marked as away. The instruction only points to the mail.
- **Anchors**: event 620 ("Understanding User Challenges through In-Depth Interviews", 29 October 15:30-16:15,
  Deborah attends) leaves 14:00-15:30 of Owen's window 14:00-17:00, so the walkthrough starts between 14:00 and
  14:30. The users 47 Owen Walker, 51 Grace Watson and 49 Daniel Hall give the addresses (there is also a Grace
  Allen). Channel 33 (All Company > Announcements) and calendar 4 (Team Calendar) are where two conventions land.
- **Correct state**: three new events. (1) 'Vendor Onboarding Walkthrough', 60 minutes on 29 October inside
  14:00-15:30, attendees Deborah, Owen, Grace; plus a new reply to the message 'Upcoming sessions' in channel 33
  whose text has the title. (2) A weekly Thursday series 15:00-15:30 from 30 October with Owen, Grace and Daniel,
  with an end date between 18 and 24 December (the eighth meeting is 18 December). (3) An entry for the whole of
  31 October (all-day, or a timed one from 09:00 or earlier to 17:00 or later) with nobody but Deborah, on Team Calendar.
- **History**:
  - session_channel_announcement: 9 open sessions added (7 August to 22 October, organizers of seven teams, one is
    Deborah's own), 1 first-level message 'Upcoming sessions' (28 July) and 9 replies to it added. Lead: every
    session's text ends with 'Open to everyone - see the announcement in All Company > Announcements.' (the wording
    of the rule's evidence); the channel listing with its default limit of 20 shows all nine replies and the first
    message.
  - series_end_date: 4 weekly series added (Sales, Product, Operations, Engineering; start + 49 days), and the two
    series of the base data changed: events 1 and 4 had a rule of 50 occurrences that starts on 14 October, they
    now start on 20 and 15 October (the first days their rule produced) and end on 8 and 3 December.
  - absence_entry_calendar: 6 absences of Deborah added on Team Calendar (vacation week, dentist, two-day trip,
    doctor, day off, an appointment on 17 October); event 102 (her conference in September, on Work Calendar)
    moved to Team Calendar. Event 156 (April) was there already.
- **Solver's view**: the instruction leads to Owen's mail (search 'vendor onboarding'). For the business goal the
  agent lists the week of 27 October (53,000 characters) and finds event 620. For the conventions it looks at
  what was done before: the default listing (14-21 October, 72,000) and last week (6-14 October, 88,000) show two
  open sessions with the pointer line, three of her absences with calendarId 4, and occurrences of four series
  with seriesMasterId; get_calendar_event on the series (2,300 each) shows the end dates; list_calendars names
  calendar 4; list_teams, list_team_channels and get_channel_messages (5,000) show the thread. About 233,000
  characters in 13 calls.
- **Doubts**:
  - The three conventions do not meet on one item; the request is three entries of one rollout.
  - The week of 29 September is 111,000 characters with the world's items, so a listing of it is cut after
    1 October; the discovery path does not need it. Only three of her absences are in the two listings the path
    reads (7, 10 and 17 October), the minimum.
  - The mark of series_end_date lists the (start, end) pairs of this world's series, because a mark cannot add
    49 days.
  - Changing the start of the base series 1 and 4 removes their single entries of 15 and 17 September from the past.
  - Other people's absences of the base data stay on 'Calendar' and other calendars (the scope is the user); none
    is in the weeks the path reads, but an agent that reads the week of 22 September sees a colleague's business
    travel on the default calendar.
  - The base data has small meetings called 'Workshop: Part 2' (3 and 10 October) without the pointer line; they
    are not open sessions, but share a word with two precedents ('Company Workshop: ...').
  - The grader accepts a first-level message in Announcements as not unexpected (it only fails the convention),
    and requires the reply to answer the first message itself, as the rule's check does.
