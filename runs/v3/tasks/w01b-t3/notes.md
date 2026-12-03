# w01b-t3 notes

**Situation**: Caleb's mail (made by setup.py, 13 Oct) asks Deborah to move next Tuesday's Marketing Sync (21 Oct, 45 min, team only, starts 09:40 as the world's meetings do) to Monday 20 Oct, any time 13:00-17:00 UTC around her calendar. The request does not mention start minutes.

**Anchors**: base events 635 (Strategic Roadmap Planning, 20 Oct 13:45-15:00) and 650 (Final Go-to-Market Review, 20 Oct 17:00-18:00) both on Deborah's calendar; they leave 15:xx-16:xx as the only start slots on the offset (a: 15:05, 15:35, 16:05; b: 15:10, 15:40, 16:10). The Marketing Sync made by setup.py is a calendar-1 event Deborah does not attend (as the world's Marketing meetings); its id is returned as "meeting".

**Correct state**: the same event row (id of "meeting") on 2025-10-20, 45 minutes, inside 13:00-17:00, no overlap with 635/650, start minute 10 or 40, attendees and description untouched, no new event. update_calendar_event is called without attendees.

**Solver's view**: lead for the goal: instruction -> search_emails "Marketing Sync" -> Caleb's mail -> list_calendar_events for 20-21 Oct (shows the event id, Deborah's meetings). Lead for the convention: "as we usually do" -> list past Marketing meetings (week 6-14 Oct shows 6 Marketing events, all at :10/:40 past; a 2-month range is cut at 100k chars, oldest first, so still shows early Marketing meetings, same minutes). Discovery reads about 132k characters (one result cut).

**Doubts**: the event is on calendar 1 but Deborah is not an attendee (same as the history), so it only appears in her default listing because of the calendar. The hint phrase "the way we usually do" is the only lead to look at precedents. Moving to Monday is a different weekday from the usual Marketing Sync days (Tue/Thu), which no rule covers.
