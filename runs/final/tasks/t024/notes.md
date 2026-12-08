# t024 notes

- **Situation**: Deborah posted in All Company / Announcements (10 October) that Product's market validation
  session for the recommendation engine release is on "thursday the 23rd"; Evelyn Bailey's mail of 13 October
  says the day is wrong and that the right one is the day of the invite in the calendar. The assistant has to
  correct the post in place, with the day taken from the calendar event.
- **Anchors**: calendar event 630 "Market Validation for Recommendation Engine Release", Tuesday 2025-10-21
  10:15-11:30 (Deborah and Evelyn Bailey are attendees) fixes the right day; team 9 All Company, channel 33
  Announcements; Evelyn Bailey (Product).
- **Correct state**: the one post of Deborah is updated (not deleted, no second first-level post), still the
  announcement (session / release and Evelyn named), gives Tuesday the 21st, and its text begins with
  `EDIT: `; lastModifiedDateTime is set by the tool.
- **History**: edited_message_marker (company): 4 existing messages changed to corrected ones (5781 and 5280 in
  Announcements by Marketing / HR people, 9971 in All Company / General, 21384 in Product / General), 2 added
  corrected posts in Announcements (Finance 12 September, Operations 30 September), plus 2 ordinary posts and
  replies without the marker. Every corrected message has lastModifiedDateTime later than createdDateTime; no
  unedited message carries the marker.
- **Solver's view**: instruction -> Evelyn's mail (search_emails from evelyn, view_email) -> list_teams,
  list_team_channels -> get_channel_messages of Announcements with the default limit (20 messages, 4,745
  characters): Deborah's post and three corrected posts whose preview begins with the marker;
  get_channel_message on them shows lastModifiedDateTime later than createdDateTime, on an ordinary post not.
  The day comes from list_calendar_events for the week of 20 October. The discovery path reads 77,299
  characters in 11 calls (most of it the calendar week).
- **Doubts**:
  - The list of a channel does not return lastModifiedDateTime, so in the list the marker is seen only as the
    start of three previews; an agent that does not open one of them could read it as part of the text. The
    posts around them without it, and the single-message view, make the reading unique.
  - Only three precedents are in the default 20 of the channel (the fourth, 5280, is the 22nd; limit 50 shows it).
  - The precedents outside Announcements (All Company / General, Product / General) are not on the discovery
    path; they are there so that the convention is the company's and not the channel's.
  - `right_day` accepts "21", "21st", "tuesday", "10/21" or "21/10" anywhere in the new text; a text that
    keeps "the 23rd" and also names the 21st ("not thursday the 23rd") passes, on purpose.
