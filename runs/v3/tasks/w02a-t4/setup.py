D = "@cultivacore.com"


def apply(w):
    mail_id = w.add_mail(
        "gabriel.lopez" + D, "Next Product Team Planning",
        "Hi Deborah,\n\nCould you set up the next Product Team Planning for Thursday 30 October? "
        "Anything between 12:00 and 16:00 UTC works for us, and one hour is enough. "
        "Please invite me, Michelle Garcia (michelle.garcia@cultivacore.com), "
        "Oliver Baker (oliver.baker@cultivacore.com) and Richard Bennett (richard.bennett@cultivacore.com).\n\n"
        "Thanks,\nGabriel",
        "2025-10-13 11:20", to=["deborah.hamilton" + D])
    return {"request": mail_id}
