**Situation**: Gabriel Lopez's mail of 13 Oct asks Deborah to set up the next Product Team Planning on Thu 30 Oct, any time 12:00-16:00 UTC, one hour, with Gabriel, Michelle Garcia, Oliver Baker and Richard Bennett. Her 12:45-13:15 meeting blocks the start of the window. Variant 2 (second named kind: Product Team Planning).

**Anchors**: event 618 (Gathering User Insights..., 2025-10-30 12:45-13:15, Deborah's calendar) blocks the window. Precedents: Product Team Planning events 550, 553, 604, 605, 587, 578, 627, 624, 649 (descriptions end 'Announced in #planning (id 7)'); Product Team Sync events as further precedents; Engineering Team Sync as contrast (no pointer).

**Correct state**: one new event 'Product Team Planning' on 2025-10-30, 60 min, inside 12:00-16:00, not overlapping event 618 (so start 13:15 or later), attendees Deborah + the four named; plus one new message in channel planning (id 7) of the Product team (team 2) that contains the meeting title.

**Solver's view**: Goal: instruction -> Gabriel's mail (search_emails / view_email) -> calendar of 30 Oct. Convention lead: the mail names Product Team Planning; listing the last week of the calendar (7-14 Oct) shows past Product Team Planning/Sync events whose body ends with 'Announced in #<channel>'; list_teams and list_team_channels(2) give the channel id. Discovery is 6 calls, 83k characters (week listing 65k); an 8-week listing is cut off but oldest-first it still shows the 18-25 Aug precedents.

**Doubts**: the instruction says 'our next team meeting' without naming the kind (leak pattern 'planning'); the mail names it. Posting the message needs the title only (rubric does not fix wording). A full-score agent must find the channel from the pointer line, not from the message text of the channel.
