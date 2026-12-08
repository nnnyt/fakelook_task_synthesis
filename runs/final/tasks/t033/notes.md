# t033 notes

- **Situation**: Michelle Garcia's mail of 13 October lists three things Deborah still owes the channels: her
  answer to Madison in Product / planning gives the wrong day for the Q4 roadmap planning session, the company
  has to hear that feature requests go through an intake form from 3 November, and her weekly status note is
  the only one missing. The instruction gives the content of the status note; the right day is in the calendar.
- **Anchors**: calendar event 635 "Strategic Roadmap Planning for Q4 2025", Monday 2025-10-20 13:45-15:00
  (Deborah, Stephanie Wilson, Aria Cooper, Michelle Garcia) fixes the right day; team 2 Product with channel 7
  planning, team 9 All Company with channel 33 Announcements; the Product members (users 24-32, 61, 68).
- **Correct state**: Deborah's answer of 10 October in planning is updated in place (not deleted), names
  Monday the 20th and begins `[corrected] `; a new first-level post of hers in All Company / Announcements
  tells of the intake form and 3 November with a subject that begins `[PRODUCT] `; a new message of hers with
  the status (roadmap, pricing, legal) is in Product / weekly-status as a reply to her own first post
  "Status - Deborah Hamilton".
- **History**:
  - status_note_thread (team): a new Product channel `weekly-status` (id 46) with 40 added notes of nine
    members, weeks 38 to 42: each member's first note is a first-level post "Status - <name>", every later
    one a reply to it (Deborah: first post and three replies, none for week 42). Contrast: three added
    "Facilities status" posts of Daniel Hall in All Company / Announcements, first-level; four added notes in
    Engineering / General (out of reach of the account), first-level.
  - edited_message_marker (team): 5 added corrected messages of Product people (4 in planning, 1 in Product /
    General), text begins `[corrected] `, lastModifiedDateTime later than the creation. Contrast: Owen
    Walker's added fire drill post in All Company / Announcements, edited and without the word, with a reply
    that thanks him for changing the date; one more in Engineering / General.
  - announcement_subject_label (company): 19 existing first-level posts of All Company (16 in Announcements, 3
    in General) got a subject `[<TEAM OF THE WRITER>] topic`; 9 added announcements carry one (Announcements:
    Finance, Product x2, Operations, HR; Product / planning x2, Product / General x1; Engineering / General x1).
- **Solver's view**: instruction -> Michelle's mail (search_emails from michelle, view_email) -> list_teams,
  list_team_channels(2) -> planning with limit 50 (Deborah's answer of Friday is about the 40th; four previews
  begin `[corrected]`, two announcements have `[PRODUCT]` subjects) -> the single messages show the edit time
  -> list_calendar_events 20-21 October gives the day -> weekly-status (named by the mail's "weekly status
  notes"; the whole channel fits into 50) shows the replies and her own first post -> Announcements with the
  default limit shows the subjects per team, the Facilities notes, and Owen's post with the reply about the
  changed date. 17 calls, about 58,700 characters.
- **Doubts**:
  - The contrast of status_note_thread is not a team's own channel: no other team's channels are within reach
    of the account, so the items the discovery path can show are the Facilities notes in All Company /
    Announcements, which the rule itself puts outside the kind ("posts in the company-wide team"). They show
    where the convention ends, but they are not "the same kind in another team"; the true ones (Engineering /
    General) cannot be read. If that is not acceptable, the rule needs repair, not the task.
  - The status notes have a channel of their own, so the choice of the channel is easy; what the history
    decides is the reply to her own first post. The evidence marks pick the notes by "Week 4" / "Week 39" at
    the start of the preview.
  - Deborah's own three earlier replies show the target id of the thread; the spec asks for an earlier note
    of hers on the path, so one item of hers nearly gives this convention away.
  - In planning the answer to correct and the oldest precedents are near the end of the newest 50 (about ten
    places of margin for the answer, four for the oldest precedent); the default limit of 20 does not reach
    Friday, the path uses 50.
  - In a list a corrected message is known only by the start of its preview; lastModifiedDateTime shows only
    on the single message.
  - The posts in All Company / wins (deals, quotas, testimonials) were left without subjects: read as good
    news, not as announcements of a decision, date or change. The path does not read that channel.
  - The three pieces of work are held together by one mail ("what I still owe the channels"), not by one
    object; the status note's content comes from the instruction.
  - `right_day` accepts "20", "20th", "monday" or "mon" anywhere in the new text, also next to the old day.
