D = "@cultivacore.com"
ENG = ["jackson.carter", "amelia.brown", "mark.peterson", "mark.clark", "karen.robinson", "cameron.wang",
       "aria.hamilton", "richard.foster", "amelia.hill", "dorothy.bell", "andrew.torres", "mary.ford",
       "jessica.fernandez", "lily.lopez", "ella.chen", "nancy.ali", "james.henderson", "donna.ford"]


def apply(w):
    attendees = [ENG[(45 * 3 + k) % len(ENG)] + D for k in range(4)]
    event_id = w.add_event("Engineering Sprint Planning", "2025-10-20 10:35", "2025-10-20 11:35",
                attendees=attendees, location='{"displayName": "Room 4"}',
                description="Plan the next sprint: goals, capacity and carry-over from the last one.")
    mail_id = w.add_mail("donna.ford" + D, "Moving Sprint Planning",
               "Hi Deborah,\n\nCould we move Engineering Sprint Planning from Monday 20 October to Thursday 23 October? "
               "Most of the team is free that day between 10:00 and 14:00 UTC, so anything inside that window works for us. "
               "Please keep the same attendees.\n\nThanks,\nDonna",
               "2025-10-13 15:20", to=["deborah.hamilton" + D])
    return {"request": mail_id, "meeting": event_id}
