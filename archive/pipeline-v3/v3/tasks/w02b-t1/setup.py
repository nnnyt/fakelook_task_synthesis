def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Could you set up the next Product Team Sync for Tuesday 21 October? Any time "
        "between 13:00 and 16:30 UTC works for me, as long as it fits around your own "
        "calendar. 30 minutes is plenty.\n\n"
        "Please invite Gabriel Lopez (gabriel.lopez@cultivacore.com), Emily Bailey "
        "(emily.bailey@cultivacore.com) and Lisa Lewis (lisa.lewis@cultivacore.com). "
        "I will be out that day, so no need to include me.\n\n"
        "Thanks,\nRichard"
    )
    mid = w.add_mail("richard.bennett@cultivacore.com", "Next Product Team Sync", body,
                     "2025-10-13 16:40", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": mid}
