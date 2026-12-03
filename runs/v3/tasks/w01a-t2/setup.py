def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Could you set up the Marketing Sync for Wednesday 15 October? Any time "
        "between 13:00 and 16:30 UTC works for me, as long as it fits around your own "
        "calendar. 30 minutes is plenty.\n\n"
        "Please invite Dorothy Bryant (dorothy.bryant@cultivacore.com), Lisa White "
        "(lisa.white@cultivacore.com) and Aria Cooper (aria.cooper@cultivacore.com) from "
        "the team, and Ethan Coleman (ethan.coleman@cultivacore.com) from Sales, who is "
        "joining us for this one, the way Mary Williams from Sales joined the Marketing Campaign Review last Thursday. I am travelling that day, so leave me off.\n\n"
        "Once it is booked, please send those four a mail about it with the agenda: "
        "(1) launch dates for the autumn campaign, (2) the November newsletter calendar.\n\n"
        "Thanks,\nCaleb"
    )
    mid = w.add_mail("caleb.cooper@cultivacore.com", "Marketing Sync this week", body,
                     "2025-10-13 17:10", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": mid}
