**Situation**: Gabriel's mail (10-13) asks for the Product Team Sync on Wed 15 Oct (13:00-17:00 UTC, 45 min, with Gabriel, Richard, Emily, Lisa) and for an agenda mail to the four. The meeting is under 48 h away.

**Anchors**: event 633 (Comprehensive Launch Planning, Deborah attends, 15 Oct 13:45-15:30) blocks the middle of the window; Product Team Sync events 629/634/573 etc. and Product announcement mails (e.g. 6901, 6896, 6891) are the precedents; Product team id 2, channel planning (7).

**Correct state**: one new Product Team Sync on 15 Oct inside the window, 45+ min, no overlap with 633, attendees Deborah + the four; one announcement mail (not the auto invitation) to the four with the three agenda points and subject starting 'Short notice: '; one post in channel planning (7) naming the meeting.

**Solver's view**: instruction -> Gabriel's mail (search_emails 'Product Team Sync' / view_email) -> calendar listing of last week shows every Product Team Sync body ending 'Announced in #<channel>' (lead to the channel; list_teams, list_team_channels give ids) -> search_emails 'calendar invitation' for last week shows announcement subjects, 'coming up fast' ones carry the marker, 'coming up on' ones do not. Discovery is 7 calls, about 118k characters in total; no single result is cut.

**Doubts**: the agenda mail is requested by Gabriel, so the announcement is not a convention; only its subject is graded. The short-notice marker is seen on the same-kind past Syncs (all short) and the contrast comes from other teams' announcements via the 'calendar invitation' search. Recipients are named in the mail.
