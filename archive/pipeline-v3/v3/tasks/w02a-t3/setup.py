def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Can you set up the Product Team Sync for this Wednesday, 15 October? Any slot between "
        "13:00 and 17:00 UTC works for us, 45 minutes is enough. Please invite me, Richard Bennett, "
        "Emily Bailey and Lisa Lewis.\n\n"
        "Once it is set up, please also send the four of us a mail with the agenda, so everyone "
        "comes prepared:\n"
        "1. Q4 roadmap status\n"
        "2. Blockers for the admin portal launch\n"
        "3. Demo prep for Friday\n\n"
        "Thanks,\nGabriel"
    )
    mid = w.add_mail("gabriel.lopez@cultivacore.com", "Product Team Sync this week", body,
                     "2025-10-13 16:20", to=["deborah.hamilton@cultivacore.com"])
    return {"request": mid}
