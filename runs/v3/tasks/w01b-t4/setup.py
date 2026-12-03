def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Could you set up the next Marketing Sync for Tuesday 21 October? Any time "
        "between 13:00 and 16:30 UTC works for me, as long as it fits around your own "
        "calendar. We need 45 minutes.\n\n"
        "Please invite me (dorothy.bryant@cultivacore.com), Lisa White "
        "(lisa.white@cultivacore.com), Thomas Mitchell (thomas.mitchell@cultivacore.com) "
        "and Mary Williams (mary.williams@cultivacore.com) from Sales, who is joining us "
        "for this one.\n\n"
        "Thanks,\nDorothy"
    )
    mid = w.add_mail("dorothy.bryant@cultivacore.com", "Next Marketing Sync", body,
                     "2025-10-13 15:20", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": mid}
