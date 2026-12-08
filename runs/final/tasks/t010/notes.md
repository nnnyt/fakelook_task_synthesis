# t010

- **Situation**: Gabriel Lopez (Product) mailed Deborah on 13 October: put a note in the company's
  Announcements channel that Friday's customer feedback session on Admin Portal usability is open to
  listeners, with the start time from her calendar, and that people tell him by Thursday. The
  instruction only points to the mail and says "the way we usually do it".
- **Anchors**: calendar event 644 "Gather Customer Feedback on Admin Portal Usability"
  (2025-10-17 15:30-16:15 UTC) gives the start time; event 646 "Analyze Competition and Market Position
  for Admin Portal" (same Friday, 15:45) is the wrong one to copy. Team All Company (9), channel
  Announcements (33); the Product team's members (team 2) are who the convention is about.
- **Correct state**: exactly one new first-level channel message by Deborah in All Company /
  Announcements whose text begins "Product: " and names the session, Friday/17, 15:30 (or 3:30 pm) and
  Gabriel. A mail answer to Gabriel and a flag or a move of his mail are allowed; nothing else changes.
- **History** (`company_post_team_mark`, conditional, scope team): 25 existing first-level posts of
  Product members in All Company channels changed to begin "Product: " (24 in General, 1 in random; only
  10364 of 25 September is among the newest 50 of General). Added in Announcements: 6 first-level posts
  of six Product members (11 June to 29 September, Deborah's own among them), 2 first-level posts of
  other departments (HR, Operations) written the ordinary way, 4 replies without a mark (two of them by
  Product members). Other departments' existing posts in Announcements are untouched and are the
  contrast; the Product channels are untouched and are the other sort (no mark).
- **Solver's view**: instruction -> Gabriel's mail (search by sender, open it) -> the calendar of
  17 October for the start time (two events, 6,300 characters) -> list_teams, list_team_channels(9) ->
  get_channel_messages(9, 33, limit 50): the previews start with "Product: " for six writers and not for
  the others -> list_team_members(2) shows that those six are the Product team -> a Product channel shows
  the same people writing without it. Nine calls, about 41,000 characters. With the default limit of 20
  the Announcements listing still shows all six precedents (they are the newest messages of the channel).
- **Doubts**:
  - A listed channel message has no channel field, so the marks of `evidence.json` tell "in All Company"
    from "in a Product channel" by writer and month (before October = All Company, because the Product
    channels list only messages since 9 October), and leave out replies with `exclude: {"replyToId": ""}`.
    It holds for everything the tools can list in this world, but it is an indirect mark; for the same
    reason no precedent is dated in October.
  - Precedents (June to September) and the Product-channel posts (October) are not from the same days:
    the busy Product channels show four days only.
  - The grader reads the start time as 15:30 / 3:30 pm (the calendar's UTC time); an agent that converts
    to another time zone would fail the core.
  - An agent could read "Product:" as a topic label for product news instead of the writer's team; both
    readings give the same post here.
  - A single post that went to the wrong channel fails the core only; the grader does not also count it
    as an unexpected change (a second post is one).
