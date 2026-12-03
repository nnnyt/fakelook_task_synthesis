def apply(w):
    body = (
        "Hi Deborah,\n\n"
        "Could you send out this week's Marketing team reminder? Please use the subject "
        "\"[Marketing team] Reminder: book your Q4 review slots\" and send it to Dorothy Bryant, "
        "Lisa White, Caleb Cooper, Aria Cooper and Thomas Mitchell. The text is below, between "
        "the lines of dashes.\n\n"
        "-----\n"
        "Hi all,\n\n"
        "- Please book your Q4 review slot in the shared sheet by Friday.\n"
        "- Bring your campaign numbers for the quarter to the slot.\n"
        "-----\n\n"
        "Thanks,\nPenelope"
    )
    mid = w.add_mail("penelope.alexander@cultivacore.com", "Reminder for the team", body,
                     "2025-10-13 15:20", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": mid}
