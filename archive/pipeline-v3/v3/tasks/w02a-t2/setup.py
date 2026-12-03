def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Could you send out this week's Product weekly update? Please use the subject "
        "\"Weekly update (Product team)\" and send it to Gabriel Lopez, Richard Bennett, "
        "Emily Bailey and Lisa Lewis. The text is below, between the lines of dashes.\n\n"
        "-----\n"
        "Hi team,\n\n"
        "The checkout redesign went to beta on Friday and the first feedback is positive.\n"
        "Pricing page copy is frozen; please do not edit it before the launch review.\n"
        "Next week we start the usability sessions for the new dashboard.\n"
        "-----\n\n"
        "Thanks,\nRichard"
    )
    mid = w.add_mail("richard.bennett@cultivacore.com", "Weekly update for this week", body,
                     "2025-10-13 16:10", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": mid}
