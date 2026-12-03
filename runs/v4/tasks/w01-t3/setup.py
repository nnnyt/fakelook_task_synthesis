"""w01-t3: Emily Bailey's mail of 13 October that asks Deborah for the post-launch review of the saved filters launch."""


def apply(w):
    # The window Emily gives (Tuesday 21 October, 13:00-16:00) holds a meeting of the base data
    # that Deborah attends: 'Final Go-to-Market Review Before Product Launch', 14:30-15:45.
    w.one("select id from calendar_events where title = 'Final Go-to-Market Review Before Product Launch' "
          "and startDateTime = '2025-10-21T14:30:00Z' and endDateTime = '2025-10-21T15:45:00Z'")
    request = w.mail.add_mail(
        "Saved filters, two weeks in",
        "Hi Deborah,\n\n"
        "saved filters have been live for two weeks now, and the first adoption numbers and the "
        "support tickets are in. Time for the post-launch review, and you run these.\n\n"
        "Could you put it on the calendar for next Tuesday, 21 October? 45 minutes are enough. Lisa, Mark, "
        "Isaac and I (all on this thread) can do any time between 13:00 and 16:00 that day; outside of "
        "that at least one of us is out.\n\n"
        "Thanks,\nEmily",
        "emily.bailey@cultivacore.com",
        [w.me["email"], "lisa.white@cultivacore.com", "mark.peterson@cultivacore.com", "isaac.white@cultivacore.com"],
        sent="2025-10-13 10:20")
    return {"request": request}
